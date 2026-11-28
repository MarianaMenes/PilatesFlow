from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from backend.database import get_conexao

app = FastAPI(title="PilatesFlow")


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
