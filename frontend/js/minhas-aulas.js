// Pagina do aluno: pacote, proximas aulas e historico
exigirLogin("aluno");
montarMenu();

let meuPacote = null;       // pacote atual (usado para marcar o plano atual na lista)
let planosCarregados = [];  // planos que vieram da API

async function carregarPacote() {
  const caixa = document.getElementById("pacote");
  try {
    meuPacote = await chamarApi("GET", "/api/meu-pacote");
    if (!meuPacote) {
      caixa.innerHTML = '<span class="vazio">Você ainda não tem plano. Escolha um abaixo.</span>';
      return;
    }
    const restantes = meuPacote.aulas_total - meuPacote.aulas_usadas;
    const situacao = meuPacote.ativo
      ? '<span class="etiqueta verde">Ativo</span>'
      : '<span class="etiqueta vermelha">Vencido</span>';
    caixa.innerHTML =
      "<p><strong>" + escaparHtml(meuPacote.nome) + "</strong> " + situacao + "</p>" +
      "<p>Aulas: " + meuPacote.aulas_usadas + " usadas, <strong>" + restantes + " disponíveis</strong> (total " + meuPacote.aulas_total + ")</p>" +
      "<p>Validade: " + formatarData(meuPacote.data_inicio) + " até " + formatarData(meuPacote.data_fim) + "</p>" +
      "<p>Valor: " + formatarDinheiro(meuPacote.valor) + "</p>";
  } catch (erro) {
    caixa.textContent = erro.message;
  }
}

// Lista os planos que o aluno pode escolher
async function carregarPlanos() {
  const corpo = document.getElementById("lista-planos");
  try {
    const planos = await chamarApi("GET", "/api/planos");
    let html = "";
    for (const plano of planos) {
      let acao = '<button onclick="escolherPlano(' + plano.id + ')">Escolher</button>';
      if (meuPacote && meuPacote.ativo && meuPacote.plano_id === plano.id) {
        acao = '<span class="etiqueta verde">Plano atual</span>';
      }
      html +=
        "<tr>" +
        "<td>" + escaparHtml(plano.nome) + "</td>" +
        "<td>" + plano.aulas_total + "</td>" +
        "<td>" + formatarDinheiro(plano.valor) + "</td>" +
        "<td>" + plano.validade_dias + " dias</td>" +
        "<td>" + acao + "</td>" +
        "</tr>";
    }
    corpo.innerHTML = html || '<tr><td colspan="5" class="vazio">Nenhum plano disponível.</td></tr>';
    planosCarregados = planos;
  } catch (erro) {
    corpo.innerHTML = '<tr><td colspan="5">' + escaparHtml(erro.message) + "</td></tr>";
  }
}

// Pergunta no pop-up antes de trocar o plano
function escolherPlano(planoId) {
  const plano = planosCarregados.find(p => p.id === planoId);
  const fim = formatarData(somarDias(hojeTexto(), plano.validade_dias));

  let texto = "O plano " + plano.nome + " (" + plano.aulas_total + " aulas, " +
    formatarDinheiro(plano.valor) + ") começa hoje e vale até " + fim + ".";
  if (meuPacote) {
    texto = "Seu pacote atual (" + meuPacote.nome + ") será encerrado hoje. " + texto +
      " As aulas que você já agendou passam para o novo pacote.";
  }

  abrirPopup("Trocar de plano?", texto, "aviso", "Confirmar troca", async function () {
    try {
      const resposta = await chamarApi("POST", "/api/meu-pacote/trocar", { plano_id: planoId });
      mostrarMensagem(resposta.mensagem, "sucesso");
    } catch (erro) {
      mostrarMensagem(erro.message, "erro");
    }
    atualizar();
  });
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

async function atualizar() {
  await carregarPacote(); // primeiro o pacote, para saber qual e o plano atual
  carregarPlanos();
  carregarAulas();
}

atualizar();
