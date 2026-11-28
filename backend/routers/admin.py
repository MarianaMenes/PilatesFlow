# Area do administrador: UC03 Cadastrar Turma, alunos, professores e planos

from datetime import date, datetime, time
from typing import Optional

import psycopg2
from fastapi import APIRouter, Depends, HTTPException

from backend.auth import exigir_perfil, usuario_logado
from backend.database import get_conexao
from backend.models import AlunoDados, InstrutorDados, PlanoAtivoDados, PlanoDados, TurmaDados
from backend.regras import DURACAO_AULA_MIN, HORARIOS_MANHA, HORARIOS_TARDE
from backend.routers.planos import contratar_plano
from backend.seguranca import gerar_hash

router = APIRouter()

CAPACIDADE_MAXIMA = 20


def usuario_admin(usuario=Depends(usuario_logado)):
    # Todas as rotas deste arquivo sao so para o admin
    exigir_perfil(usuario, "admin")
    return usuario


def criar_usuario(cursor, dados, perfil, periodo=None):
    # Confere os dados e cria o usuario (aluno ou instrutor). Devolve o id.
    nome = dados.nome.strip()
    email = dados.email.strip().lower()

    if nome == "":
        raise HTTPException(status_code=400, detail="Informe o nome")
    if "@" not in email or "." not in email:
        raise HTTPException(status_code=400, detail="E-mail inválido")
    if len(dados.senha) < 6:
        raise HTTPException(status_code=400, detail="A senha precisa ter pelo menos 6 caracteres")

    try:
        cursor.execute(
            """INSERT INTO usuario (nome, email, senha_hash, perfil, periodo)
               VALUES (%s, %s, %s, %s, %s) RETURNING id""",
            (nome, email, gerar_hash(dados.senha), perfil, periodo),
        )
    except psycopg2.errors.UniqueViolation:
        # O banco nao deixa dois usuarios com o mesmo e-mail
        raise HTTPException(status_code=400, detail="Já existe um usuário com esse e-mail")
    return cursor.fetchone()["id"]


# ---------- Professores (instrutores) ----------

@router.get("/api/admin/instrutores")
def listar_instrutores(usuario=Depends(usuario_admin)):
    conexao = get_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute(
            """SELECT id, nome, email, periodo FROM usuario
               WHERE perfil = 'instrutor' ORDER BY periodo, nome"""
        )
        instrutores = cursor.fetchall()
    finally:
        conexao.close()
    return instrutores


@router.post("/api/admin/instrutores")
def cadastrar_instrutor(dados: InstrutorDados, usuario=Depends(usuario_admin)):
    if dados.periodo not in ("manha", "tarde"):
        raise HTTPException(status_code=400, detail="Escolha o período: manhã ou tarde")
    conexao = get_conexao()
    try:
        cursor = conexao.cursor()
        instrutor_id = criar_usuario(cursor, dados, "instrutor", dados.periodo)
        conexao.commit()
    finally:
        conexao.close()
    return {"mensagem": "Professor(a) " + dados.nome.strip() + " cadastrado(a)!", "instrutor_id": instrutor_id}


@router.get("/api/admin/horarios")
def listar_horarios(usuario=Depends(usuario_admin)):
    return {"manha": HORARIOS_MANHA, "tarde": HORARIOS_TARDE}


# ---------- UC03 - Turmas ----------

@router.get("/api/admin/turmas")
def turmas_do_dia(data: Optional[date] = None, usuario=Depends(usuario_admin)):
    if data is None:
        data = date.today()
    conexao = get_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute(
            """SELECT t.id, t.nome, t.horario, t.capacidade, u.nome AS instrutor,
                      (SELECT COUNT(*) FROM agendamento a
                        WHERE a.turma_id = t.id AND a.status = 'agendado') AS ocupadas
               FROM turma t
               JOIN usuario u ON u.id = t.instrutor_id
               WHERE t.data = %s
               ORDER BY t.horario, u.nome""",
            (data,),
        )
        turmas = cursor.fetchall()
    finally:
        conexao.close()
    return turmas


