import { useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useCarrinho } from "../context/CarrinhoContext";
import { mensagemDeErro } from "../api/clientesApi";
import { formatarPreco, precoPix, parcela } from "../utils/formatar";
import "./ProdutoCard.css";

export default function ProdutoCard({ produto }) {
  const { id, nome, preco, precoOriginal, cores, tamanhos, selo, imagem } = produto;
  const { cliente } = useAuth();
  const { adicionar } = useCarrinho();
  const navigate = useNavigate();
  const { pathname } = useLocation();
  const [tamanho, setTamanho] = useState(tamanhos.length === 1 ? tamanhos[0] : "");
  const [cor, setCor] = useState(cores[0]);
  const [enviando, setEnviando] = useState(false);
  const [aviso, setAviso] = useState("");
  const esgotado = tamanhos.length === 0;

  async function comprar(e) {
    e.preventDefault();
    if (esgotado) return;
    if (!cliente) return navigate("/login", { state: { de: pathname } });

    setEnviando(true);
    setAviso("");
    try {
      await adicionar({ produtoId: id, nome, preco, tamanho, cor, quantidade: 1, imagemUrl: imagem });
      setAviso("Adicionado ao carrinho.");
    } catch (erro) {
      setAviso(mensagemDeErro(erro));
    } finally {
      setEnviando(false);
    }
  }

  return (
    <article className="produto-card">
      <div className="produto-card__midia">
        {selo && <span className="produto-card__selo">{selo}</span>}
        {imagem ? (
          <img src={imagem} alt={nome} loading="lazy" />
        ) : (
          <div className="produto-card__placeholder" aria-hidden="true">
            {nome.charAt(0)}
          </div>
        )}
      </div>

      <div className="produto-card__info">
        <h3 className="produto-card__nome">{nome}</h3>
        <p className="produto-card__cor">{cores.join(" / ")}</p>

        <div className="produto-card__precos">
          {precoOriginal && (
            <span className="produto-card__de">{formatarPreco(precoOriginal)}</span>
          )}
          <span className="produto-card__preco">{formatarPreco(preco)}</span>
        </div>
        <p className="produto-card__pix">{formatarPreco(precoPix(preco))} no Pix</p>
        <p className="produto-card__parcela">ou 5x de {formatarPreco(parcela(preco))}</p>

        <form className="produto-card__compra" onSubmit={comprar}>
          <select value={tamanho} onChange={(e) => setTamanho(e.target.value)} aria-label={`Tamanho de ${nome}`} required={!esgotado} disabled={esgotado}>
            <option value="" disabled>Tamanho</option>
            {tamanhos.map((t) => <option key={t}>{t}</option>)}
          </select>
          <select value={cor} onChange={(e) => setCor(e.target.value)} aria-label={`Cor de ${nome}`}>
            {cores.map((c) => <option key={c}>{c}</option>)}
          </select>
          <button className="btn" disabled={enviando || esgotado}>
            {esgotado ? "Esgotado" : enviando ? "Adicionando..." : "Adicionar"}
          </button>
        </form>
        <p className="produto-card__aviso" role="status">{aviso}</p>
      </div>
    </article>
  );
}