// Pagina do admin: cadastro de alunos e professores
exigirLogin("admin");
montarMenu();

const nomesPeriodo = { manha: "Manhã", tarde: "Tarde" };

async function carregarAlunos() {
  const corpo = document.getElementById("lista-alunos");
  try {
    const alunos = await chamarApi("GET", "/api/admin/alunos");
    let html = "";
    for (const aluno of alunos) {
      let pacote = '<span class="etiqueta vermelha">Sem plano</span>';
      let aulas = "-";
      if (aluno.pacote) {
        const situacao = aluno.pacote_ativo ? "" : ' <span class="etiqueta vermelha">Vencido</span>';
        pacote = escaparHtml(aluno.pacote) + " (até " + formatarData(aluno.data_fim) + ")" + situacao;
        aulas = (aluno.aulas_total - aluno.aulas_usadas) + " de " + aluno.aulas_total + " disponíveis";
      }
      html +=
        "<tr>" +
        "<td>" + escaparHtml(aluno.nome) + "</td>" +
        "<td>" + escaparHtml(aluno.email) + "</td>" +
        "<td>" + pacote + "</td>" +
        "<td>" + aulas + "</td>" +
        "</tr>";
    }
    corpo.innerHTML = html || '<tr><td colspan="4" class="vazio">Nenhum aluno cadastrado.</td></tr>';
  } catch (erro) {
    corpo.innerHTML = '<tr><td colspan="4">' + escaparHtml(erro.message) + "</td></tr>";
  }
}

async function carregarProfessores() {
  const corpo = document.getElementById("lista-professores");
  try {
    const professores = await chamarApi("GET", "/api/admin/instrutores");
    let html = "";
    for (const professor of professores) {
      html +=
        "<tr>" +
        "<td>" + escaparHtml(professor.nome) + "</td>" +
        "<td>" + escaparHtml(professor.email) + "</td>" +
        "<td>" + nomesPeriodo[professor.periodo] + "</td>" +
        "</tr>";
    }
    corpo.innerHTML = html || '<tr><td colspan="3" class="vazio">Nenhum professor cadastrado.</td></tr>';
  } catch (erro) {
    corpo.innerHTML = '<tr><td colspan="3">' + escaparHtml(erro.message) + "</td></tr>";
  }
}

// Preenche a lista de planos do formulario de aluno
async function carregarPlanos() {
  try {
    const planos = await chamarApi("GET", "/api/planos");
    let html = '<option value="">Sem plano (o aluno escolhe depois)</option>';
    for (const plano of planos) {
      html += '<option value="' + plano.id + '">' + escaparHtml(plano.nome) +
        " — " + formatarDinheiro(plano.valor) + "</option>";
    }
    document.getElementById("aluno-plano").innerHTML = html;
  } catch (erro) {
    mostrarMensagem(erro.message, "erro");
  }
}

document.getElementById("form-aluno").addEventListener("submit", async function (evento) {
  evento.preventDefault();
  const plano = document.getElementById("aluno-plano").value;
  const dados = {
    nome: document.getElementById("aluno-nome").value,
    email: document.getElementById("aluno-email").value,
    senha: document.getElementById("aluno-senha").value,
    plano_id: plano ? Number(plano) : null,
  };
  try {
    const resposta = await chamarApi("POST", "/api/admin/alunos", dados);
    mostrarMensagem(resposta.mensagem, "sucesso");
    this.reset();
    carregarAlunos();
  } catch (erro) {
    mostrarMensagem(erro.message, "erro");
  }
});

document.getElementById("form-professor").addEventListener("submit", async function (evento) {
  evento.preventDefault();
  const dados = {
    nome: document.getElementById("professor-nome").value,
    email: document.getElementById("professor-email").value,
    senha: document.getElementById("professor-senha").value,
    periodo: document.getElementById("professor-periodo").value,
  };
  try {
    const resposta = await chamarApi("POST", "/api/admin/instrutores", dados);
    mostrarMensagem(resposta.mensagem + " Já dá para escalar em uma turma.", "sucesso");
    this.reset();
    carregarProfessores();
  } catch (erro) {
    mostrarMensagem(erro.message, "erro");
  }
});

carregarAlunos();
carregarProfessores();
carregarPlanos();
