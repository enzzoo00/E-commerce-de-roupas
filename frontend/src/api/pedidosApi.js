import axios from "axios";
import { comToken } from "./autorizacao";
import { carrinhoApi } from "./carrinhoApi";

// Enquanto VITE_API_PEDIDOS não estiver definida, os pedidos são simulados no navegador.
// O formato abaixo é uma PROPOSTA: combinar com quem faz o serviço de Pedidos.
//   POST /pedidos                     { enderecoId, metodoPagamento: "PIX" | "CARTAO", cartao? }
//   GET  /pedidos/cliente/:clienteId  -> lista de pedidos (mais recente primeiro)
//   Pedido: { id, criadoEm, status, metodoPagamento, total, itens: [item do carrinho] }
const URL_PEDIDOS = import.meta.env.VITE_API_PEDIDOS;
export const PEDIDOS_SIMULADO = !URL_PEDIDOS;

const api = axios.create({ baseURL: URL_PEDIDOS, timeout: 30000 });

const chave = (clienteId) => `pedidos-simulados-${clienteId}`;

function lerSimulados(clienteId) {
  try {
    return JSON.parse(localStorage.getItem(chave(clienteId))) ?? [];
  } catch {
    return [];
  }
}

async function criarSimulado(clienteId, { metodoPagamento }) {
  const carrinho = await carrinhoApi.ver(clienteId);
  if (carrinho.itens.length === 0) throw new Error("O carrinho está vazio.");

  const pedido = {
    id: Date.now(),
    criadoEm: new Date().toISOString(),
    status: "SIMULADO",
    metodoPagamento,
    total: carrinho.total,
    itens: carrinho.itens,
  };
  // Os dados do cartão não são guardados
  localStorage.setItem(chave(clienteId), JSON.stringify([pedido, ...lerSimulados(clienteId)]));
  await carrinhoApi.esvaziar(clienteId); // no serviço real, quem faz isso é o Pedidos
  return pedido;
}

export const pedidosApi = {
  criar: (clienteId, dados) =>
    PEDIDOS_SIMULADO ? criarSimulado(clienteId, dados) : api.post("/pedidos", dados, comToken()).then((r) => r.data),
  listar: async (clienteId) =>
    PEDIDOS_SIMULADO
      ? lerSimulados(clienteId)
      : api.get(`/pedidos/cliente/${clienteId}`, comToken()).then((r) => r.data),
};
