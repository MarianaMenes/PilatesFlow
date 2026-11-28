import os

import psycopg2
import psycopg2.extras
from dotenv import load_dotenv

# Le as variaveis do arquivo .env
load_dotenv()


def get_conexao(banco=None):
    # Abre uma conexao com o PostgreSQL usando os dados do .env
    # (banco: nome de outro banco, usado so para criar o banco do projeto)
    conexao = psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=banco or os.getenv("DB_NAME", "pilatesflow"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD"),
        # Faz o banco devolver cada linha como dicionario
        cursor_factory=psycopg2.extras.RealDictCursor,
    )
    return conexao
