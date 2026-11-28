// Funcoes usadas por todas as paginas para falar com a API

// Guarda os dados do login no navegador
function salvarSessao(dados) {
  localStorage.setItem("token", dados.token);
  localStorage.setItem("nome", dados.nome);
  localStorage.setItem("perfil", dados.perfil);
}

function sair() {
  localStorage.clear();
  window.location.href = "login.html";
}

// Para onde cada perfil vai depois do login
function paginaInicial(perfil) {
  if (perfil === "aluno") return "turmas.html";
  return "index.html";
}

// Manda para o login se a pessoa nao estiver logada (ou tiver outro perfil)
function exigirLogin(perfil) {
  const token = localStorage.getItem("token");
  const meuPerfil = localStorage.getItem("perfil");
  if (!token) {
    window.location.href = "login.html";
    return;
  }
  if (perfil && meuPerfil !== perfil) {
    window.location.href = paginaInicial(meuPerfil);
  }
}

// Faz uma chamada para a API e devolve a resposta em JSON
async function chamarApi(metodo, url, corpo) {
  const opcoes = { method: metodo, headers: {} };

  const token = localStorage.getItem("token");
  if (token) {
    opcoes.headers["Authorization"] = "Bearer " + token;
  }
  if (corpo) {
    opcoes.headers["Content-Type"] = "application/json";
    opcoes.body = JSON.stringify(corpo);
  }

  const resposta = await fetch(url, opcoes);
  const dados = await resposta.json().catch(() => null);

  // Login vencido: volta para a tela de login
  if (resposta.status === 401 && url !== "/api/login") {
    sair();
  }
  if (!resposta.ok) {
    let mensagem = "Erro ao falar com o servidor";
    if (dados && typeof dados.detail === "string") {
      mensagem = dados.detail;
    }
    throw new Error(mensagem);
  }
  return dados;
}

// Cancela um agendamento (usado em turmas.html e minhas-aulas.html)
async function cancelarAgendamento(agendamentoId, depois) {
  if (!confirm("Deseja mesmo cancelar esta aula?")) return;
  try {
    const resposta = await chamarApi("DELETE", "/api/agendamentos/" + agendamentoId);
    mostrarMensagem(resposta.mensagem, "sucesso");
    depois();
  } catch (erro) {
    mostrarMensagem(erro.message, "erro");
  }
}

// "2026-12-03" -> "qui., 03/12"
function formatarData(texto) {
  const [ano, mes, dia] = texto.split("-");
  const data = new Date(ano, mes - 1, dia);
  return data.toLocaleDateString("pt-BR", { weekday: "short", day: "2-digit", month: "2-digit" });
}

// "19:00:00" -> "19:00"
function formatarHora(texto) {
  return texto.substring(0, 5);
}

// Evita que um texto vindo do banco vire codigo HTML
function escaparHtml(texto) {
  const div = document.createElement("div");
  div.textContent = texto;
  return div.innerHTML;
}

// Mostra um aviso no topo da pagina (tipo: "sucesso" ou "erro")
function mostrarMensagem(texto, tipo) {
  const caixa = document.getElementById("mensagem");
  caixa.textContent = texto;
  caixa.className = "mensagem " + tipo;
  caixa.hidden = false;
  window.scrollTo(0, 0);
}

// Monta o menu do topo de acordo com o perfil
function montarMenu() {
  const menu = document.getElementById("menu");
  const perfil = localStorage.getItem("perfil");
  let links = "";
  if (perfil === "aluno") {
    links = '<a href="turmas.html">Turmas</a> <a href="minhas-aulas.html">Minhas aulas</a>';
  }
  menu.innerHTML =
    links +
    ' <span class="usuario">Olá, ' + escaparHtml(localStorage.getItem("nome")) + "</span>" +
    ' <button class="botao-sair" onclick="sair()">Sair</button>';
}
