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

- UC01 Agendar Aula: o aluno vê as turmas, agenda, cancela e acompanha o histórico e o pacote.
- UC02 Registrar Frequência: o instrutor vê as turmas do dia e faz a chamada.
- UC03 Cadastrar Turma: o admin cadastra turmas respeitando os horários do estúdio.
- Extra: o admin cadastra alunos, professores e o catálogo de planos; o aluno escolhe ou troca o próprio plano.

Roteiro da apresentação: [docs/roteiro-demonstracao.md](docs/roteiro-demonstracao.md)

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
| Instrutor (manhã) | ana@pilatesflow.com, bruno@pilatesflow.com |
| Instrutor (tarde) | juliana@pilatesflow.com, rafael@pilatesflow.com |
| Aluno | carla@email.com, diego@email.com, elisa@email.com |

Dica: rode `python -m backend.criar_banco` no dia da apresentação, assim as aulas de exemplo ficam no dia certo.

## Regras do estúdio

- Aulas de 30 minutos, de segunda a sexta.
- Manhã: 07:00 até 10:30 (última aula). Tarde: 14:00 até 18:30 (última aula).
- Cada agendamento gasta 1 aula do pacote.
- Ao trocar de plano, o pacote atual é encerrado e o novo começa no mesmo dia; as aulas futuras já agendadas passam para o pacote novo.
- Cancelamento com 24h ou mais de antecedência: a aula volta para o pacote.
- Cancelamento com menos de 24h: cada aula tem uma chance e volta para o pacote. Se a aula reagendada for cancelada de novo com menos de 24h, ela é perdida. O sistema avisa num pop-up antes de confirmar.
