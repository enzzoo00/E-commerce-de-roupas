import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useCarrinho } from "../context/CarrinhoContext";
import { mensagemDeErro } from "../api/clientesApi";
import { formatarPreco } from "../utils/formatar";
import "./Compra.css";

export default function Carrinho() {
  const { carrinho, erro, carregar, alterar, remover } = useCarrinho();
  const [ocupado, setOcupado] = useState(false);
  const [falha, setFalha] = useState("");

  useEffect(() => {
    carregar();
  }, [carregar]);

  async function executar(acao) {
    setOcupado(true);
    setFalha("");
    try {
      await acao();
    } catch (e) {
      setFalha(mensagemDeErro(e));
    } finally {
      setOcupado(false);
    }
  }

  return (
    <div className="compra">
      <h1>Carrinho</h1>
      {(erro || falha) && <p role="alert" className="compra__erro">{erro || falha}</p>}

      {!carrinho ? (
        erro ? <button className="btn" onClick={carregar}>Tentar novamente</button> : <p>Carregando...</p>
      ) : carrinho.itens.length === 0 ? (
        <p>Seu carrinho está vazio. <Link to="/" className="compra__link">Ver o catálogo</Link></p>
      ) : (
        <>
          <ul className="compra__lista">
            {carrinho.itens.map((item) => (
              <li key={item.id} className="compra__caixa compra__linha">
                <div>
                  <strong>{item.nome}</strong>
                  <p className="compra__detalhe">
                    {item.cor} · {item.tamanho} · {formatarPreco(item.preco)}
                  </p>
                </div>

                <div className="compra__quantidade">
                  <button aria-label={`Diminuir ${item.nome}`} disabled={ocupado || item.quantidade <= 1}
                    onClick={() => executar(() => alterar(item.id, item.quantidade - 1))}>−</button>
                  <span>{item.quantidade}</span>
                  <button aria-label={`Aumentar ${item.nome}`} disabled={ocupado || item.quantidade >= 99}
                    onClick={() => executar(() => alterar(item.id, item.quantidade + 1))}>+</button>
                </div>

                <strong>{formatarPreco(item.subtotal)}</strong>
                <button className="compra__link" disabled={ocupado}
                  onClick={() => executar(() => remover(item.id))}>Remover</button>
              </li>
            ))}
          </ul>

          <div className="compra__caixa compra__linha">
            <span>Total ({carrinho.quantidadeItens} itens)</span>
            <strong>{formatarPreco(carrinho.total)}</strong>
          </div>
          <Link to="/checkout" className="btn">Finalizar compra</Link>
        </>
      )}
    </div>
  );
}
