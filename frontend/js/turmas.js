// Pagina do aluno: lista as turmas e deixa agendar/cancelar (UC01)
exigirLogin("aluno");
montarMenu();

let todasTurmas = [];   // turmas que vieram da API
let diaEscolhido = null; // dia selecionado no filtro (ex: "2026-12-03")

// Mostra quantas aulas o aluno ainda tem
async function carregarPacote() {
  const caixa = document.getElementById("resumo-pacote");
  try {
    const pacote = await chamarApi("GET", "/api/meu-pacote");
    if (!pacote) {
      caixa.innerHTML = '<strong>Você ainda não tem plano.</strong> <a href="minhas-aulas.html">Escolher um plano</a>';
      return;
    }
    const restantes = pacote.aulas_total - pacote.aulas_usadas;
    caixa.innerHTML =
      "<strong>" + escaparHtml(pacote.nome) + "</strong> — " +
      restantes + " de " + pacote.aulas_total + " aulas disponíveis";
  } catch (erro) {
    caixa.textContent = erro.message;
  }
}

async function carregarTurmas() {
  try {
    todasTurmas = await chamarApi("GET", "/api/turmas");
    montarFiltroDias();
    mostrarTurmasDoDia();
  } catch (erro) {
    document.getElementById("lista-turmas").innerHTML =
      '<tr><td colspan="5">' + escaparHtml(erro.message) + "</td></tr>";
  }
}

// Preenche o <select> com os dias que tem aula
function montarFiltroDias() {
  const dias = [];
  for (const turma of todasTurmas) {
    if (!dias.includes(turma.data)) {
      dias.push(turma.data);
    }
  }
  // Se o dia escolhido sumiu (ou e a primeira vez), pega o primeiro
  if (!dias.includes(diaEscolhido)) {
    diaEscolhido = dias[0] || null;
  }

  let html = "";
  for (const dia of dias) {
    const selecionado = dia === diaEscolhido ? " selected" : "";
    html += '<option value="' + dia + '"' + selecionado + ">" + formatarData(dia) + "</option>";
  }
  document.getElementById("filtro-dia").innerHTML = html;
}

// Monta a tabela so com as turmas do dia escolhido
function mostrarTurmasDoDia() {
  const corpo = document.getElementById("lista-turmas");
  const turmasDoDia = todasTurmas.filter(turma => turma.data === diaEscolhido);

  if (turmasDoDia.length === 0) {
    corpo.innerHTML = '<tr><td colspan="5" class="vazio">Nenhuma turma disponível.</td></tr>';
    return;
  }

  let html = "";
  for (const turma of turmasDoDia) {
    let acao = "";
    if (turma.meu_agendamento_id) {
      acao = '<span class="etiqueta azul">Agendada</span> ' +
             '<button class="cancelar" onclick="cancelar(' + turma.meu_agendamento_id + ')">Cancelar</button>';
    } else if (turma.vagas <= 0) {
      acao = '<span class="etiqueta cinza">Lotada</span>';
    } else {
      acao = '<button onclick="agendar(' + turma.id + ')">Agendar</button>';
    }

    html +=
      "<tr>" +
      "<td>" + formatarHora(turma.horario) + "</td>" +
      "<td>" + escaparHtml(turma.nome) + "</td>" +
      "<td>" + escaparHtml(turma.instrutor) + "</td>" +
      "<td>" + turma.vagas + " de " + turma.capacidade + "</td>" +
      "<td>" + acao + "</td>" +
      "</tr>";
  }
  corpo.innerHTML = html;
}

document.getElementById("filtro-dia").addEventListener("change", function () {
  diaEscolhido = this.value;
  mostrarTurmasDoDia();
});

async function agendar(turmaId) {
  try {
    const resposta = await chamarApi("POST", "/api/agendamentos", { turma_id: turmaId });
    mostrarMensagem(resposta.mensagem, "sucesso");
  } catch (erro) {
    mostrarMensagem(erro.message, "erro");
  }
  atualizar();
}

function cancelar(agendamentoId) {
  cancelarAgendamento(agendamentoId, atualizar);
}

function atualizar() {
  carregarPacote();
  carregarTurmas();
}

atualizar();
