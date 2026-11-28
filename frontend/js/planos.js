// Pagina do admin: catalogo de planos
exigirLogin("admin");
montarMenu();

async function carregarPlanos() {
  const corpo = document.getElementById("lista-planos");
  try {
    const planos = await chamarApi("GET", "/api/admin/planos");
    let html = "";
    for (const plano of planos) {
      let situacao = '<span class="etiqueta verde">Ativo</span>';
      let botao = '<button class="secundario" onclick="mudarSituacao(' + plano.id + ', false)">Desativar</button>';
      if (!plano.ativo) {
        situacao = '<span class="etiqueta cinza">Desativado</span>';
        botao = '<button class="secundario" onclick="mudarSituacao(' + plano.id + ', true)">Ativar</button>';
      }
      html +=
        "<tr>" +
        "<td>" + escaparHtml(plano.nome) + "</td>" +
        "<td>" + plano.aulas_total + "</td>" +
        "<td>" + formatarDinheiro(plano.valor) + "</td>" +
        "<td>" + plano.validade_dias + " dias</td>" +
        "<td>" + plano.alunos + "</td>" +
        "<td>" + situacao + "</td>" +
        "<td>" + botao + "</td>" +
        "</tr>";
    }
    corpo.innerHTML = html || '<tr><td colspan="7" class="vazio">Nenhum plano cadastrado.</td></tr>';
  } catch (erro) {
    corpo.innerHTML = '<tr><td colspan="7">' + escaparHtml(erro.message) + "</td></tr>";
  }
}

async function mudarSituacao(planoId, ativo) {
  try {
    const resposta = await chamarApi("PATCH", "/api/admin/planos/" + planoId, { ativo: ativo });
    mostrarMensagem(resposta.mensagem, "sucesso");
    carregarPlanos();
  } catch (erro) {
    mostrarMensagem(erro.message, "erro");
  }
}

document.getElementById("form-plano").addEventListener("submit", async function (evento) {
  evento.preventDefault();
  const dados = {
    nome: document.getElementById("plano-nome").value,
    aulas_total: Number(document.getElementById("plano-aulas").value),
    valor: Number(document.getElementById("plano-valor").value),
    validade_dias: Number(document.getElementById("plano-validade").value),
  };
  try {
    const resposta = await chamarApi("POST", "/api/admin/planos", dados);
    mostrarMensagem(resposta.mensagem, "sucesso");
    this.reset();
    document.getElementById("plano-validade").value = 30;
    carregarPlanos();
  } catch (erro) {
    mostrarMensagem(erro.message, "erro");
  }
});

carregarPlanos();
