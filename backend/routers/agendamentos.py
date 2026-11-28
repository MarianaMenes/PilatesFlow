# UC01 - Agendar Aula (e cancelar, ver minhas aulas e meu pacote)

from fastapi import APIRouter, Depends, HTTPException

from backend.auth import exigir_perfil, usuario_logado
from backend.database import get_conexao
from backend.models import AgendamentoDados
from backend.regras import HORAS_ANTECEDENCIA_CANCELAMENTO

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
            """SELECT id FROM agendamento
               WHERE aluno_id = %s AND turma_id = %s AND status = 'agendado'""",
            (usuario["id"], dados.turma_id),
        )
        if cursor.fetchone():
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
            """SELECT id, aulas_chance_usada FROM pacote
               WHERE aluno_id = %s AND aulas_usadas < aulas_total AND encerrado = FALSE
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

        # 5. Se o aluno tem aula que voltou de um cancelamento em cima da hora,
        # usa ela primeiro: este agendamento vira um reagendamento (sem nova chance)
        chance_usada = pacote["aulas_chance_usada"] > 0

        # 6. Tudo certo: gasta uma aula do pacote e salva o agendamento
        if chance_usada:
            cursor.execute(
                """UPDATE pacote SET aulas_usadas = aulas_usadas + 1,
                                     aulas_chance_usada = aulas_chance_usada - 1
                   WHERE id = %s""",
                (pacote["id"],),
            )
        else:
            cursor.execute(
                "UPDATE pacote SET aulas_usadas = aulas_usadas + 1 WHERE id = %s",
                (pacote["id"],),
            )
        cursor.execute(
            """INSERT INTO agendamento (aluno_id, turma_id, pacote_id, chance_usada)
               VALUES (%s, %s, %s, %s) RETURNING id""",
            (usuario["id"], dados.turma_id, pacote["id"], chance_usada),
        )
        agendamento_id = cursor.fetchone()["id"]
        conexao.commit()
    finally:
        # Se deu erro antes do commit, nada e salvo
        conexao.close()

    return {"mensagem": "Aula agendada com sucesso!", "agendamento_id": agendamento_id}


def buscar_para_cancelar(cursor, agendamento_id, aluno_id):
    # Busca o agendamento e confere se ele pode ser cancelado
    cursor.execute(
        """SELECT a.id, a.status, a.pacote_id, a.chance_usada,
                  EXTRACT(EPOCH FROM (t.data + t.horario) - LOCALTIMESTAMP) / 3600 AS horas_faltando
           FROM agendamento a
           JOIN turma t ON t.id = a.turma_id
           WHERE a.id = %s AND a.aluno_id = %s
           FOR UPDATE OF a""",
        (agendamento_id, aluno_id),
    )
    agendamento = cursor.fetchone()
    if agendamento is None:
        raise HTTPException(status_code=404, detail="Agendamento não encontrado")
    if agendamento["status"] != "agendado":
        raise HTTPException(status_code=400, detail="Essa aula já foi cancelada")
    if agendamento["horas_faltando"] <= 0:
        raise HTTPException(status_code=400, detail="Não dá para cancelar uma aula que já começou")
    return agendamento


def regra_cancelamento(agendamento):
    # Decide se a aula volta para o pacote. Devolve (devolve_aula, tardio, mensagem)
    # Regra: cada aula tem UMA chance de ser cancelada com menos de 24h.

    # Com 24h ou mais de antecedencia: sempre devolve
    if agendamento["horas_faltando"] >= HORAS_ANTECEDENCIA_CANCELAMENTO:
        mensagem = (
            "Faltam mais de 24 horas para a aula, então ela volta para o seu pacote "
            "e você pode reagendar."
        )
        if agendamento["chance_usada"]:
            mensagem += (
                " Lembre: esta aula já é um reagendamento. Se ela for cancelada com menos "
                "de 24 horas de antecedência, será perdida."
            )
        return True, False, mensagem

    # Menos de 24h e a aula ainda tem a chance: devolve
    if not agendamento["chance_usada"]:
        return True, True, (
            "Faltam menos de 24 horas para a aula. Como é o primeiro cancelamento desta aula, "
            "ela volta para o seu pacote e você pode reagendar. Atenção: se você reagendar e "
            "cancelar de novo com menos de 24 horas de antecedência, perde a aula."
        )

    # Menos de 24h e a aula ja foi reagendada uma vez: perde
    return False, True, (
        "Faltam menos de 24 horas para a aula e ela já foi reagendada uma vez. "
        "Se cancelar agora, você PERDE esta aula: ela não volta para o seu pacote."
    )


# Mostra o que vai acontecer ANTES de cancelar (usado no pop-up de aviso)
@router.get("/api/agendamentos/{agendamento_id}/cancelamento")
def previa_cancelamento(agendamento_id: int, usuario=Depends(usuario_logado)):
    exigir_perfil(usuario, "aluno")
    conexao = get_conexao()
    try:
        cursor = conexao.cursor()
        agendamento = buscar_para_cancelar(cursor, agendamento_id, usuario["id"])
        devolve_aula, tardio, mensagem = regra_cancelamento(agendamento)
    finally:
        conexao.close()
    return {"devolve_aula": devolve_aula, "tardio": tardio, "mensagem": mensagem}


@router.delete("/api/agendamentos/{agendamento_id}")
def cancelar(agendamento_id: int, usuario=Depends(usuario_logado)):
    exigir_perfil(usuario, "aluno")
    conexao = get_conexao()
    try:
        cursor = conexao.cursor()
        agendamento = buscar_para_cancelar(cursor, agendamento_id, usuario["id"])
        # A regra e conferida de novo aqui (nao confiamos so no pop-up)
        devolve_aula, tardio, _ = regra_cancelamento(agendamento)

        cursor.execute(
            """UPDATE agendamento
               SET status = 'cancelado', cancelado_em = NOW(),
                   cancelamento_tardio = %s, perdeu_aula = %s
               WHERE id = %s""",
            (tardio, not devolve_aula, agendamento_id),
        )
        if devolve_aula and agendamento["pacote_id"]:
            # A aula volta. Se ja usou a chance (agora ou antes), volta marcada
            if tardio or agendamento["chance_usada"]:
                cursor.execute(
                    """UPDATE pacote SET aulas_usadas = aulas_usadas - 1,
                                         aulas_chance_usada = aulas_chance_usada + 1
                       WHERE id = %s""",
                    (agendamento["pacote_id"],),
                )
            else:
                cursor.execute(
                    "UPDATE pacote SET aulas_usadas = aulas_usadas - 1 WHERE id = %s",
                    (agendamento["pacote_id"],),
                )
        conexao.commit()
    finally:
        conexao.close()

    if devolve_aula:
        mensagem = "Aula cancelada. Ela voltou para o seu pacote, você já pode reagendar."
    else:
        mensagem = "Aula cancelada com menos de 24h de antecedência. Esta aula foi perdida."
    return {"mensagem": mensagem, "devolveu_aula": devolve_aula}


@router.get("/api/minhas-aulas")
def minhas_aulas(usuario=Depends(usuario_logado)):
    exigir_perfil(usuario, "aluno")
    conexao = get_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute(
            """SELECT a.id, a.status, a.perdeu_aula, a.chance_usada, t.nome, t.data, t.horario,
                      u.nome AS instrutor,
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
        # Pega o pacote atual do aluno (os encerrados ficaram para tras na troca de plano)
        cursor.execute(
            """SELECT plano_id, nome, aulas_total, aulas_usadas, valor, data_inicio, data_fim,
                      data_fim >= CURRENT_DATE AS ativo
               FROM pacote WHERE aluno_id = %s AND encerrado = FALSE
               ORDER BY data_fim DESC LIMIT 1""",
            (usuario["id"],),
        )
        pacote = cursor.fetchone()
    finally:
        conexao.close()
    # Se o aluno nao tem pacote, devolve null
    return pacote
