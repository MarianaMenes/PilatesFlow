// Pagina do aluno: lista as turmas e deixa agendar/cancelar (UC01)
exigirLogin("aluno");
montarMenu();

// Mostra quantas aulas o aluno ainda tem
async function carregarPacote() {
  const caixa = document.getElementById("resumo-pacote");
  try {
    const pacote = await chamarApi("GET", "/api/meu-pacote");
    if (!pacote) {
      caixa.innerHTML = "<strong>Você ainda não tem pacote.</strong> Fale com a recepção.";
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

// Monta a tabela de turmas
async function carregarTurmas() {
  const corpo = document.getElementById("lista-turmas");
  try {
    const turmas = await chamarApi("GET", "/api/turmas");
    if (turmas.length === 0) {
      corpo.innerHTML = '<tr><td colspan="6" class="vazio">Nenhuma turma disponível.</td></tr>';
      return;
    }

    let html = "";
    for (const turma of turmas) {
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
        "<td>" + formatarData(turma.data) + "</td>" +
        "<td>" + formatarHora(turma.horario) + "</td>" +
        "<td>" + escaparHtml(turma.nome) + "</td>" +
        "<td>" + escaparHtml(turma.instrutor) + "</td>" +
        "<td>" + turma.vagas + " de " + turma.capacidade + "</td>" +
        "<td>" + acao + "</td>" +
        "</tr>";
    }
    corpo.innerHTML = html;
  } catch (erro) {
    corpo.innerHTML = '<tr><td colspan="6">' + escaparHtml(erro.message) + "</td></tr>";
  }
}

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
