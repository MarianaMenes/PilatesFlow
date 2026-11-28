# Roteiro de demonstração: PilatesFlow

Apresentação: quinta-feira, 03/12/2026. Duração: de 12 a 15 minutos.

O roteiro segue os casos de uso: **UC01** (aluno), **UC02** (instrutor), **UC03** (admin). No fim entram os extras: professores, planos e troca de plano.

---

## 0. Preparação (na manhã da apresentação)

No terminal do VS Code, na pasta do projeto:

```powershell
.\venv\Scripts\python.exe -m backend.criar_banco                     # recria os dados de exemplo com as datas de hoje
.\venv\Scripts\python.exe -m uvicorn backend.main:app --reload       # liga o servidor
```

Num computador novo, siga antes o passo a passo do [README](../README.md#como-rodar-windows).

Checklist:

- [ ] O endereço http://127.0.0.1:8000/api/status mostra `"api": "ok", "banco": "ok"`.
- [ ] O navegador está aberto em http://127.0.0.1:8000/login.html. Zoom em 125% ajuda no projetor.
- [ ] Você sabe de cor a senha de demonstração (`SENHA_DEMO` do `.env`). Todos os usuários de exemplo usam essa senha.
- [ ] Notificações estão desligadas e as outras abas estão fechadas.
- [ ] Na véspera, você fez o roteiro inteiro uma vez. Depois disso, rode o `criar_banco` de novo para limpar.

**Para trocar de usuário, use sempre o botão "Sair"** no canto superior direito.

### Logins

| Perfil | E-mail |
|---|---|
| Aluna | carla@email.com |
| Aluna | elisa@email.com |
| Instrutora (manhã) | ana@pilatesflow.com |
| Administrador | admin@pilatesflow.com |

### O que o banco tem no dia

Valores logo depois de rodar o `criar_banco`:

- Aulas de 30 minutos, de segunda a sexta. Manhã das 07:00 às 10:30 com **Ana** e **Bruno**. Tarde das 14:00 às 18:30 com **Juliana** e **Rafael**.
- **Hoje (quinta, 03/12):**
  - turma das 07:00 da Ana com Carla, Diego e Elisa;
  - turma das 14:00 da Juliana com Carla e Elisa.
- **Histórico:** Carla esteve presente na terça (01/12) e na quarta (02/12). Diego faltou na quarta.
- **Pacotes:**
  - Carla: 8 aulas, 4 disponíveis;
  - Diego: 4 aulas, 2 disponíveis;
  - Elisa: 12 aulas, 10 disponíveis.

---

## 1. Abertura (1 min)

> "O PilatesFlow é um sistema web para estúdios de pilates. Ele tem três perfis: o **aluno**, que agenda e cancela aulas e acompanha o pacote; o **instrutor**, que vê as turmas do dia e faz a chamada; e o **administrador**, que cadastra turmas, professores, alunos e planos. Foi feito com FastAPI no backend, HTML, CSS e JavaScript puros no frontend, e PostgreSQL."

---

## 2. UC01: Agendar Aula (aluna Carla, 3 min)

1. Entre como **carla@email.com**.
   - Mostre que o login leva direto para a tela de **Turmas**, a tela do perfil aluno.
2. Mostre o **resumo do pacote** no topo: "Mensal 8 aulas: 4 de 8 aulas disponíveis".
3. Mostre a caixa amarela com as **regras de cancelamento** (você vai usá-la no passo 3).
4. No filtro **Dia**, escolha **segunda, 07/12**.
   - Mostre que as aulas vão de 30 em 30 minutos, com instrutor e vagas.
5. Clique em **Agendar** na aula das 08:00. Pontos para mostrar:
   - a mensagem de sucesso;
   - o pacote caiu para **3 disponíveis**;
   - a vaga diminuiu;
   - a linha mostra **Agendada**.
6. Vá em **Minhas aulas** e mostre:
   - **Meu pacote:** aulas usadas e disponíveis, validade e valor.
   - **Próximas aulas:** a de segunda.
   - **Histórico:** terça e quarta com "Presente". A aula de hoje às 07:00 aparece como "Aguardando registro", e vai ser marcada no UC02.
7. Clique em **Cancelar** na aula de segunda. Abre o **pop-up amarelo**: *"Faltam mais de 24 horas... volta para o seu pacote"*. Confirme e mostre que o pacote voltou para **4 disponíveis**.

> Se perguntarem: o sistema não deixa agendar uma aula que já começou, uma turma lotada, a mesma aula duas vezes, ou sem pacote válido na data da aula.

---

## 3. Regra das 24 horas (aluna Elisa, 2 min)

> "Cada aula tem **uma chance** de ser cancelada com menos de 24 horas. Na primeira vez ela volta para o pacote. Se o aluno reagendar e cancelar de novo em cima da hora, perde a aula."

1. Clique em **Sair** e entre como **elisa@email.com**. O pacote mostra 10 aulas disponíveis.
2. Em **Turmas**, escolha **sexta, 04/12**. Agende uma aula num horário **anterior ao horário atual**: se você estiver apresentando às 10h, escolha 08:00. Assim faltam menos de 24 horas. O pacote cai para 9.
3. Clique em **Cancelar**. Abre o **pop-up amarelo**: *"Como é o primeiro cancelamento desta aula, ela volta... Atenção: se reagendar e cancelar de novo com menos de 24 horas, perde a aula."* Confirme. O pacote volta para 10.
4. Agende de novo na sexta, por exemplo às 08:30. O pacote cai para 9.
5. Vá em **Minhas aulas**. A aula aparece com a etiqueta vermelha **"Reagendada"**.
6. Clique em **Cancelar**. Abre o **pop-up vermelho**: *"Atenção: você vai perder esta aula... Se cancelar agora, você PERDE esta aula."*
7. Confirme. Pontos para mostrar:
   - o pacote **continua em 9**;
   - o histórico mostra **"Cancelada (aula perdida)"**.

> Dica: o pop-up pergunta à API o que vai acontecer **antes** de cancelar, e a API confere a regra de novo na hora de cancelar. O frontend não decide sozinho.

---

## 4. UC02: Registrar Frequência (instrutora Ana, 2 min)

1. Clique em **Sair** e entre como **ana@pilatesflow.com**. O login vai direto para **Turmas do dia** e mostra só as turmas dela de hoje.
2. Mostre a turma das **07:00** com 3 alunos e a etiqueta **"Pendente (0/3)"**.
3. Clique em **Abrir chamada**.
4. Clique em **Salvar chamada** sem marcar ninguém. Aparece o erro pedindo para marcar todos os alunos.
5. Marque **Carla** e **Elisa** como Presente e **Diego** como Faltou. Clique em **Salvar chamada**.
6. A turma passa a mostrar **"Feita"**.
7. Mostre o calendário, que permite consultar outros dias. Faça isso falando, sem precisar clicar.

> Regras: o instrutor só vê as turmas **dele** e não registra presença de dia futuro. Se salvar de novo, a chamada é corrigida.

---

## 5. UC03: Cadastrar Turma, mais professores e planos (admin, 4 min)

1. Clique em **Sair** e entre como **admin@pilatesflow.com**. O login cai na tela **Turmas**.
2. **Mostre as validações:**
   - Turma com **Ana**, **segunda 07/12**, **07:00**: erro *"Ana Souza já tem uma turma nesse dia e horário"*.
   - Dia **sábado 05/12**: erro *"O estúdio só tem aulas de segunda a sexta"*.
   - Ao trocar o instrutor, o campo **Horário** mostra só os horários do período dele.
3. **Cadastre uma professora** em **Alunos e professores → Cadastrar professor**:
   - Paula Ribeiro, paula@pilatesflow.com, uma senha qualquer, período **Manhã**.
4. **Cadastre a turma** em **Turmas**:
   - Pilates Gestante, **Paula Ribeiro**, **segunda 07/12**, **09:00**, capacidade 3.
   - A turma aparece na lista "Turmas do dia".
5. **Cadastre um plano** em **Planos**:
   - Trimestral 30 aulas, 30 aulas, R$ 800, validade 90 dias.
   - Ao cadastrar um plano, o admin **não escolhe aluno**. O plano entra no catálogo, e cada aluno escolhe o seu.
6. **Cadastre um aluno** em **Alunos e professores → Cadastrar aluno**:
   - Gabriel Santos, gabriel@email.com, uma senha que você vai lembrar, plano inicial **Mensal 8 aulas**.

---

## 6. Fechamento: o aluno novo agenda e troca de plano (2 min)

1. Clique em **Sair** e entre como **gabriel@email.com**.
2. Em **Turmas**, escolha **segunda 07/12** e agende **Pilates Gestante às 09:00 com a Paula**, a turma que acabou de ser criada.
3. Em **Minhas aulas → Trocar de plano**, clique em **Escolher** no **Trimestral 30 aulas**.
4. O pop-up explica que o pacote atual é encerrado hoje e que a aula já agendada passa para o pacote novo. Confirme.
5. **Meu pacote** mostra **Trimestral 30 aulas: 1 usada, 29 disponíveis**.

> "Este é o fluxo completo: o admin cadastra a professora, a turma e o plano; o aluno entra, agenda e troca de plano sozinho."

---

## 7. Perguntas prováveis

| Pergunta | Resposta curta |
|---|---|
| Como as senhas são guardadas? | Nunca em texto puro. O sistema guarda um hash PBKDF2 com sal (`backend/seguranca.py`). A senha do banco e a chave secreta ficam no `.env`, que não vai para o GitHub. |
| Como funciona o login? | A API gera um token assinado com a `SECRET_KEY`, que vale por 12 horas. Toda rota confere o token e o **perfil no backend**, então esconder um botão no frontend não basta para burlar. |
| E se dois alunos pegarem a última vaga ao mesmo tempo? | O agendamento roda numa transação que trava a turma (`SELECT ... FOR UPDATE`). O segundo aluno espera e recebe "Turma lotada". |
| Onde está a regra das 24 horas? | Em `backend/routers/agendamentos.py`, na função `regra_cancelamento`. |
| Por que SQL puro e não ORM? | Para deixar as consultas visíveis e simples de explicar. |
| O que ficou para depois? | Pagamento online, editar e excluir turmas, recuperação de senha, avisos por e-mail, relatórios de frequência e publicação em servidor. |

---

## Plano B

| Problema | O que fazer |
|---|---|
| O site não abre | Veja se o terminal do `uvicorn` ainda está rodando. Se não estiver, rode `.\venv\Scripts\python.exe -m uvicorn backend.main:app --reload` de novo. |
| `/api/status` mostra erro no banco | Abra o PowerShell como admin e rode `Start-Service postgresql-x64-17`. |
| Os dados ficaram bagunçados | Rode `.\venv\Scripts\python.exe -m backend.criar_banco`. Ele **apaga tudo** e recria os exemplos. Depois entre de novo no site. |
| A tela ficou num usuário errado | Clique em **Sair** e entre de novo. |
| A regra de 24h não aparece amarela ou vermelha | A aula escolhida está a mais de 24 horas. Escolha um horário de sexta **anterior** ao horário atual. |
