import { Navigate, useLocation } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function RotaProtegida({ children }) {
  const { cliente } = useAuth();
  const { pathname } = useLocation();
  return cliente ? children : <Navigate to="/login" state={{ de: pathname }} replace />;
}
