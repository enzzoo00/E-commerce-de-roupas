import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { mensagemDeErro } from "../api/clientesApi";
import { pedidosApi, PEDIDOS_SIMULADO } from "../api/pedidosApi";
import { formatarPreco } from "../utils/formatar";
import "./Compra.css";

export default function Pedidos() {
  const { cliente } = useAuth();
  const [pedidos, setPedidos] = useState(null);
  const [erro, setErro] = useState("");

  useEffect(() => {
    pedidosApi
      .listar(cliente.id)
      .then(setPedidos)
      .catch((e) => setErro(mensagemDeErro(e)));
  }, [cliente.id]);

  return (
    <div className="compra">
      <h1>Meus pedidos</h1>
      {PEDIDOS_SIMULADO && (
        <p className="compra__aviso">Pedidos simulados, salvos apenas neste navegador.</p>
      )}
      {erro && <p role="alert" className="compra__erro">{erro}</p>}

      {!pedidos ? (
        !erro && <p>Carregando...</p>
      ) : pedidos.length === 0 ? (
        <p>Você ainda não fez pedidos. <Link to="/" className="compra__link">Ver o catálogo</Link></p>
      ) : (
        <ul className="compra__lista">
          {pedidos.map((p) => (
            <li key={p.id} className="compra__caixa">
              <div className="compra__linha">
                <strong>Pedido #{p.id}</strong>
                <span className="compra__status">{p.status}</span>
              </div>
              <p className="compra__detalhe">
                {new Date(p.criadoEm).toLocaleString("pt-BR")} ·{" "}
                {p.metodoPagamento === "PIX" ? "Pix" : "Cartão"}
              </p>
              {p.itens.map((item) => (
                <p key={item.id}>
                  {item.quantidade}× {item.nome} ({item.cor}, {item.tamanho})
                </p>
              ))}
              <strong>Total: {formatarPreco(p.total)}</strong>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
