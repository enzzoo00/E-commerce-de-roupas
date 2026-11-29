import { createContext, useContext, useState } from "react";
import { clientesApi } from "../api/clientesApi";

const AuthContext = createContext(null);

// O token JWT carrega a data de expiração (campo "exp", em segundos)
function tokenExpirado(token) {
  try {
    const { exp } = JSON.parse(atob(token.split(".")[1].replace(/-/g, "+").replace(/_/g, "/")));
    return exp * 1000 < Date.now();
  } catch {
    return true;
  }
}

function limparSessao() {
  localStorage.removeItem("token");
  localStorage.removeItem("cliente");
}

// Ao abrir o site, recupera a sessão salva (se o token ainda não expirou)
function lerSessao() {
  try {
    const token = localStorage.getItem("token");
    const cliente = JSON.parse(localStorage.getItem("cliente"));
    if (!token || !cliente || tokenExpirado(token)) {
      limparSessao();
      return null;
    }
    return cliente;
  } catch {
    return null;
  }
}

export function AuthProvider({ children }) {
  const [cliente, setCliente] = useState(lerSessao);

  async function entrar(email, senha) {
    const { token, cliente: dados } = await clientesApi.login(email, senha);
    localStorage.setItem("token", token);
    localStorage.setItem("cliente", JSON.stringify(dados));
    setCliente(dados);
  }

  function sair() {
    limparSessao();
    setCliente(null);
  }

  return <AuthContext.Provider value={{ cliente, entrar, sair }}>{children}</AuthContext.Provider>;
}

export const useAuth = () => useContext(AuthContext);
