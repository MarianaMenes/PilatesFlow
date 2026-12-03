import sys
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

# Pasta raiz do projeto (acima de backend/). Entra no sys.path para que
# "from backend..." funcione tambem na Vercel, que roda este arquivo direto.
RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from backend.database import get_conexao
from backend.routers import admin, agendamentos, login, planos, presencas, turmas

app = FastAPI(title="PilatesFlow")

# Rotas da API
app.include_router(login.router)
app.include_router(turmas.router)
app.include_router(agendamentos.router)
app.include_router(presencas.router)
app.include_router(admin.router)
app.include_router(planos.router)


# Rota de teste: diz se a API e o banco estao funcionando
@app.get("/api/status")
def status():
    try:
        conexao = get_conexao()
        conexao.close()
        banco = "ok"
    except Exception as erro:
        banco = "erro: " + str(erro)
    return {"api": "ok", "banco": banco}


# Serve as paginas do frontend (tem que ficar no final do arquivo)
app.mount("/", StaticFiles(directory=RAIZ / "frontend", html=True), name="frontend")
