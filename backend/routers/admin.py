# Area do administrador: UC03 Cadastrar Turma, cadastro de alunos e pacotes

from datetime import date, datetime, time
from typing import Optional

import psycopg2
from fastapi import APIRouter, Depends, HTTPException

from backend.auth import exigir_perfil, usuario_logado
from backend.database import get_conexao
from backend.models import AlunoDados, PacoteDados, TurmaDados
from backend.regras import DURACAO_AULA_MIN, HORARIOS_MANHA, HORARIOS_TARDE
from backend.seguranca import gerar_hash

router = APIRouter()

CAPACIDADE_MAXIMA = 20


def usuario_admin(usuario=Depends(usuario_logado)):
    # Todas as rotas deste arquivo sao so para o admin
    exigir_perfil(usuario, "admin")
    return usuario


# ---------- Dados para montar os formularios ----------

@router.get("/api/admin/instrutores")
def listar_instrutores(usuario=Depends(usuario_admin)):
    conexao = get_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute(
            "SELECT id, nome, periodo FROM usuario WHERE perfil = 'instrutor' ORDER BY periodo, nome"
        )
        instrutores = cursor.fetchall()
    finally:
        conexao.close()
    return instrutores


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
                   FROM pacote WHERE aluno_id = u.id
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
    nome = dados.nome.strip()
    email = dados.email.strip().lower()

    if nome == "":
        raise HTTPException(status_code=400, detail="Informe o nome do aluno")
    if "@" not in email or "." not in email:
        raise HTTPException(status_code=400, detail="E-mail inválido")
    if len(dados.senha) < 6:
        raise HTTPException(status_code=400, detail="A senha precisa ter pelo menos 6 caracteres")

    conexao = get_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute(
            """INSERT INTO usuario (nome, email, senha_hash, perfil)
               VALUES (%s, %s, %s, 'aluno') RETURNING id""",
            (nome, email, gerar_hash(dados.senha)),
        )
        aluno_id = cursor.fetchone()["id"]
        conexao.commit()
    except psycopg2.errors.UniqueViolation:
        # O banco nao deixa dois usuarios com o mesmo e-mail
        raise HTTPException(status_code=400, detail="Já existe um usuário com esse e-mail")
    finally:
        conexao.close()

    return {"mensagem": "Aluno " + nome + " cadastrado! Agora cadastre um pacote para ele.", "aluno_id": aluno_id}


# ---------- Pacotes ----------

@router.post("/api/admin/pacotes")
def cadastrar_pacote(dados: PacoteDados, usuario=Depends(usuario_admin)):
    nome = dados.nome.strip()

    if nome == "":
        raise HTTPException(status_code=400, detail="Informe o nome do pacote")
    if dados.aulas_total < 1:
        raise HTTPException(status_code=400, detail="O pacote precisa ter pelo menos 1 aula")
    if dados.valor < 0:
        raise HTTPException(status_code=400, detail="O valor não pode ser negativo")
    if dados.data_fim < dados.data_inicio:
        raise HTTPException(status_code=400, detail="A data final deve ser depois da data inicial")

    conexao = get_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute(
            "SELECT nome FROM usuario WHERE id = %s AND perfil = 'aluno'",
            (dados.aluno_id,),
        )
        aluno = cursor.fetchone()
        if aluno is None:
            raise HTTPException(status_code=400, detail="Aluno não encontrado")

        cursor.execute(
            """INSERT INTO pacote (aluno_id, nome, aulas_total, valor, data_inicio, data_fim)
               VALUES (%s, %s, %s, %s, %s, %s) RETURNING id""",
            (dados.aluno_id, nome, dados.aulas_total, dados.valor, dados.data_inicio, dados.data_fim),
        )
        pacote_id = cursor.fetchone()["id"]
        conexao.commit()
    finally:
        conexao.close()

    return {"mensagem": "Pacote cadastrado para " + aluno["nome"] + "!", "pacote_id": pacote_id}
