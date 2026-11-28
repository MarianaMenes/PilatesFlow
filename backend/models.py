from pydantic import BaseModel

# Aqui ficam os formatos dos dados que o frontend envia para a API.


class LoginDados(BaseModel):
    email: str
    senha: str


class AgendamentoDados(BaseModel):
    turma_id: int


# Presenca de um aluno na chamada
class PresencaItem(BaseModel):
    agendamento_id: int
    presente: bool


# Chamada inteira de uma turma
class PresencasDados(BaseModel):
    presencas: list[PresencaItem]
