// Pagina do admin: UC03 Cadastrar Turma e lista de turmas do dia
exigirLogin("admin");
montarMenu();

let instrutores = [];
let horarios = { manha: [], tarde: [] };

const campoInstrutor = document.getElementById("turma-instrutor");
const campoHorario = document.getElementById("turma-horario");
const campoDataTurma = document.getElementById("turma-data");
const campoFiltro = document.getElementById("filtro-data");

const nomesPeriodo = { manha: "manhã", tarde: "tarde" };

// Carrega instrutores e horarios para montar o formulario
async function carregarFormulario() {
  try {
    instrutores = await chamarApi("GET", "/api/admin/instrutores");
    horarios = await chamarApi("GET", "/api/admin/horarios");

    let html = "";
    for (const instrutor of instrutores) {
      html += '<option value="' + instrutor.id + '">' +
        escaparHtml(instrutor.nome) + " (" + nomesPeriodo[instrutor.periodo] + ")</option>";
    }
    campoInstrutor.innerHTML = html;
    atualizarHorarios();
  } catch (erro) {
    mostrarMensagem(erro.message, "erro");
  }
}

// So mostra os horarios do periodo do instrutor escolhido
function atualizarHorarios() {
  const instrutor = instrutores.find(i => String(i.id) === campoInstrutor.value);
  if (!instrutor) return;

  let html = "";
  for (const horario of horarios[instrutor.periodo]) {
    html += '<option value="' + horario + '">' + horario + "</option>";
  }
  campoHorario.innerHTML = html;
}

campoInstrutor.addEventListener("change", atualizarHorarios);

// Lista as turmas do dia escolhido no filtro
async function carregarTurmas() {
  const corpo = document.getElementById("lista-turmas");
  try {
    const turmas = await chamarApi("GET", "/api/admin/turmas?data=" + campoFiltro.value);
    if (turmas.length === 0) {
      corpo.innerHTML = '<tr><td colspan="4" class="vazio">Nenhuma turma neste dia.</td></tr>';
      return;
    }
    let html = "";
    for (const turma of turmas) {
      html +=
        "<tr>" +
        "<td>" + formatarHora(turma.horario) + "</td>" +
        "<td>" + escaparHtml(turma.nome) + "</td>" +
        "<td>" + escaparHtml(turma.instrutor) + "</td>" +
        "<td>" + turma.ocupadas + " de " + turma.capacidade + "</td>" +
        "</tr>";
    }
    corpo.innerHTML = html;
  } catch (erro) {
    corpo.innerHTML = '<tr><td colspan="4">' + escaparHtml(erro.message) + "</td></tr>";
  }
}

campoFiltro.addEventListener("change", carregarTurmas);

document.getElementById("form-turma").addEventListener("submit", async function (evento) {
  evento.preventDefault();
  const dados = {
    nome: document.getElementById("turma-nome").value,
    instrutor_id: Number(campoInstrutor.value),
    data: campoDataTurma.value,
    horario: campoHorario.value,
    capacidade: Number(document.getElementById("turma-capacidade").value),
  };
  try {
    const resposta = await chamarApi("POST", "/api/admin/turmas", dados);
    mostrarMensagem(resposta.mensagem, "sucesso");
    // Mostra a lista do dia da turma nova
    campoFiltro.value = dados.data;
    carregarTurmas();
  } catch (erro) {
    mostrarMensagem(erro.message, "erro");
  }
});

// Comeca com a data de hoje
campoDataTurma.value = hojeTexto();
campoFiltro.value = hojeTexto();
carregarFormulario();
carregarTurmas();
