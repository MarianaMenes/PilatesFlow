from datetime import date
from typing import Optional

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


# Novo aluno cadastrado pelo admin (o plano inicial e opcional)
class AlunoDados(BaseModel):
    nome: str
    email: str
    senha: str
    plano_id: Optional[int] = None


# Novo professor (instrutor) cadastrado pelo admin
class InstrutorDados(BaseModel):
    nome: str
    email: str
    senha: str
    periodo: str  # "manha" ou "tarde"


# Novo plano do catalogo
class PlanoDados(BaseModel):
    nome: str
    aulas_total: int
    valor: float
    validade_dias: int


# Ativar ou desativar um plano
class PlanoAtivoDados(BaseModel):
    ativo: bool


# Aluno escolhendo um plano novo
class TrocarPlanoDados(BaseModel):
    plano_id: int
