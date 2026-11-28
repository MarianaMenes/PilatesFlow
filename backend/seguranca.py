import hashlib
import hmac
import secrets

# Numero de repeticoes do calculo (quanto maior, mais dificil de quebrar)
ITERACOES = 200000


def gerar_hash(senha):
    # Cria um "sal" aleatorio e calcula o hash da senha
    sal = secrets.token_hex(16)
    hash_senha = hashlib.pbkdf2_hmac("sha256", senha.encode(), sal.encode(), ITERACOES)
    return f"pbkdf2${ITERACOES}${sal}${hash_senha.hex()}"


def conferir_senha(senha, hash_salvo):
    # Recalcula o hash com o mesmo sal e compara com o salvo
    try:
        _, iteracoes, sal, hash_esperado = hash_salvo.split("$")
    except ValueError:
        return False
    hash_senha = hashlib.pbkdf2_hmac("sha256", senha.encode(), sal.encode(), int(iteracoes))
    return hmac.compare_digest(hash_senha.hex(), hash_esperado)