@router.post("/api/admin/turmas")
def cadastrar_turma(dados: TurmaDados, usuario=Depends(usuario_admin)):
    nome = dados.nome.strip()

    # 1. Conferencias simples
    if nome == "":
        raise HTTPException(status_code=400, detail="Informe o nome da turma")
    if dados.capacidade < 1 or dados.capacidade > CAPACIDADE_MAXIMA:
        raise HTTPException(
            status_code=400,
            detail=f"A capacidade deve ser entre 1 e {CAPACIDADE_MAXIMA} alunos",
        )
    # weekday(): 0 = segunda ... 4 = sexta, 5 = sabado, 6 = domingo
    if dados.data.weekday() >= 5:
        raise HTTPException(status_code=400, detail="O estúdio só tem aulas de segunda a sexta")
    if dados.horario not in HORARIOS_MANHA and dados.horario not in HORARIOS_TARDE:
        raise HTTPException(
            status_code=400,
            detail="Horário inválido. Manhã: 07:00 a 10:30. Tarde: 14:00 a 18:30 (de 30 em 30 min)",
        )
    inicio = datetime.combine(dados.data, time.fromisoformat(dados.horario))
    if inicio <= datetime.now():
        raise HTTPException(status_code=400, detail="Não dá para cadastrar turma no passado")

    conexao = get_conexao()
    try:
        cursor = conexao.cursor()

        # 2. O instrutor existe e da aula nesse periodo?
        cursor.execute(
            "SELECT id, nome, periodo FROM usuario WHERE id = %s AND perfil = 'instrutor'",
            (dados.instrutor_id,),
        )
        instrutor = cursor.fetchone()
        if instrutor is None:
            raise HTTPException(status_code=400, detail="Instrutor não encontrado")

        if instrutor["periodo"] == "manha" and dados.horario not in HORARIOS_MANHA:
            raise HTTPException(
                status_code=400,
                detail=instrutor["nome"] + " dá aula só de manhã (07:00 a 10:30)",
            )
        if instrutor["periodo"] == "tarde" and dados.horario not in HORARIOS_TARDE:
            raise HTTPException(
                status_code=400,
                detail=instrutor["nome"] + " dá aula só à tarde (14:00 a 18:30)",
            )

        # 3. O instrutor ja tem aula nesse dia e horario?
        cursor.execute(
            "SELECT id FROM turma WHERE instrutor_id = %s AND data = %s AND horario = %s",
            (dados.instrutor_id, dados.data, dados.horario),
        )
        if cursor.fetchone():
            raise HTTPException(
                status_code=400,
                detail=instrutor["nome"] + " já tem uma turma nesse dia e horário",
            )

        # 4. Tudo certo: salva
        cursor.execute(
            """INSERT INTO turma (nome, instrutor_id, data, horario, duracao_min, capacidade)
               VALUES (%s, %s, %s, %s, %s, %s) RETURNING id""",
            (nome, dados.instrutor_id, dados.data, dados.horario, DURACAO_AULA_MIN, dados.capacidade),
        )
        turma_id = cursor.fetchone()["id"]
        conexao.commit()
    finally:
        conexao.close()

    return {"mensagem": "Turma cadastrada com sucesso!", "turma_id": turma_id}


# ---------- Alunos ----------

@router.get("/api/admin/alunos")
def listar_alunos(usuario=Depends(usuario_admin)):
    conexao = get_conexao()
    try:
        cursor = conexao.cursor()
        # Para cada aluno, pega o pacote mais recente (LATERAL = subconsulta por linha)
        cursor.execute(
            """SELECT u.id, u.nome, u.email,
                      p.nome AS pacote, p.aulas_total, p.aulas_usadas, p.data_fim,
                      p.data_fim >= CURRENT_DATE AS pacote_ativo
               FROM usuario u
               LEFT JOIN LATERAL (
                   SELECT nome, aulas_total, aulas_usadas, data_fim
                   FROM pacote WHERE aluno_id = u.id AND encerrado = FALSE
                   ORDER BY data_fim DESC LIMIT 1
               ) p ON TRUE
               WHERE u.perfil = 'aluno'
               ORDER BY u.nome"""
        )
        alunos = cursor.fetchall()
    finally:
        conexao.close()
    return alunos


