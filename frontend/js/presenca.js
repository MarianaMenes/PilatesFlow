// Pagina do instrutor: turmas do dia e chamada (UC02)
exigirLogin("instrutor");
montarMenu();

const campoData = document.getElementById("filtro-data");
let turmaAberta = null; // id da turma com a chamada aberta
let alunosDaChamada = [];

// Comeca mostrando o dia de hoje
campoData.value = hojeTexto();

async function carregarTurmas() {
  const corpo = document.getElementById("lista-turmas");
  try {
    const turmas = await chamarApi("GET", "/api/instrutor/turmas?data=" + campoData.value);
    if (turmas.length === 0) {
      corpo.innerHTML = '<tr><td colspan="5" class="vazio">Você não tem turmas neste dia.</td></tr>';
      return;
    }

    let html = "";
    for (const turma of turmas) {
      // Situacao da chamada
      let situacao = "";
      if (turma.alunos === 0) {
        situacao = '<span class="etiqueta cinza">Sem alunos</span>';
      } else if (turma.registradas === turma.alunos) {
        situacao = '<span class="etiqueta verde">Feita</span>';
      } else {
        situacao = '<span class="etiqueta azul">Pendente (' + turma.registradas + "/" + turma.alunos + ")</span>";
      }

      let botao = "";
      if (turma.alunos > 0) {
        botao = '<button onclick="abrirChamada(' + turma.id + ')">Abrir chamada</button>';
      }

      html +=
        "<tr>" +
        "<td>" + formatarHora(turma.horario) + "</td>" +
        "<td>" + escaparHtml(turma.nome) + "</td>" +
        "<td>" + turma.alunos + " de " + turma.capacidade + "</td>" +
        "<td>" + situacao + "</td>" +
        "<td>" + botao + "</td>" +
        "</tr>";
    }
    corpo.innerHTML = html;
  } catch (erro) {
    corpo.innerHTML = '<tr><td colspan="5">' + escaparHtml(erro.message) + "</td></tr>";
  }
}

// Mostra a lista de alunos da turma para marcar presenca
async function abrirChamada(turmaId) {
  try {
    const dados = await chamarApi("GET", "/api/instrutor/turmas/" + turmaId + "/alunos");
    turmaAberta = turmaId;
    alunosDaChamada = dados.alunos;

    document.getElementById("titulo-chamada").textContent =
      "Chamada: " + dados.turma.nome + " — " + formatarData(dados.turma.data) + " às " + formatarHora(dados.turma.horario);

    let html = "";
    for (const aluno of alunosDaChamada) {
      const nomeCampo = "presenca-" + aluno.agendamento_id;
      // Se ja foi marcado antes, deixa a opcao selecionada
      const marcadoPresente = aluno.presente === true ? " checked" : "";
      const marcadoFaltou = aluno.presente === false ? " checked" : "";
      html +=
        "<tr>" +
        "<td>" + escaparHtml(aluno.aluno) + "</td>" +
        '<td><input type="radio" name="' + nomeCampo + '" value="sim"' + marcadoPresente + "></td>" +
        '<td><input type="radio" name="' + nomeCampo + '" value="nao"' + marcadoFaltou + "></td>" +
        "</tr>";
    }
    document.getElementById("lista-alunos").innerHTML = html;

    const caixa = document.getElementById("chamada");
    caixa.hidden = false;
    caixa.scrollIntoView({ behavior: "smooth" });
  } catch (erro) {
    mostrarMensagem(erro.message, "erro");
  }
}

document.getElementById("botao-todos").addEventListener("click", function () {
  for (const aluno of alunosDaChamada) {
    document.querySelector('input[name="presenca-' + aluno.agendamento_id + '"][value="sim"]').checked = true;
  }
});

document.getElementById("botao-salvar").addEventListener("click", async function () {
  // Junta as marcacoes; avisa se faltou marcar algum aluno
  const presencas = [];
  for (const aluno of alunosDaChamada) {
    const marcado = document.querySelector('input[name="presenca-' + aluno.agendamento_id + '"]:checked');
    if (!marcado) {
      mostrarMensagem("Marque presente ou faltou para " + aluno.aluno + ".", "erro");
      return;
    }
    presencas.push({ agendamento_id: aluno.agendamento_id, presente: marcado.value === "sim" });
  }

  try {
    const resposta = await chamarApi("POST", "/api/instrutor/turmas/" + turmaAberta + "/presencas", {
      presencas: presencas,
    });
    mostrarMensagem(resposta.mensagem, "sucesso");
    document.getElementById("chamada").hidden = true;
    carregarTurmas();
  } catch (erro) {
    mostrarMensagem(erro.message, "erro");
  }
});

campoData.addEventListener("change", function () {
  document.getElementById("chamada").hidden = true;
  carregarTurmas();
});

document.getElementById("botao-hoje").addEventListener("click", function () {
  campoData.value = hojeTexto();
  document.getElementById("chamada").hidden = true;
  carregarTurmas();
});

carregarTurmas();
