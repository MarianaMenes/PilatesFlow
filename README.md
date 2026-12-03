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

## Como rodar (Windows)

Leva uns 20 minutos na primeira vez. Depois, para usar de novo, basta o passo 6.

### 1. Instale os programas (só na primeira vez)

| Programa | Onde baixar | Atenção |
|---|---|---|
| **Python 3.13** | https://www.python.org/downloads/ | Na primeira tela do instalador, marque **"Add python.exe to PATH"**. É a versão testada; versões mais novas podem dar erro ao instalar as bibliotecas. |
| **PostgreSQL 17** | https://www.postgresql.org/download/windows/ (botão "Download the installer") | O instalador pede uma **senha para o usuário `postgres`**. **Anote essa senha**, ela vai no `.env`. Deixe a porta **5432**. O "Stack Builder" no fim pode ser fechado. |
| **Git** (opcional) | https://git-scm.com/download/win | Só se for baixar o projeto pelo `git clone`. Sem o Git, baixe o ZIP (passo 2). |

Para conferir o Python, abra o PowerShell e digite `python --version`. Precisa aparecer `Python 3.13.x`.

### 2. Baixe o projeto

- **Com Git:** `git clone https://github.com/MarianaMenes/PilatesFlow.git`
- **Sem Git:** no GitHub, clique no botão verde **Code → Download ZIP** e extraia o ZIP (botão direito → "Extrair tudo").

### 3. Abra um terminal na pasta do projeto

É a pasta que tem o `README.md`, a `backend` e a `frontend`.

- **No VS Code:** menu *Arquivo → Abrir Pasta*, escolha a pasta do projeto e depois *Terminal → Novo Terminal*.
- **Sem VS Code:** abra a pasta no Explorador de Arquivos, clique com o botão direito num espaço vazio e escolha **"Abrir no Terminal"**.

### 4. Instale as bibliotecas do projeto

Copie e cole um comando por vez:

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

O primeiro cria o ambiente virtual (a pasta `venv`). O segundo instala FastAPI, Uvicorn, psycopg2 e python-dotenv **dentro** dele.

### 5. Configure o `.env` e crie o banco

```powershell
Copy-Item .env.example .env
notepad .env
```

No Bloco de Notas, preencha os campos e salve:

| Campo | O que colocar |
|---|---|
| `DB_PASSWORD` | A senha do usuário `postgres`, a que você anotou na instalação do PostgreSQL |
| `SECRET_KEY` | Qualquer texto grande e aleatório, por exemplo `pilates-chave-8f3k29xq` |
| `SENHA_DEMO` | A senha que os usuários de exemplo vão usar para entrar |

Os outros campos podem ficar como estão. Depois crie o banco, as tabelas e os dados de exemplo:

```powershell
.\venv\Scripts\python.exe -m backend.criar_banco
```

Tem que aparecer **"Banco pronto!"** no final. ⚠️ Esse comando **apaga e recria** os dados. Use quando quiser voltar ao estado inicial.

### 6. Ligue o servidor

```powershell
.\venv\Scripts\python.exe -m uvicorn backend.main:app --reload
```

Deixe esse terminal aberto e acesse **http://127.0.0.1:8000** no navegador. Para desligar, aperte `Ctrl + C` no terminal.

### 7. Teste rápido

1. Abra http://127.0.0.1:8000/api/status. Tem que aparecer `"api": "ok"` e `"banco": "ok"`.
2. Entre como `carla@email.com` com a `SENHA_DEMO`, agende uma aula e veja em **Minhas aulas**.
3. Clique em **Sair**, entre como `ana@pilatesflow.com` e veja as **Turmas do dia**.
4. Clique em **Sair**, entre como `admin@pilatesflow.com` e cadastre uma turma.

### Problemas comuns

| Mensagem | O que fazer |
|---|---|
| `'python' não é reconhecido...`, ou abre a Microsoft Store | O Python foi instalado sem o "Add to PATH". Rode o instalador de novo, escolha **Modify** e marque **"Add Python to environment variables"**. Depois feche e abra o terminal. |
| Erro no `pip install` falando de `pg_config` ou de "building wheel" | A versão do Python é mais nova do que a testada. Instale o **Python 3.13**. |
| `Erro: não consegui conectar no PostgreSQL` | A senha no `DB_PASSWORD` está errada ou o PostgreSQL está desligado. Para ligar: tecla Windows → **Serviços** → `postgresql-x64-17` → **Iniciar**. |
| `Erro: preencha SENHA_DEMO` ou `SECRET_KEY` | Faltou preencher esse campo no `.env` ou faltou salvar o arquivo. |
| `"banco": "erro..."` no `/api/status` | Rode o passo 5 de novo e confira a mensagem. |
| `address already in use` ou porta 8000 ocupada | Use outra porta: `...uvicorn backend.main:app --reload --port 8001` e acesse http://127.0.0.1:8001 |
| `execução de scripts foi desabilitada` | Aparece quando se usa o `activate` do venv. Use os comandos deste README, que chamam `.\venv\Scripts\python.exe` direto. |

## Usuários de exemplo

Todos usam a senha definida em `SENHA_DEMO` no `.env`.

| Perfil | E-mail |
|---|---|
| Administrador | admin@pilatesflow.com |
| Instrutor (manhã) | ana@pilatesflow.com, bruno@pilatesflow.com |
| Instrutor (tarde) | juliana@pilatesflow.com, rafael@pilatesflow.com |
| Aluno | carla@email.com, diego@email.com, elisa@email.com |

Dica: os dados de exemplo usam datas a partir do dia em que o `criar_banco` rodou. Rode o comando no dia da apresentação, assim as aulas de exemplo ficam no dia certo.

## Regras do estúdio

- Aulas de 30 minutos, de segunda a sexta.
- Manhã: 07:00 até 10:30 (última aula). Tarde: 14:00 até 18:30 (última aula).
- Cada agendamento gasta 1 aula do pacote.
- Ao trocar de plano, o pacote atual é encerrado e o novo começa no mesmo dia; as aulas futuras já agendadas passam para o pacote novo.
- Cancelamento com 24h ou mais de antecedência: a aula volta para o pacote.
- Cancelamento com menos de 24h: cada aula tem uma chance e volta para o pacote. Se a aula reagendada for cancelada de novo com menos de 24h, ela é perdida. O sistema avisa num pop-up antes de confirmar.

## Deploy na Vercel

O `vercel.json` aponta para `backend/main.py` (variável `app`); o próprio FastAPI serve as páginas do `frontend/`.

Na Vercel, em **Settings → Environment Variables**, cadastre:

| Variável | Valor |
|---|---|
| `DATABASE_URL` | URL do PostgreSQL na nuvem (ex.: Neon/Supabase), ex.: `postgresql://usuario:senha@host:5432/banco?sslmode=require` |
| `SECRET_KEY` | Texto grande e aleatório |

O banco da nuvem precisa ter as tabelas: rode `banco/schema.sql` (e, se quiser, `banco/dados_exemplo.sql`) nele antes do primeiro acesso.
