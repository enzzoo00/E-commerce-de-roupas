import axios from "axios";
import { produtos as mock } from "../mocks/produtos";

const USAR_MOCK = false;

// URL do catálogo do Enzo (Railway), sem barra no final. Em .env.local e na Vercel.
const URL_CATALOGO = import.meta.env.VITE_API_CATALOGO ?? "http://localhost:8082";
const api = axios.create({ baseURL: URL_CATALOGO, timeout: 30000 });

// O catálogo devolve só { id, nome, descricao, categoria, preco }.
// Tamanhos e cores vêm do estoque (GET /produtos/:id/estoque) e a foto fica no front.
const IDS_COM_FOTO = new Set([1, 2, 3, 4, 5, 6, 7, 8]);

const semAcento = (t) => t.normalize("NFD").replace(/[\u0300-\u036f]/g, "");
const maiuscula = (t) => t.charAt(0).toUpperCase() + t.slice(1);

// Ordem natural dos tamanhos de roupa; os numéricos (38, 40...) ordenam por número.
const ORDEM = ["PP", "P", "M", "G", "GG", "XG"];
function porTamanho(a, b) {
  const ia = ORDEM.indexOf(a);
  const ib = ORDEM.indexOf(b);
  if (ia !== -1 && ib !== -1) return ia - ib;
  const na = Number(a);
  const nb = Number(b);
  if (!Number.isNaN(na) && !Number.isNaN(nb)) return na - nb;
  return String(a).localeCompare(String(b));
}

function normalizar(produto, estoque) {
  const disponiveis = estoque.filter((e) => e.quantidade > 0);
  const tamanhos = [...new Set(disponiveis.map((e) => e.tamanho))].sort(porTamanho);
  const cores = [...new Set(disponiveis.map((e) => maiuscula(e.cor)))];

  return {
    id: produto.id,
    nome: produto.nome,
    descricao: produto.descricao,
    categoria: semAcento(produto.categoria ?? "").toLowerCase(),
    preco: Number(produto.preco),
    tamanhos,
    cores,
    selo: null,
    imagem: IDS_COM_FOTO.has(produto.id) ? `/produtos/${produto.id}.jpg` : null,
  };
}

export const catalogoApi = {
  async listar() {
    if (USAR_MOCK) {
      await new Promise((r) => setTimeout(r, 400));
      return mock;
    }
    const { data: produtos } = await api.get("/produtos");
    return Promise.all(
      produtos.map(async (p) => {
        const estoque = await api
          .get(`/produtos/${p.id}/estoque`)
          .then((r) => r.data)
          .catch(() => []); // se o estoque falhar, o produto aparece como esgotado
        return normalizar(p, estoque);
      })
    );
  },
};
