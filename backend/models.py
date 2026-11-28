from datetime import date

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


# UC03 - nova turma cadastrada pelo admin
class TurmaDados(BaseModel):
    nome: str
    instrutor_id: int
    data: date
    horario: str  # ex: "07:30"
    capacidade: int


# Novo aluno cadastrado pelo admin
class AlunoDados(BaseModel):
    nome: str
    email: str
    senha: str


# Novo pacote (mensalidade) para um aluno
class PacoteDados(BaseModel):
    aluno_id: int
    nome: str
    aulas_total: int
    valor: float
    data_inicio: date
    data_fim: date
