from pydantic import BaseModel

# Aqui ficam os formatos dos dados que o frontend envia para a API.


class LoginDados(BaseModel):
    email: str
    senha: str


class AgendamentoDados(BaseModel):
    turma_id: int
