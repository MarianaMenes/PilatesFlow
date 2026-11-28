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
  if (perfil === "instrutor") return "presenca.html";
  if (perfil === "admin") return "admin.html";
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

// Abre uma janelinha (pop-up) com aviso e botoes "Voltar" e "Confirmar"
// tipo: "aviso" (amarelo) ou "perigo" (vermelho)
function abrirPopup(titulo, texto, tipo, textoConfirmar, aoConfirmar) {
  const fundo = document.createElement("div");
  fundo.className = "popup-fundo";
  fundo.innerHTML =
    '<div class="popup ' + tipo + '" role="dialog" aria-modal="true">' +
    "<h3>" + escaparHtml(titulo) + "</h3>" +
    "<p>" + escaparHtml(texto) + "</p>" +
    '<div class="popup-botoes">' +
    '<button class="secundario" id="popup-voltar">Voltar</button>' +
    '<button class="' + (tipo === "perigo" ? "cancelar" : "") + '" id="popup-confirmar">' +
    escaparHtml(textoConfirmar) + "</button>" +
    "</div></div>";
  document.body.appendChild(fundo);

  document.getElementById("popup-voltar").onclick = function () {
    fundo.remove();
  };
  document.getElementById("popup-confirmar").onclick = function () {
    fundo.remove();
    aoConfirmar();
  };
}

// Cancela um agendamento (usado em turmas.html e minhas-aulas.html)
// Antes pergunta para a API o que vai acontecer e mostra no pop-up
async function cancelarAgendamento(agendamentoId, depois) {
  try {
    const previa = await chamarApi("GET", "/api/agendamentos/" + agendamentoId + "/cancelamento");

    let titulo = "Cancelar aula?";
    let tipo = "aviso";
    if (!previa.devolve_aula) {
      titulo = "Atenção: você vai perder esta aula";
      tipo = "perigo";
    }

    abrirPopup(titulo, previa.mensagem, tipo, "Confirmar cancelamento", async function () {
      try {
        const resposta = await chamarApi("DELETE", "/api/agendamentos/" + agendamentoId);
        mostrarMensagem(resposta.mensagem, resposta.devolveu_aula ? "sucesso" : "aviso");
      } catch (erro) {
        mostrarMensagem(erro.message, "erro");
      }
      depois();
    });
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

// Data de hoje no formato "2026-12-03"
function hojeTexto() {
  const hoje = new Date();
  const mes = String(hoje.getMonth() + 1).padStart(2, "0");
  const dia = String(hoje.getDate()).padStart(2, "0");
  return hoje.getFullYear() + "-" + mes + "-" + dia;
}

// Soma dias a uma data: ("2026-12-03", 30) -> "2027-01-02"
function somarDias(texto, dias) {
  const [ano, mes, dia] = texto.split("-").map(Number);
  const data = new Date(ano, mes - 1, dia + dias);
  return data.getFullYear() + "-" +
    String(data.getMonth() + 1).padStart(2, "0") + "-" +
    String(data.getDate()).padStart(2, "0");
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

// 320 -> "R$ 320,00"
function formatarDinheiro(valor) {
  return "R$ " + Number(valor).toFixed(2).replace(".", ",");
}

// Monta o menu do topo de acordo com o perfil
function montarMenu() {
  const menu = document.getElementById("menu");
  const perfil = localStorage.getItem("perfil");
  let links = "";
  if (perfil === "aluno") {
    links = '<a href="turmas.html">Turmas</a> <a href="minhas-aulas.html">Minhas aulas</a>';
  }
  if (perfil === "instrutor") {
    links = '<a href="presenca.html">Turmas do dia</a>';
  }
  if (perfil === "admin") {
    links = '<a href="admin.html">Turmas</a> <a href="alunos.html">Alunos e professores</a> <a href="planos.html">Planos</a>';
  }
  menu.innerHTML =
    links +
    ' <span class="usuario">Olá, ' + escaparHtml(localStorage.getItem("nome")) + "</span>" +
    ' <button class="botao-sair" onclick="sair()">Sair</button>';
}
