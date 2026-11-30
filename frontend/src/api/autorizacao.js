// Header com o token do login, usado pelos serviços que exigem autenticação
export const comToken = () => ({
  headers: { Authorization: `Bearer ${localStorage.getItem("token")}` },
});
