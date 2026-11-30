const express = require('express');

const app = express();
const PORT = 3000;

app.use(express.json());

// Dados em memória (reiniciam quando o servidor é reiniciado)
let produtos = [
  { id: 1, nome: 'Caderno universitário', categoria: 'Papelaria', preco: 24.9, estoque: 40 },
  { id: 2, nome: 'Mouse sem fio', categoria: 'Informática', preco: 59.9, estoque: 15 },
  { id: 3, nome: 'Garrafa térmica', categoria: 'Utilidades', preco: 79.0, estoque: 22 }
];
let proximoId = 4;

function buscarPorId(req) {
  const id = Number(req.params.id);
  return produtos.find((p) => p.id === id);
}

// GET /produtos - lista todos
app.get('/produtos', (req, res) => {
  res.status(200).json(produtos);
});

// GET /produtos/:id - retorna um
app.get('/produtos/:id', (req, res) => {
  const produto = buscarPorId(req);
  if (!produto) {
    return res.status(404).json({ erro: 'Produto não encontrado' });
  }
  res.status(200).json(produto);
});

app.listen(PORT, () => {
  console.log(`Servidor rodando em http://localhost:${PORT}`);
});