-- PilatesFlow - criacao das tabelas
-- ATENCAO: apaga as tabelas antigas e cria de novo (os dados sao perdidos)

DROP TABLE IF EXISTS presenca;
DROP TABLE IF EXISTS agendamento;
DROP TABLE IF EXISTS pacote;
DROP TABLE IF EXISTS plano;
DROP TABLE IF EXISTS turma;
DROP TABLE IF EXISTS usuario;

-- Pessoas que usam o sistema
CREATE TABLE usuario (
    id         SERIAL PRIMARY KEY,
    nome       VARCHAR(100) NOT NULL,
    email      VARCHAR(100) NOT NULL UNIQUE,
    senha_hash TEXT NOT NULL,
    perfil     VARCHAR(20) NOT NULL CHECK (perfil IN ('aluno', 'instrutor', 'admin')),
    periodo    VARCHAR(10) CHECK (periodo IN ('manha', 'tarde')),  -- so para instrutor
    criado_em  TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Cada turma e uma aula em um dia e horario
CREATE TABLE turma (
    id           SERIAL PRIMARY KEY,
    nome         VARCHAR(100) NOT NULL,
    instrutor_id INTEGER NOT NULL REFERENCES usuario(id),
    data         DATE NOT NULL,
    horario      TIME NOT NULL,
    duracao_min  INTEGER NOT NULL DEFAULT 30,
    capacidade   INTEGER NOT NULL CHECK (capacidade > 0),
    UNIQUE (instrutor_id, data, horario)  -- instrutor nao da duas aulas ao mesmo tempo
);

-- Catalogo de planos que o estudio vende (cadastrado pelo admin)
CREATE TABLE plano (
    id            SERIAL PRIMARY KEY,
    nome          VARCHAR(100) NOT NULL,
    aulas_total   INTEGER NOT NULL CHECK (aulas_total > 0),
    valor         NUMERIC(10, 2) NOT NULL CHECK (valor >= 0),
    validade_dias INTEGER NOT NULL CHECK (validade_dias > 0),
    ativo         BOOLEAN NOT NULL DEFAULT TRUE  -- plano desativado nao aparece para o aluno
);

-- Pacote (mensalidade) do aluno: o plano que ele contratou e quantas aulas ja usou
CREATE TABLE pacote (
    id           SERIAL PRIMARY KEY,
    aluno_id     INTEGER NOT NULL REFERENCES usuario(id),
    plano_id     INTEGER REFERENCES plano(id),
    nome         VARCHAR(100) NOT NULL,
    aulas_total  INTEGER NOT NULL CHECK (aulas_total > 0),
    aulas_usadas INTEGER NOT NULL DEFAULT 0,
    -- aulas que voltaram para o pacote depois de um cancelamento com menos de 24h
    -- (ja usaram a chance: se forem canceladas em cima da hora de novo, sao perdidas)
    aulas_chance_usada INTEGER NOT NULL DEFAULT 0,
    valor       NUMERIC(10, 2) NOT NULL,
    data_inicio  DATE NOT NULL,
    data_fim     DATE NOT NULL,
    encerrado    BOOLEAN NOT NULL DEFAULT FALSE  -- TRUE quando o aluno troca de plano
);

-- Aluno marcou uma aula
CREATE TABLE agendamento (
    id                  SERIAL PRIMARY KEY,
    aluno_id            INTEGER NOT NULL REFERENCES usuario(id),
    turma_id            INTEGER NOT NULL REFERENCES turma(id),
    pacote_id           INTEGER REFERENCES pacote(id),  -- de qual pacote saiu a aula
    status              VARCHAR(20) NOT NULL DEFAULT 'agendado' CHECK (status IN ('agendado', 'cancelado')),
    criado_em           TIMESTAMP NOT NULL DEFAULT NOW(),
    chance_usada        BOOLEAN NOT NULL DEFAULT FALSE,  -- e um reagendamento (sem nova chance)
    cancelado_em       TIMESTAMP,
    cancelamento_tardio BOOLEAN NOT NULL DEFAULT FALSE,  -- cancelou com menos de 24h
    perdeu_aula         BOOLEAN NOT NULL DEFAULT FALSE   -- a aula NAO voltou para o pacote
);

-- O aluno so pode ter um agendamento ativo por turma
-- (os cancelados ficam guardados para o historico)
CREATE UNIQUE INDEX agendamento_ativo_unico
    ON agendamento (aluno_id, turma_id) WHERE status = 'agendado';

-- Instrutor registra se o aluno veio na aula
CREATE TABLE presenca (
    id             SERIAL PRIMARY KEY,
    agendamento_id INTEGER NOT NULL UNIQUE REFERENCES agendamento(id),
    presente       BOOLEAN NOT NULL,
    registrado_em  TIMESTAMP NOT NULL DEFAULT NOW()
);
