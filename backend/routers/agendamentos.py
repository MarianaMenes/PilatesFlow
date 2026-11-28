# UC01 - Agendar Aula (e cancelar, ver minhas aulas e meu pacote)

from fastapi import APIRouter, Depends, HTTPException

from backend.auth import exigir_perfil, usuario_logado
from backend.database import get_conexao
from backend.models import AgendamentoDados

router = APIRouter()


@router.post("/api/agendamentos")
def agendar(dados: AgendamentoDados, usuario=Depends(usuario_logado)):
    exigir_perfil(usuario, "aluno")
    conexao = get_conexao()
    try:
        cursor = conexao.cursor()

        # 1. A turma existe e ainda vai acontecer?
        # (FOR UPDATE trava a turma para dois alunos nao pegarem a ultima vaga juntos)
        cursor.execute(
            """SELECT id, data, capacidade, (data + horario) > LOCALTIMESTAMP AS futura
               FROM turma WHERE id = %s FOR UPDATE""",
            (dados.turma_id,),
        )
        turma = cursor.fetchone()
        if turma is None:
            raise HTTPException(status_code=404, detail="Turma não encontrada")
        if not turma["futura"]:
            raise HTTPException(status_code=400, detail="Essa aula já começou ou já passou")

        # 2. O aluno ja esta nessa turma?
        cursor.execute(
            "SELECT id, status FROM agendamento WHERE aluno_id = %s AND turma_id = %s",
            (usuario["id"], dados.turma_id),
        )
        existente = cursor.fetchone()
        if existente and existente["status"] == "agendado":
            raise HTTPException(status_code=400, detail="Você já está agendado nessa aula")

        # 3. Tem vaga?
        cursor.execute(
            "SELECT COUNT(*) AS total FROM agendamento WHERE turma_id = %s AND status = 'agendado'",
            (dados.turma_id,),
        )
        if cursor.fetchone()["total"] >= turma["capacidade"]:
            raise HTTPException(status_code=400, detail="Turma lotada, escolha outro horário")

        # 4. O aluno tem pacote valido no dia da aula e com aulas sobrando?
        cursor.execute(
            """SELECT id FROM pacote
               WHERE aluno_id = %s AND aulas_usadas < aulas_total
                 AND data_inicio <= %s AND data_fim >= %s
               ORDER BY data_fim LIMIT 1 FOR UPDATE""",
            (usuario["id"], turma["data"], turma["data"]),
        )
        pacote = cursor.fetchone()
        if pacote is None:
            raise HTTPException(
                status_code=400,
                detail="Você não tem pacote ativo com aulas disponíveis para essa data",
            )

        # 5. Tudo certo: gasta uma aula do pacote e salva o agendamento
        cursor.execute(
            "UPDATE pacote SET aulas_usadas = aulas_usadas + 1 WHERE id = %s",
            (pacote["id"],),
        )
        if existente:
            # Ja tinha cancelado antes: reativa o mesmo agendamento
            cursor.execute(
                """UPDATE agendamento SET status = 'agendado', pacote_id = %s, criado_em = NOW()
                   WHERE id = %s""",
                (pacote["id"], existente["id"]),
            )
            agendamento_id = existente["id"]
        else:
            cursor.execute(
                """INSERT INTO agendamento (aluno_id, turma_id, pacote_id)
                   VALUES (%s, %s, %s) RETURNING id""",
                (usuario["id"], dados.turma_id, pacote["id"]),
            )
            agendamento_id = cursor.fetchone()["id"]

        conexao.commit()
    finally:
        # Se deu erro antes do commit, nada e salvo
        conexao.close()

    return {"mensagem": "Aula agendada com sucesso!", "agendamento_id": agendamento_id}


@router.delete("/api/agendamentos/{agendamento_id}")
def cancelar(agendamento_id: int, usuario=Depends(usuario_logado)):
    exigir_perfil(usuario, "aluno")
    conexao = get_conexao()
    try:
        cursor = conexao.cursor()

        # So pode cancelar o proprio agendamento
        cursor.execute(
            """SELECT a.id, a.status, a.pacote_id,
                      (t.data + t.horario) > LOCALTIMESTAMP AS futura
               FROM agendamento a
               JOIN turma t ON t.id = a.turma_id
               WHERE a.id = %s AND a.aluno_id = %s
               FOR UPDATE OF a""",
            (agendamento_id, usuario["id"]),
        )
        agendamento = cursor.fetchone()
        if agendamento is None:
            raise HTTPException(status_code=404, detail="Agendamento não encontrado")
        if agendamento["status"] != "agendado":
            raise HTTPException(status_code=400, detail="Essa aula já foi cancelada")
        if not agendamento["futura"]:
            raise HTTPException(status_code=400, detail="Não dá para cancelar uma aula que já começou")

        cursor.execute(
            "UPDATE agendamento SET status = 'cancelado' WHERE id = %s",
            (agendamento_id,),
        )
        # Devolve a aula para o pacote
        if agendamento["pacote_id"]:
            cursor.execute(
                "UPDATE pacote SET aulas_usadas = aulas_usadas - 1 WHERE id = %s AND aulas_usadas > 0",
                (agendamento["pacote_id"],),
            )
        conexao.commit()
    finally:
        conexao.close()

    return {"mensagem": "Aula cancelada. A aula voltou para o seu pacote."}


@router.get("/api/minhas-aulas")
def minhas_aulas(usuario=Depends(usuario_logado)):
    exigir_perfil(usuario, "aluno")
    conexao = get_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute(
            """SELECT a.id, a.status, t.nome, t.data, t.horario, u.nome AS instrutor,
                      (t.data + t.horario) > LOCALTIMESTAMP AS futura,
                      p.presente
               FROM agendamento a
               JOIN turma t ON t.id = a.turma_id
               JOIN usuario u ON u.id = t.instrutor_id
               LEFT JOIN presenca p ON p.agendamento_id = a.id
               WHERE a.aluno_id = %s
               ORDER BY t.data, t.horario""",
            (usuario["id"],),
        )
        aulas = cursor.fetchall()
    finally:
        conexao.close()
    return aulas


@router.get("/api/meu-pacote")
def meu_pacote(usuario=Depends(usuario_logado)):
    exigir_perfil(usuario, "aluno")
    conexao = get_conexao()
    try:
        cursor = conexao.cursor()
        # Pega o pacote mais recente do aluno
        cursor.execute(
            """SELECT nome, aulas_total, aulas_usadas, valor, data_inicio, data_fim,
                      data_fim >= CURRENT_DATE AS ativo
               FROM pacote WHERE aluno_id = %s
               ORDER BY data_fim DESC LIMIT 1""",
            (usuario["id"],),
        )
        pacote = cursor.fetchone()
    finally:
        conexao.close()
    # Se o aluno nao tem pacote, devolve null
    return pacote
