-- PilatesFlow - criacao das tabelas
-- ATENCAO: apaga as tabelas antigas e cria de novo (os dados sao perdidos)

DROP TABLE IF EXISTS presenca;
DROP TABLE IF EXISTS agendamento;
DROP TABLE IF EXISTS pacote;
DROP TABLE IF EXISTS turma;
DROP TABLE IF EXISTS usuario;

-- Pessoas que usam o sistema
CREATE TABLE usuario (
    id         SERIAL PRIMARY KEY,
    nome       VARCHAR(100) NOT NULL,
    email      VARCHAR(100) NOT NULL UNIQUE,
    senha_hash TEXT NOT NULL,
    perfil     VARCHAR(20) NOT NULL CHECK (perfil IN ('aluno', 'instrutor', 'admin')),
    criado_em  TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Cada turma e uma aula em um dia e horario
CREATE TABLE turma (
    id           SERIAL PRIMARY KEY,
    nome         VARCHAR(100) NOT NULL,
    instrutor_id INTEGER NOT NULL REFERENCES usuario(id),
    data         DATE NOT NULL,
    horario      TIME NOT NULL,
    duracao_min  INTEGER NOT NULL DEFAULT 50,
    capacidade   INTEGER NOT NULL CHECK (capacidade > 0)
);

-- Pacote (mensalidade) do aluno: quantas aulas ele pode fazer
CREATE TABLE pacote (
    id           SERIAL PRIMARY KEY,
    aluno_id     INTEGER NOT NULL REFERENCES usuario(id),
    nome         VARCHAR(100) NOT NULL,
    aulas_total  INTEGER NOT NULL CHECK (aulas_total > 0),
    aulas_usadas INTEGER NOT NULL DEFAULT 0,
    valor        NUMERIC(10, 2) NOT NULL,
    data_inicio  DATE NOT NULL,
    data_fim     DATE NOT NULL
);

-- Aluno marcou uma aula
CREATE TABLE agendamento (
    id        SERIAL PRIMARY KEY,
    aluno_id  INTEGER NOT NULL REFERENCES usuario(id),
    turma_id  INTEGER NOT NULL REFERENCES turma(id),
    pacote_id INTEGER REFERENCES pacote(id),  -- de qual pacote saiu a aula
    status   VARCHAR(20) NOT NULL DEFAULT 'agendado' CHECK (status IN ('agendado', 'cancelado')),
    criado_em TIMESTAMP NOT NULL DEFAULT NOW(),
    UNIQUE (aluno_id, turma_id)
);

-- Instrutor registra se o aluno veio na aula
CREATE TABLE presenca (
    id             SERIAL PRIMARY KEY,
    agendamento_id INTEGER NOT NULL UNIQUE REFERENCES agendamento(id),
    presente       BOOLEAN NOT NULL,
    registrado_em  TIMESTAMP NOT NULL DEFAULT NOW()
);
