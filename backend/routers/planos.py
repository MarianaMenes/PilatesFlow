# Planos: o aluno escolhe ou troca o seu plano

from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException

from backend.auth import exigir_perfil, usuario_logado
from backend.database import get_conexao
from backend.models import TrocarPlanoDados

router = APIRouter()


def contratar_plano(cursor, aluno_id, plano):
    # Encerra o pacote atual do aluno e cria um novo com o plano escolhido.
    # As aulas futuras que ele ja agendou passam para o pacote novo.
    # (Tambem usado pelo admin ao cadastrar aluno com plano inicial)
    data_inicio = date.today()
    data_fim = data_inicio + timedelta(days=plano["validade_dias"])

    cursor.execute(
        """SELECT a.id, t.data FROM agendamento a
           JOIN turma t ON t.id = a.turma_id
           WHERE a.aluno_id = %s AND a.status = 'agendado'
             AND (t.data + t.horario) > LOCALTIMESTAMP""",
        (aluno_id,),
    )
    futuras = cursor.fetchall()

    if len(futuras) > plano["aulas_total"]:
        raise HTTPException(
            status_code=400,
            detail=f"Você tem {len(futuras)} aulas agendadas e o plano {plano['nome']} tem só "
                   f"{plano['aulas_total']}. Cancele alguma aula ou escolha um plano maior.",
        )
    for aula in futuras:
        if aula["data"] > data_fim:
            raise HTTPException(
                status_code=400,
                detail="Você tem aula agendada depois do fim do novo plano ("
                       + data_fim.strftime("%d/%m/%Y") + ")",
            )

    cursor.execute(
        "UPDATE pacote SET encerrado = TRUE WHERE aluno_id = %s AND encerrado = FALSE",
        (aluno_id,),
    )
    cursor.execute(
        """INSERT INTO pacote (aluno_id, plano_id, nome, aulas_total, aulas_usadas,
                               valor, data_inicio, data_fim)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s) RETURNING id""",
        (aluno_id, plano["id"], plano["nome"], plano["aulas_total"], len(futuras),
         plano["valor"], data_inicio, data_fim),
    )
    pacote_id = cursor.fetchone()["id"]

    # Move as aulas futuras para o pacote novo
    ids = [aula["id"] for aula in futuras]
    if ids:
        cursor.execute(
            "UPDATE agendamento SET pacote_id = %s WHERE id = ANY(%s)",
            (pacote_id, ids),
        )
    return len(futuras)


# Lista os planos que estao a venda
@router.get("/api/planos")
def listar_planos(usuario=Depends(usuario_logado)):
    conexao = get_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute(
            """SELECT id, nome, aulas_total, valor, validade_dias
               FROM plano WHERE ativo = TRUE ORDER BY aulas_total"""
        )
        planos = cursor.fetchall()
    finally:
        conexao.close()
    return planos


@router.post("/api/meu-pacote/trocar")
def trocar_plano(dados: TrocarPlanoDados, usuario=Depends(usuario_logado)):
    exigir_perfil(usuario, "aluno")
    conexao = get_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute(
            "SELECT id, nome, aulas_total, valor, validade_dias FROM plano WHERE id = %s AND ativo = TRUE",
            (dados.plano_id,),
        )
        plano = cursor.fetchone()
        if plano is None:
            raise HTTPException(status_code=404, detail="Plano não encontrado")

        # Pacote atual (travado para nao agendar enquanto troca)
        cursor.execute(
            """SELECT plano_id, data_fim >= CURRENT_DATE AS ativo FROM pacote
               WHERE aluno_id = %s AND encerrado = FALSE
               ORDER BY data_fim DESC LIMIT 1 FOR UPDATE""",
            (usuario["id"],),
        )
        atual = cursor.fetchone()
        if atual and atual["ativo"] and atual["plano_id"] == plano["id"]:
            raise HTTPException(status_code=400, detail="Você já está neste plano")

        movidas = contratar_plano(cursor, usuario["id"], plano)
        conexao.commit()
    finally:
        conexao.close()

    mensagem = "Pronto! Agora seu plano é " + plano["nome"] + "."
    if movidas > 0:
        mensagem += f" Suas {movidas} aula(s) já agendada(s) passaram para o novo pacote."
    return {"mensagem": mensagem}