@router.post("/api/admin/alunos")
def cadastrar_aluno(dados: AlunoDados, usuario=Depends(usuario_admin)):
    conexao = get_conexao()
    try:
        cursor = conexao.cursor()
        aluno_id = criar_usuario(cursor, dados, "aluno")

        # Plano inicial (opcional): o aluno tambem pode escolher depois, sozinho
        mensagem = "Aluno " + dados.nome.strip() + " cadastrado!"
        if dados.plano_id:
            cursor.execute(
                "SELECT id, nome, aulas_total, valor, validade_dias FROM plano WHERE id = %s AND ativo = TRUE",
                (dados.plano_id,),
            )
            plano = cursor.fetchone()
            if plano is None:
                raise HTTPException(status_code=400, detail="Plano não encontrado")
            contratar_plano(cursor, aluno_id, plano)
            mensagem += " Plano: " + plano["nome"] + "."
        else:
            mensagem += " Ele pode escolher o plano em \"Minhas aulas\"."

        conexao.commit()
    finally:
        conexao.close()
    return {"mensagem": mensagem, "aluno_id": aluno_id}


# ---------- Planos (catalogo) ----------

@router.get("/api/admin/planos")
def listar_planos_admin(usuario=Depends(usuario_admin)):
    conexao = get_conexao()
    try:
        cursor = conexao.cursor()
        # Mostra todos (ativos e desativados) e quantos alunos estao usando cada um
        cursor.execute(
            """SELECT pl.id, pl.nome, pl.aulas_total, pl.valor, pl.validade_dias, pl.ativo,
                      (SELECT COUNT(*) FROM pacote pa
                        WHERE pa.plano_id = pl.id AND pa.encerrado = FALSE
                          AND pa.data_fim >= CURRENT_DATE) AS alunos
               FROM plano pl
               ORDER BY pl.ativo DESC, pl.aulas_total"""
        )
        planos = cursor.fetchall()
    finally:
        conexao.close()
    return planos


@router.post("/api/admin/planos")
def cadastrar_plano(dados: PlanoDados, usuario=Depends(usuario_admin)):
    nome = dados.nome.strip()
    if nome == "":
        raise HTTPException(status_code=400, detail="Informe o nome do plano")
    if dados.aulas_total < 1:
        raise HTTPException(status_code=400, detail="O plano precisa ter pelo menos 1 aula")
    if dados.valor < 0:
        raise HTTPException(status_code=400, detail="O valor não pode ser negativo")
    if dados.validade_dias < 1:
        raise HTTPException(status_code=400, detail="A validade precisa ser de pelo menos 1 dia")

    conexao = get_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute(
            """INSERT INTO plano (nome, aulas_total, valor, validade_dias)
               VALUES (%s, %s, %s, %s) RETURNING id""",
            (nome, dados.aulas_total, dados.valor, dados.validade_dias),
        )
        plano_id = cursor.fetchone()["id"]
        conexao.commit()
    finally:
        conexao.close()
    return {"mensagem": "Plano " + nome + " cadastrado!", "plano_id": plano_id}


# Desativar um plano tira ele da lista do aluno (quem ja tem continua com ele)
@router.patch("/api/admin/planos/{plano_id}")
def ativar_plano(plano_id: int, dados: PlanoAtivoDados, usuario=Depends(usuario_admin)):
    conexao = get_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute(
            "UPDATE plano SET ativo = %s WHERE id = %s RETURNING nome",
            (dados.ativo, plano_id),
        )
        plano = cursor.fetchone()
        if plano is None:
            raise HTTPException(status_code=404, detail="Plano não encontrado")
        conexao.commit()
    finally:
        conexao.close()
    situacao = "ativado" if dados.ativo else "desativado"
    return {"mensagem": "Plano " + plano["nome"] + " " + situacao + "."}
