import { useState } from "react";
import { Navigate, useLocation } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { clientesApi, mensagemDeErro } from "../api/clientesApi";
import "./Login.css";

export default function Login() {
  const { cliente, entrar } = useAuth();
  const destino = useLocation().state?.de ?? "/";
  const [criando, setCriando] = useState(false); // false = entrar, true = criar conta
  const [form, setForm] = useState({ nome: "", email: "", senha: "" });
  const [erro, setErro] = useState("");
  const [carregando, setCarregando] = useState(false);

  // Já logado (ou acabou de logar): volta para a página de onde veio
  if (cliente) return <Navigate to={destino} replace />;

  const mudar = (campo) => (e) => setForm((f) => ({ ...f, [campo]: e.target.value }));

  function alternar() {
    setCriando((c) => !c);
    setErro("");
  }

  async function enviar(e) {
    e.preventDefault();
    setErro("");
    setCarregando(true);

    let contaCriada = false;
    try {
      if (criando) {
        await clientesApi.cadastrar(form);
        contaCriada = true;
      }
      await entrar(form.email, form.senha); // depois de criar a conta, já entra nela
    } catch (err) {
      if (contaCriada) {
        setCriando(false);
        setErro("Conta criada! Não foi possível entrar automaticamente, tente entrar.");
      } else {
        setErro(mensagemDeErro(err));
      }
    } finally {
      setCarregando(false);
    }
  }

  return (
    <main className="login">
      <div className="login__card">
        <h1>{criando ? "Criar conta" : "Entrar"}</h1>

        <form className="login__form" onSubmit={enviar}>
          {criando && (
            <div className="login__campo">
              <label htmlFor="nome">Nome</label>
              <input id="nome" value={form.nome} onChange={mudar("nome")}
                autoComplete="name" required />
            </div>
          )}

          <div className="login__campo">
            <label htmlFor="email">E-mail</label>
            <input id="email" type="email" value={form.email} onChange={mudar("email")}
              autoComplete="email" required />
          </div>

          <div className="login__campo">
            <label htmlFor="senha">{criando ? "Senha (mín. 6 caracteres)" : "Senha"}</label>
            <input id="senha" type="password" value={form.senha} onChange={mudar("senha")}
              autoComplete={criando ? "new-password" : "current-password"}
              minLength={criando ? 6 : undefined} required />
          </div>

          {erro && <p role="alert" className="login__erro">{erro}</p>}

          <button className="btn" disabled={carregando}>
            {carregando ? "Aguarde..." : criando ? "Criar conta" : "Entrar"}
          </button>
        </form>

        <div className="login__rodape">
          <span>{criando ? "Já tem conta?" : "Não tem conta?"}</span>
          <button type="button" className="login__alternar" onClick={alternar}>
            {criando ? "Entrar" : "Criar conta"}
          </button>
        </div>
      </div>
    </main>
  );
}
