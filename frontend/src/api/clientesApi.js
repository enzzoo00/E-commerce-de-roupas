import axios from "axios";
import { comToken } from "./autorizacao";

// Em produção (Vercel), defina VITE_API_CLIENTES com a URL do serviço no Railway
const api = axios.create({
  baseURL: import.meta.env.VITE_API_CLIENTES ?? "http://localhost:3001",
  timeout: 30000,
});

// Transforma o erro do axios em uma mensagem para mostrar na tela
export function mensagemDeErro(erro, padrao = "Algo deu errado. Tente novamente.") {
  if (erro.response?.data?.mensagem) return erro.response.data.mensagem;
  if (erro.code === "ECONNABORTED") return "O servidor demorou para responder. Tente novamente.";
  if (!erro.response) return "Não foi possível conectar ao servidor.";
  return padrao;
}

export const clientesApi = {
  login: (email, senha) => api.post("/clientes/login", { email, senha }).then((r) => r.data),
  cadastrar: (dados) => api.post("/clientes/cadastro", dados).then((r) => r.data),
  listarEnderecos: (id) => api.get(`/clientes/${id}/enderecos`, comToken()).then((r) => r.data),
  criarEndereco: (id, endereco) =>
    api.post(`/clientes/${id}/enderecos`, endereco, comToken()).then((r) => r.data),
};
