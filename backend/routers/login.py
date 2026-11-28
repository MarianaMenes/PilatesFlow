from fastapi import APIRouter, HTTPException

from backend.auth import criar_token
from backend.database import get_conexao
from backend.models import LoginDados
from backend.seguranca import conferir_senha

router = APIRouter()


@router.post("/api/login")
def login(dados: LoginDados):
    conexao = get_conexao()
    try:
        cursor = conexao.cursor()
        cursor.execute(
            "SELECT id, nome, perfil, senha_hash FROM usuario WHERE email = %s",
            (dados.email.strip().lower(),),
        )
        usuario = cursor.fetchone()
    finally:
        conexao.close()

    # Mesma mensagem para e-mail ou senha errados (mais seguro)
    if usuario is None or not conferir_senha(dados.senha, usuario["senha_hash"]):
        raise HTTPException(status_code=401, detail="E-mail ou senha incorretos")

    return {
        "token": criar_token(usuario),
        "nome": usuario["nome"],
        "perfil": usuario["perfil"],
    }
