from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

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
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
