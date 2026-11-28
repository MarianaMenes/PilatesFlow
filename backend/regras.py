# Regras do estudio: horarios das aulas e cancelamento

# Cada aula dura 30 minutos
DURACAO_AULA_MIN = 30

# Cancelar com menos que isso conta como "em cima da hora"
HORAS_ANTECEDENCIA_CANCELAMENTO = 24


def gerar_horarios(inicio, fim):
    # Gera a lista de horarios de 30 em 30 minutos. Ex: "07:00", "07:30", ...
    horarios = []
    hora, minuto = map(int, inicio.split(":"))
    while f"{hora:02d}:{minuto:02d}" <= fim:
        horarios.append(f"{hora:02d}:{minuto:02d}")
        minuto += 30
        if minuto == 60:
            hora += 1
            minuto = 0
    return horarios


# Aulas de segunda a sexta
HORARIOS_MANHA = gerar_horarios("07:00", "10:30")  # instrutores da manha
HORARIOS_TARDE = gerar_horarios("14:00", "18:30")  # instrutores da tarde
