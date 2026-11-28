# Cria o banco, as tabelas e coloca os dados de exemplo.
# Como rodar (na raiz do projeto): .\venv\Scripts\python.exe -m backend.criar_banco
# ATENCAO: apaga todos os dados atuais do banco!

import os

from psycopg2 import sql

from backend.database import get_conexao
from backend.seguranca import gerar_hash


def criar_banco_se_nao_existe():
    # Conecta no banco padrao "postgres" e cria o banco do projeto, se faltar
    nome = os.getenv("DB_NAME", "pilatesflow")
    conexao = get_conexao("postgres")
    conexao.autocommit = True  # CREATE DATABASE nao roda dentro de transacao
    cursor = conexao.cursor()
    cursor.execute("SELECT 1 FROM pg_database WHERE datname = %s", (nome,))
    if cursor.fetchone() is None:
        cursor.execute(
            sql.SQL("CREATE DATABASE {} TEMPLATE template0 ENCODING 'UTF8'").format(sql.Identifier(nome))
        )
        print("Banco", nome, "criado")
    conexao.close()


def rodar_arquivo_sql(cursor, caminho):
    with open(caminho, encoding="utf-8") as arquivo:
        cursor.execute(arquivo.read())
    print("Executado:", caminho)


def main():
    senha_demo = os.getenv("SENHA_DEMO")
    if not senha_demo or senha_demo.startswith("escolha_"):
        print("Erro: preencha SENHA_DEMO no arquivo .env")
        return
    if not os.getenv("SECRET_KEY") or os.getenv("SECRET_KEY").startswith("troque_"):
        print("Erro: preencha SECRET_KEY no arquivo .env")
        return

    try:
        criar_banco_se_nao_existe()
    except Exception:
        # O erro do PostgreSQL vem em portugues e as vezes chega ilegivel,
        # entao mostramos uma mensagem mais clara
        print("Erro: não consegui conectar no PostgreSQL.")
        print("Confira se o PostgreSQL está ligado e se DB_PASSWORD no .env é a senha do usuário postgres.")
        return

    conexao = get_conexao()
    cursor = conexao.cursor()

    rodar_arquivo_sql(cursor, "banco/schema.sql")
    rodar_arquivo_sql(cursor, "banco/dados_exemplo.sql")

    # Troca o PENDENTE pela senha de demonstracao (cada usuario com seu proprio hash)
    cursor.execute("SELECT id FROM usuario WHERE senha_hash = 'PENDENTE'")
    usuarios = cursor.fetchall()
    for usuario in usuarios:
        cursor.execute(
            "UPDATE usuario SET senha_hash = %s WHERE id = %s",
            (gerar_hash(senha_demo), usuario["id"]),
        )
    print("Senha de demonstracao definida para", len(usuarios), "usuarios")

    conexao.commit()
    cursor.close()
    conexao.close()
    print("Banco pronto!")


if __name__ == "__main__":
    main()
