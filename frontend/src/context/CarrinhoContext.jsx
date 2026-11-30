import { createContext, useCallback, useContext, useEffect, useState } from "react";
import { carrinhoApi } from "../api/carrinhoApi";
import { mensagemDeErro } from "../api/clientesApi";
import { useAuth } from "./AuthContext";

const CarrinhoContext = createContext(null);

// Guarda o carrinho do cliente logado, para a NavBar e as páginas mostrarem o mesmo valor
export function CarrinhoProvider({ children }) {
  const { cliente } = useAuth();
  const clienteId = cliente?.id;
  const [estado, setEstado] = useState({ clienteId: null, carrinho: null, erro: "" });

  const carregar = useCallback(async () => {
    if (!clienteId) return;
    try {
      const carrinho = await carrinhoApi.ver(clienteId);
      setEstado({ clienteId, carrinho, erro: "" });
    } catch (e) {
      setEstado({ clienteId, carrinho: null, erro: mensagemDeErro(e) });
    }
  }, [clienteId]);

  useEffect(() => {
    carregar();
  }, [carregar]);

  // As rotas devolvem o carrinho inteiro, então não precisa de outro GET
  async function atualizar(requisicao) {
    const carrinho = await requisicao;
    setEstado({ clienteId, carrinho, erro: "" });
  }

  // Ignora o carrinho de outra conta (logout ou troca de cliente)
  const atual = clienteId && estado.clienteId === clienteId;

  const valor = {
    carrinho: atual ? estado.carrinho : null,
    erro: atual ? estado.erro : "",
    carregar,
    adicionar: (item) => atualizar(carrinhoApi.adicionar(clienteId, item)),
    alterar: (itemId, quantidade) => atualizar(carrinhoApi.alterar(clienteId, itemId, quantidade)),
    remover: (itemId) => atualizar(carrinhoApi.remover(clienteId, itemId)),
  };

  return <CarrinhoContext.Provider value={valor}>{children}</CarrinhoContext.Provider>;
}

export const useCarrinho = () => useContext(CarrinhoContext);
