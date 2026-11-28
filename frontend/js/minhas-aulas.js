// Pagina do aluno: pacote, proximas aulas e historico
exigirLogin("aluno");
montarMenu();

async function carregarPacote() {
  const caixa = document.getElementById("pacote");
  try {
    const pacote = await chamarApi("GET", "/api/meu-pacote");
    if (!pacote) {
      caixa.innerHTML = '<span class="vazio">Você ainda não tem pacote.</span>';
      return;
    }
    const restantes = pacote.aulas_total - pacote.aulas_usadas;
    const situacao = pacote.ativo
      ? '<span class="etiqueta verde">Ativo</span>'
      : '<span class="etiqueta vermelha">Vencido</span>';
    caixa.innerHTML =
      "<p><strong>" + escaparHtml(pacote.nome) + "</strong> " + situacao + "</p>" +
      "<p>Aulas: " + pacote.aulas_usadas + " usadas, <strong>" + restantes + " disponíveis</strong> (total " + pacote.aulas_total + ")</p>" +
      "<p>Validade: " + formatarData(pacote.data_inicio) + " até " + formatarData(pacote.data_fim) + "</p>" +
      "<p>Valor: R$ " + Number(pacote.valor).toFixed(2).replace(".", ",") + "</p>";
  } catch (erro) {
    caixa.textContent = erro.message;
  }
}

// Texto da coluna "Situacao" no historico
function situacaoDaAula(aula) {
  if (aula.status === "cancelado" && aula.perdeu_aula) {
    return '<span class="etiqueta vermelha">Cancelada (aula perdida)</span>';
  }
  if (aula.status === "cancelado") return '<span class="etiqueta cinza">Cancelada</span>';
  if (aula.presente === true) return '<span class="etiqueta verde">Presente</span>';
  if (aula.presente === false) return '<span class="etiqueta vermelha">Faltou</span>';
  // Aula ja passou, mas o instrutor ainda nao marcou a presenca
  return '<span class="etiqueta azul">Aguardando registro</span>';
}

async function carregarAulas() {
  const proximas = document.getElementById("lista-proximas");
  const historico = document.getElementById("lista-historico");
  try {
    const aulas = await chamarApi("GET", "/api/minhas-aulas");
    let htmlProximas = "";
    let htmlHistorico = "";

    for (const aula of aulas) {
      const colunas =
        "<td>" + formatarData(aula.data) + "</td>" +
        "<td>" + formatarHora(aula.horario) + "</td>" +
        "<td>" + escaparHtml(aula.nome) + "</td>" +
        "<td>" + escaparHtml(aula.instrutor) + "</td>";

      if (aula.futura && aula.status === "agendado") {
        // Avisa que a aula ja e um reagendamento (sem nova chance)
        let aviso = "";
        if (aula.chance_usada) {
          aviso = '<span class="etiqueta vermelha" title="Se cancelar com menos de 24h, a aula é perdida">Reagendada</span> ';
        }
        htmlProximas += "<tr>" + colunas +
          "<td>" + aviso + '<button class="cancelar" onclick="cancelar(' + aula.id + ')">Cancelar</button></td></tr>';
      } else {
        // O historico fica com a mais recente primeiro
        htmlHistorico = "<tr>" + colunas + "<td>" + situacaoDaAula(aula) + "</td></tr>" + htmlHistorico;
      }
    }

    proximas.innerHTML = htmlProximas ||
      '<tr><td colspan="5" class="vazio">Nenhuma aula agendada. <a href="turmas.html">Agendar agora</a></td></tr>';
    historico.innerHTML = htmlHistorico ||
      '<tr><td colspan="5" class="vazio">Nenhuma aula no histórico.</td></tr>';
  } catch (erro) {
    proximas.innerHTML = '<tr><td colspan="5">' + escaparHtml(erro.message) + "</td></tr>";
  }
}

function cancelar(agendamentoId) {
  cancelarAgendamento(agendamentoId, atualizar);
}

function atualizar() {
  carregarPacote();
  carregarAulas();
}

atualizar();
