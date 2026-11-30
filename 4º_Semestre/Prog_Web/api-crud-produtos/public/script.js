const API_URL = '/produtos';

const lista = document.getElementById('lista-produtos');
const form = document.getElementById('form-produto');
const campoId = document.getElementById('produto-id');
const campoNome = document.getElementById('nome');
const campoCategoria = document.getElementById('categoria');
const campoPreco = document.getElementById('preco');
const campoEstoque = document.getElementById('estoque');
const btnSalvar = document.getElementById('btn-salvar');
const btnCancelar = document.getElementById('btn-cancelar');
const tituloForm = document.getElementById('titulo-form');
const caixaMensagem = document.getElementById('mensagem');

let temporizadorMensagem;

function mostrarMensagem(texto, tipo) {
  caixaMensagem.textContent = texto;
  caixaMensagem.className = tipo;
  caixaMensagem.hidden = false;
  clearTimeout(temporizadorMensagem);
  temporizadorMensagem = setTimeout(() => {
    caixaMensagem.hidden = true;
  }, 5000);
}

function formatarPreco(valor) {
  return valor.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
}

// Lê a mensagem de erro enviada pela API (400 ou 404)
async function lerErro(resposta) {
  try {
    const dados = await resposta.json();
    return dados.erro || 'Erro inesperado na requisição';
  } catch {
    return 'Erro inesperado na requisição';
  }
}

async function carregarProdutos() {
  try {
    const resposta = await fetch(API_URL);
    if (!resposta.ok) {
      mostrarMensagem(await lerErro(resposta), 'erro');
      return;
    }
    const produtos = await resposta.json();
    renderizarLista(produtos);
  } catch (erro) {
    mostrarMensagem('Não foi possível conectar ao servidor. Verifique se ele está rodando.', 'erro');
  }
}

function renderizarLista(produtos) {
  lista.replaceChildren();

  if (produtos.length === 0) {
    const vazio = document.createElement('li');
    vazio.className = 'vazio';
    vazio.textContent = 'Nenhum produto cadastrado. Use o formulário para adicionar o primeiro.';
    lista.appendChild(vazio);
    return;
  }

  produtos.forEach((produto) => {
    const item = document.createElement('li');

    const nome = document.createElement('span');
    nome.className = 'produto-nome';
    nome.textContent = produto.nome;

    const categoria = document.createElement('p');
    categoria.className = 'produto-info';
    categoria.textContent = `Categoria: ${produto.categoria}`;

    const estoque = document.createElement('p');
    estoque.className = 'produto-info';
    estoque.textContent = `Estoque: ${produto.estoque} un.`;

    const preco = document.createElement('p');
    preco.className = 'produto-preco';
    preco.textContent = formatarPreco(produto.preco);

    item.append(nome, categoria, estoque, preco);
    lista.appendChild(item);
  });
}

function limparFormulario() {
  form.reset();
  campoId.value = '';
  tituloForm.textContent = 'Novo produto';
  btnSalvar.textContent = 'Cadastrar produto';
  btnCancelar.hidden = true;
}

async function salvarProduto(evento) {
  evento.preventDefault();

  const dados = {
    nome: campoNome.value,
    categoria: campoCategoria.value,
    preco: campoPreco.value === '' ? undefined : Number(campoPreco.value),
    estoque: campoEstoque.value === '' ? undefined : Number(campoEstoque.value)
  };

  try {
    const resposta = await fetch(API_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(dados)
    });

    if (!resposta.ok) {
      mostrarMensagem(await lerErro(resposta), 'erro');
      return;
    }

    mostrarMensagem('Produto cadastrado com sucesso.', 'sucesso');
    limparFormulario();
    await carregarProdutos();
  } catch (erro) {
    mostrarMensagem('Não foi possível conectar ao servidor. Verifique se ele está rodando.', 'erro');
  }
}

form.addEventListener('submit', salvarProduto);

carregarProdutos();