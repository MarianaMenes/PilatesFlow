# UC02 - Registrar Frequencia (instrutor marca quem veio na aula)

from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException

from backend.auth import exigir_perfil, usuario_logado
from backend.database import get_conexao
from backend.models import PresencasDados

router = APIRouter()


def buscar_minha_turma(cursor, turma_id, instrutor_id):
    # Busca a turma e confere se ela e do instrutor logado
    cursor.execute(
        """SELECT id, nome, data, horario, capacidade, data > CURRENT_DATE AS dia_futuro
           FROM turma WHERE id = %s AND instrutor_id = %s""",
        (turma_id, instrutor_id),
    )
    turma = cursor.fetchone()
    if turma is None:
        raise HTTPException(status_code=404, detail="Turma não encontrada")
    return turma


# Lista as turmas do instrutor em um dia (se nao informar o dia, usa hoje)
@router.get("/api/instrutor/turmas")
def turmas_do_dia(data: Optional[date] = None, usuario=Depends(usuario_logado)):
    exigir_perfil(usuario, "instrutor")
    if data is None:
        data = date.today()

    conexao = get_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute(
            """SELECT t.id, t.nome, t.data, t.horario, t.capacidade,
                      COUNT(a.id) AS alunos,
                      COUNT(p.id) AS registradas
               FROM turma t
               LEFT JOIN agendamento a ON a.turma_id = t.id AND a.status = 'agendado'
               LEFT JOIN presenca p ON p.agendamento_id = a.id
               WHERE t.instrutor_id = %s AND t.data = %s
               GROUP BY t.id
               ORDER BY t.horario""",
            (usuario["id"], data),
        )
        turmas = cursor.fetchall()
    finally:
        conexao.close()
    return turmas


# Lista os alunos agendados em uma turma, com a presenca (se ja foi marcada)
@router.get("/api/instrutor/turmas/{turma_id}/alunos")
def alunos_da_turma(turma_id: int, usuario=Depends(usuario_logado)):
    exigir_perfil(usuario, "instrutor")
    conexao = get_conexao()
    try:
        cursor = conexao.cursor()
        turma = buscar_minha_turma(cursor, turma_id, usuario["id"])
        cursor.execute(
            """SELECT a.id AS agendamento_id, u.nome AS aluno, p.presente
               FROM agendamento a
               JOIN usuario u ON u.id = a.aluno_id
               LEFT JOIN presenca p ON p.agendamento_id = a.id
               WHERE a.turma_id = %s AND a.status = 'agendado'
               ORDER BY u.nome""",
            (turma_id,),
        )
        alunos = cursor.fetchall()
    finally:
        conexao.close()
    return {"turma": turma, "alunos": alunos}


# Salva a chamada da turma (pode salvar de novo para corrigir)
@router.post("/api/instrutor/turmas/{turma_id}/presencas")
def registrar_presencas(turma_id: int, dados: PresencasDados, usuario=Depends(usuario_logado)):
    exigir_perfil(usuario, "instrutor")
    if len(dados.presencas) == 0:
        raise HTTPException(status_code=400, detail="Marque a presença de pelo menos um aluno")

    conexao = get_conexao()
    try:
        cursor = conexao.cursor()
        turma = buscar_minha_turma(cursor, turma_id, usuario["id"])
        if turma["dia_futuro"]:
            raise HTTPException(
                status_code=400,
                detail="Não dá para registrar presença de uma aula que ainda vai acontecer",
            )

        # Pega os agendamentos validos desta turma
        cursor.execute(
            "SELECT id FROM agendamento WHERE turma_id = %s AND status = 'agendado'",
            (turma_id,),
        )
        validos = [linha["id"] for linha in cursor.fetchall()]

        for item in dados.presencas:
            if item.agendamento_id not in validos:
                raise HTTPException(status_code=400, detail="Aluno não está agendado nesta turma")
            # Se ja tinha presenca, atualiza; se nao, cria
            cursor.execute(
                """INSERT INTO presenca (agendamento_id, presente)
                   VALUES (%s, %s)
                   ON CONFLICT (agendamento_id)
                   DO UPDATE SET presente = EXCLUDED.presente, registrado_em = NOW()""",
                (item.agendamento_id, item.presente),
            )
        conexao.commit()
    finally:
        conexao.close()

    return {"mensagem": "Presença registrada para " + str(len(dados.presencas)) + " aluno(s)."}
