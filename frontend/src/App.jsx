import { BrowserRouter, Routes, Route } from "react-router-dom";
import { AuthProvider } from "./context/AuthContext";
import { CarrinhoProvider, useCarrinho } from "./context/CarrinhoContext";
import Navbar from "./components/NavBar";
import RotaProtegida from "./components/RotaProtegida";
import Catalogo from "./pages/Catalogo";
import Login from "./pages/Login";
import Carrinho from "./pages/Carrinho";
import Checkout from "./pages/Checkout";
import Pedidos from "./pages/Pedidos";

function Loja() {
  const { carrinho } = useCarrinho();

  return (
    <BrowserRouter>
      <Navbar quantidadeCarrinho={carrinho?.quantidadeItens ?? 0} />
      <main className="container">
        <Routes>
          <Route path="/" element={<Catalogo />} />
          <Route path="/login" element={<Login />} />
          <Route path="/carrinho" element={<RotaProtegida><Carrinho /></RotaProtegida>} />
          <Route path="/checkout" element={<RotaProtegida><Checkout /></RotaProtegida>} />
          <Route path="/pedidos" element={<RotaProtegida><Pedidos /></RotaProtegida>} />
        </Routes>
      </main>
    </BrowserRouter>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <CarrinhoProvider>
        <Loja />
      </CarrinhoProvider>
    </AuthProvider>
  );
}
