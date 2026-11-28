# PilatesFlow

Sistema web de gestão para estúdios de pilates. Trabalho da disciplina de Engenharia de Software.

## Tecnologias

- Backend: Python + FastAPI
- Frontend: HTML, CSS e JavaScript puro
- Banco de dados: PostgreSQL

## Perfis

- **Aluno**: agenda e cancela aulas, vê histórico e pacote
- **Instrutor**: vê as turmas do dia e marca presença
- **Administrador**: cadastra turmas, horários, pacotes e mensalidades

## Casos de uso

- UC01 Agendar Aula
- UC02 Registrar Frequência
- UC03 Cadastrar Turma

## Como rodar

1. Crie o ambiente virtual e instale as bibliotecas:
   ```
   python -m venv venv
   .\venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. Copie o `.env.example` para `.env` e preencha a senha do PostgreSQL.
3. Crie o banco `pilatesflow` no PostgreSQL (só na primeira vez):
   ```
   psql -U postgres -c "CREATE DATABASE pilatesflow ENCODING 'UTF8';"
   ```
4. Crie as tabelas e os dados de exemplo (apaga os dados atuais):
   ```
   python -m backend.criar_banco
   ```
5. Ligue o servidor e abra http://127.0.0.1:8000
   ```
   uvicorn backend.main:app --reload
   ```

## Usuários de exemplo

Todos usam a senha definida em `SENHA_DEMO` no `.env`.

| Perfil | E-mail |
|---|---|
| Administrador | admin@pilatesflow.com |
| Instrutor | ana@pilatesflow.com, bruno@pilatesflow.com |
| Aluno | carla@email.com, diego@email.com, elisa@email.com |
