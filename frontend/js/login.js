// Se ja estiver logado, vai direto para a pagina do perfil
if (localStorage.getItem("token")) {
  window.location.href = paginaInicial(localStorage.getItem("perfil"));
}

document.getElementById("form-login").addEventListener("submit", async function (evento) {
  evento.preventDefault(); // nao recarrega a pagina

  const email = document.getElementById("email").value;
  const senha = document.getElementById("senha").value;

  try {
    const dados = await chamarApi("POST", "/api/login", { email: email, senha: senha });
    salvarSessao(dados);
    window.location.href = paginaInicial(dados.perfil);
  } catch (erro) {
    mostrarMensagem(erro.message, "erro");
  }
});
