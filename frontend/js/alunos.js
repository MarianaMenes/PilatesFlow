// Pagina do admin: cadastro de alunos e pacotes
exigirLogin("admin");
montarMenu();

const campoAluno = document.getElementById("pacote-aluno");
const campoTipo = document.getElementById("pacote-tipo");

// Data daqui a X dias no formato "2026-12-03"
function somarDias(texto, dias) {
  const [ano, mes, dia] = texto.split("-").map(Number);
  const data = new Date(ano, mes - 1, dia + dias);
  return data.getFullYear() + "-" +
    String(data.getMonth() + 1).padStart(2, "0") + "-" +
    String(data.getDate()).padStart(2, "0");
}

async function carregarAlunos() {
  const corpo = document.getElementById("lista-alunos");
  try {
    const alunos = await chamarApi("GET", "/api/admin/alunos");

    let linhas = "";
    let opcoes = "";
    for (const aluno of alunos) {
      let pacote = '<span class="etiqueta vermelha">Sem pacote</span>';
      let aulas = "-";
      if (aluno.pacote) {
        const situacao = aluno.pacote_ativo ? "" : ' <span class="etiqueta vermelha">Vencido</span>';
        pacote = escaparHtml(aluno.pacote) + " (até " + formatarData(aluno.data_fim) + ")" + situacao;
        aulas = (aluno.aulas_total - aluno.aulas_usadas) + " de " + aluno.aulas_total + " disponíveis";
      }
      linhas +=
        "<tr>" +
        "<td>" + escaparHtml(aluno.nome) + "</td>" +
        "<td>" + escaparHtml(aluno.email) + "</td>" +
        "<td>" + pacote + "</td>" +
        "<td>" + aulas + "</td>" +
        '<td><button class="secundario" onclick="novoPacote(' + aluno.id + ')">Novo pacote</button></td>' +
        "</tr>";
      opcoes += '<option value="' + aluno.id + '">' + escaparHtml(aluno.nome) + "</option>";
    }

    corpo.innerHTML = linhas || '<tr><td colspan="5" class="vazio">Nenhum aluno cadastrado.</td></tr>';
    // Mantem o aluno que estava escolhido no formulario de pacote
    const escolhido = campoAluno.value;
    campoAluno.innerHTML = opcoes;
    if (escolhido) campoAluno.value = escolhido;
  } catch (erro) {
    corpo.innerHTML = '<tr><td colspan="5">' + escaparHtml(erro.message) + "</td></tr>";
  }
}

// Botao "Novo pacote" da tabela: escolhe o aluno e rola ate o formulario
function novoPacote(alunoId) {
  campoAluno.value = alunoId;
  document.getElementById("cartao-pacote").scrollIntoView({ behavior: "smooth" });
}

// Preenche nome, aulas e valor de acordo com o tipo escolhido
function preencherTipo() {
  if (campoTipo.value === "outro") return;
  const [aulas, valor] = campoTipo.value.split("|");
  document.getElementById("pacote-nome").value = "Mensal " + aulas + " aulas";
  document.getElementById("pacote-aulas").value = aulas;
  document.getElementById("pacote-valor").value = valor;
}

campoTipo.addEventListener("change", preencherTipo);

document.getElementById("form-aluno").addEventListener("submit", async function (evento) {
  evento.preventDefault();
  const dados = {
    nome: document.getElementById("aluno-nome").value,
    email: document.getElementById("aluno-email").value,
    senha: document.getElementById("aluno-senha").value,
  };
  try {
    const resposta = await chamarApi("POST", "/api/admin/alunos", dados);
    mostrarMensagem(resposta.mensagem, "sucesso");
    this.reset();
    await carregarAlunos();
    // Ja deixa o aluno novo escolhido no formulario de pacote
    novoPacote(resposta.aluno_id);
  } catch (erro) {
    mostrarMensagem(erro.message, "erro");
  }
});

document.getElementById("form-pacote").addEventListener("submit", async function (evento) {
  evento.preventDefault();
  const dados = {
    aluno_id: Number(campoAluno.value),
    nome: document.getElementById("pacote-nome").value,
    aulas_total: Number(document.getElementById("pacote-aulas").value),
    valor: Number(document.getElementById("pacote-valor").value),
    data_inicio: document.getElementById("pacote-inicio").value,
    data_fim: document.getElementById("pacote-fim").value,
  };
  try {
    const resposta = await chamarApi("POST", "/api/admin/pacotes", dados);
    mostrarMensagem(resposta.mensagem, "sucesso");
    carregarAlunos();
  } catch (erro) {
    mostrarMensagem(erro.message, "erro");
  }
});

// Valores iniciais: pacote de 8 aulas, valendo por 30 dias a partir de hoje
document.getElementById("pacote-inicio").value = hojeTexto();
document.getElementById("pacote-fim").value = somarDias(hojeTexto(), 30);
preencherTipo();
carregarAlunos();
