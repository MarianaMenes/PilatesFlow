# Cria as tabelas e coloca os dados de exemplo no banco.
# Como rodar (na raiz do projeto): python -m backend.criar_banco
# ATENCAO: apaga todos os dados atuais do banco!

import os

from backend.database import get_conexao
from backend.seguranca import gerar_hash


def rodar_arquivo_sql(cursor, caminho):
    with open(caminho, encoding="utf-8") as arquivo:
        cursor.execute(arquivo.read())
    print("Executado:", caminho)


def main():
    senha_demo = os.getenv("SENHA_DEMO")
    if not senha_demo:
        print("Erro: preencha SENHA_DEMO no arquivo .env")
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
