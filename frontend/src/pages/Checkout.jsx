import { useEffect, useState } from "react";
import { Link, Navigate, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useCarrinho } from "../context/CarrinhoContext";
import { clientesApi, mensagemDeErro } from "../api/clientesApi";
import { pedidosApi, PEDIDOS_SIMULADO } from "../api/pedidosApi";
import { formatarPreco } from "../utils/formatar";
import "./Compra.css";

const ENDERECO_VAZIO = { cep: "", rua: "", numero: "", complemento: "", bairro: "", cidade: "", uf: "" };
const CARTAO_VAZIO = { nomeTitular: "", numeroCartao: "", validade: "", cvv: "" };

const CAMPOS_ENDERECO = [
  ["cep", "CEP", { maxLength: 9, autoComplete: "postal-code" }],
  ["rua", "Rua", { maxLength: 150 }],
  ["numero", "Número", { maxLength: 10 }],
  ["complemento", "Complemento (opcional)", { maxLength: 80, required: false }],
  ["bairro", "Bairro", { maxLength: 80 }],
  ["cidade", "Cidade", { maxLength: 80 }],
  ["uf", "UF", { maxLength: 2, minLength: 2 }],
];

const CAMPOS_CARTAO = [
  ["nomeTitular", "Nome no cartão", {}],
  ["numeroCartao", "Número do cartão", { inputMode: "numeric", maxLength: 19 }],
  ["validade", "Validade (MM/AA)", { maxLength: 5, pattern: "(0[1-9]|1[0-2])/[0-9]{2}" }],
  ["cvv", "CVV", { inputMode: "numeric", maxLength: 4, minLength: 3 }],
];

function Campos({ prefixo, campos, valores, aoMudar }) {
  return campos.map(([nome, rotulo, atributos]) => (
    <label key={nome} htmlFor={`${prefixo}-${nome}`} className="compra__campo">
      {rotulo}
      <input id={`${prefixo}-${nome}`} required value={valores[nome]} {...atributos}
        onChange={(e) => aoMudar({ ...valores, [nome]: e.target.value })} />
    </label>
  ));
}

export default function Checkout() {
  const { cliente } = useAuth();
  const { carrinho, erro: erroCarrinho, carregar } = useCarrinho();
  const navigate = useNavigate();

  const [enderecos, setEnderecos] = useState(null);
  const [enderecoId, setEnderecoId] = useState(null);
  const [novo, setNovo] = useState(ENDERECO_VAZIO);
  const [metodo, setMetodo] = useState("PIX");
  const [cartao, setCartao] = useState(CARTAO_VAZIO);
  const [erro, setErro] = useState("");
  const [enviando, setEnviando] = useState(false);

  useEffect(() => {
    carregar();
  }, [carregar]);

  useEffect(() => {
    clientesApi
      .listarEnderecos(cliente.id)
      .then((lista) => {
        setEnderecos(lista);
        setEnderecoId(lista[0]?.id ?? null); // o principal vem primeiro
      })
      .catch((e) => setErro(mensagemDeErro(e)));
  }, [cliente.id]);

  async function salvarEndereco(e) {
    e.preventDefault();
    setErro("");
    try {
      const salvo = await clientesApi.criarEndereco(cliente.id, novo);
      setEnderecos((lista) => [...lista, salvo]);
      setEnderecoId(salvo.id);
      setNovo(ENDERECO_VAZIO);
    } catch (err) {
      setErro(mensagemDeErro(err));
    }
  }

  async function confirmar(e) {
    e.preventDefault();
    setErro("");
    setEnviando(true);
    try {
      await pedidosApi.criar(cliente.id, {
        enderecoId,
        metodoPagamento: metodo,
        ...(metodo === "CARTAO" && { cartao }),
      });
      navigate("/pedidos", { replace: true });
      carregar(); // o carrinho foi esvaziado
    } catch (err) {
      setErro(mensagemDeErro(err, err.message));
      setEnviando(false);
    }
  }

  if (carrinho?.itens.length === 0 && !enviando) return <Navigate to="/carrinho" replace />;

  return (
    <div className="compra">
      <h1>Checkout</h1>
      {PEDIDOS_SIMULADO && (
        <p className="compra__aviso">Pagamento simulado: nada é cobrado. Não use dados de um cartão real.</p>
      )}
      {(erro || erroCarrinho) && <p role="alert" className="compra__erro">{erro || erroCarrinho}</p>}

      <section className="compra__caixa">
        <h2>Endereço de entrega</h2>
        {enderecos?.map((end) => (
          <label key={end.id} className="compra__opcao">
            <input type="radio" name="endereco" checked={enderecoId === end.id}
              onChange={() => setEnderecoId(end.id)} />
            {end.rua}, {end.numero} · {end.bairro} · {end.cidade}/{end.uf} · {end.cep}
          </label>
        ))}

        {enderecos && (
          <details open={enderecos.length === 0}>
            <summary>Novo endereço</summary>
            <form className="compra__form" onSubmit={salvarEndereco}>
              <Campos prefixo="end" campos={CAMPOS_ENDERECO} valores={novo} aoMudar={setNovo} />
              <button className="btn btn--contorno">Salvar endereço</button>
            </form>
          </details>
        )}
      </section>

      <form className="compra" onSubmit={confirmar}>
        <section className="compra__caixa">
          <h2>Pagamento</h2>
          {[["PIX", "Pix"], ["CARTAO", "Cartão de crédito"]].map(([valor, rotulo]) => (
            <label key={valor} className="compra__opcao">
              <input type="radio" name="metodo" checked={metodo === valor} onChange={() => setMetodo(valor)} />
              {rotulo}
            </label>
          ))}
          {metodo === "CARTAO" && (
            <div className="compra__form">
              <Campos prefixo="cartao" campos={CAMPOS_CARTAO} valores={cartao} aoMudar={setCartao} />
            </div>
          )}
        </section>

        <div className="compra__caixa compra__linha">
          <Link to="/carrinho" className="compra__link">Voltar ao carrinho</Link>
          <strong>Total: {carrinho ? formatarPreco(carrinho.total) : "..."}</strong>
        </div>
        <button className="btn" disabled={!enderecoId || !carrinho || enviando}>
          {enviando ? "Processando..." : "Confirmar pedido"}
        </button>
      </form>
    </div>
  );
}
