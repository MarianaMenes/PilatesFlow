from fastapi import APIRouter, Depends

from backend.auth import usuario_logado
from backend.database import get_conexao

router = APIRouter()


# Lista as turmas que ainda vao acontecer, com as vagas livres
@router.get("/api/turmas")
def listar_turmas(usuario=Depends(usuario_logado)):
    conexao = get_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute(
            """
            SELECT t.id, t.nome, t.data, t.horario, t.duracao_min, t.capacidade,
                   u.nome AS instrutor,
                   (SELECT COUNT(*) FROM agendamento a
                     WHERE a.turma_id = t.id AND a.status = 'agendado') AS ocupadas,
                   (SELECT a.id FROM agendamento a
                     WHERE a.turma_id = t.id AND a.aluno_id = %s
                       AND a.status = 'agendado') AS meu_agendamento_id
            FROM turma t
            JOIN usuario u ON u.id = t.instrutor_id
            WHERE (t.data + t.horario) > LOCALTIMESTAMP
            ORDER BY t.data, t.horario
            """,
            (usuario["id"],),
        )
        turmas = cursor.fetchall()
    finally:
        conexao.close()

    # Calcula quantas vagas sobram em cada turma
    for turma in turmas:
        turma["vagas"] = turma["capacidade"] - turma["ocupadas"]
    return turmas
