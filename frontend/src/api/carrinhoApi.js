import axios from "axios";
import { comToken } from "./autorizacao";

// Na Vercel, defina VITE_API_CARRINHO com a URL do serviço no Railway
const api = axios.create({
  baseURL: import.meta.env.VITE_API_CARRINHO ?? "http://localhost:8001",
  timeout: 30000,
});

const dados = (r) => r.data;

// Contrato em carrinho/API.md
export const carrinhoApi = {
  ver: (clienteId) => api.get(`/carrinho/${clienteId}`, comToken()).then(dados),
  adicionar: (clienteId, item) => api.post(`/carrinho/${clienteId}/itens`, item, comToken()).then(dados),
  alterar: (clienteId, itemId, quantidade) =>
    api.put(`/carrinho/${clienteId}/itens/${itemId}`, { quantidade }, comToken()).then(dados),
  remover: (clienteId, itemId) => api.delete(`/carrinho/${clienteId}/itens/${itemId}`, comToken()).then(dados),
  esvaziar: (clienteId) => api.delete(`/carrinho/${clienteId}`, comToken()),
};
