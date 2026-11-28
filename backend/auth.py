import hashlib
import hmac
import os
import time

from dotenv import load_dotenv
from fastapi import Header, HTTPException

load_dotenv()

# O login vale por 12 horas
DURACAO_TOKEN = 12 * 60 * 60


def assinar(texto):
    # Gera uma assinatura usando a SECRET_KEY do .env
    chave = os.getenv("SECRET_KEY")
    if not chave:
        raise RuntimeError("Preencha SECRET_KEY no arquivo .env")
    return hmac.new(chave.encode(), texto.encode(), hashlib.sha256).hexdigest()


def criar_token(usuario):
    # Token no formato: id:perfil:expira:assinatura
    expira = int(time.time()) + DURACAO_TOKEN
    dados = f"{usuario['id']}:{usuario['perfil']}:{expira}"
    return dados + ":" + assinar(dados)


def usuario_logado(authorization: str = Header(None)):
    # O frontend manda o cabecalho: Authorization: Bearer <token>
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Faça login para continuar")

    partes = authorization[7:].split(":")
    if len(partes) != 4:
        raise HTTPException(status_code=401, detail="Login inválido")

    usuario_id, perfil, expira, assinatura = partes
    dados = f"{usuario_id}:{perfil}:{expira}"

    # Se alguem mexer no token, a assinatura nao bate
    if not hmac.compare_digest(assinar(dados), assinatura):
        raise HTTPException(status_code=401, detail="Login inválido")
    if int(expira) < time.time():
        raise HTTPException(status_code=401, detail="Sua sessão expirou, entre de novo")

    return {"id": int(usuario_id), "perfil": perfil}


def exigir_perfil(usuario, perfil):
    # Bloqueia quem nao tem o perfil certo
    if usuario["perfil"] != perfil:
        raise HTTPException(status_code=403, detail="Seu perfil não tem acesso a esta função")
