Loja virtual de roupas feita em microsserviços. Cada serviço cuida de uma parte do negócio e roda de forma independente, conversando com os outros por API.

Projeto da disciplina Projeto e Arquitetura de sistemas · Professor(a): Ronaldo 

🌐 Site no ar: https://e-commerce-de-roupas.vercel.app
Equipe
Integrante	Responsabilidade
Alef (Integrante 1)	Front-end e serviço de Clientes (Node.js)
Enzo (Integrante 2)	Catálogo, Estoque e Pagamento (Java)
Pedro Pompeu (Integrante 3)	Carrinho e Pedidos (Python)
Arquitetura

Diagrama de microsserviços do E-commerce de Roupas

Cada serviço (exceto o front-end) tem o seu próprio banco de dados, que só ele acessa. A comunicação entre os serviços é feita por REST/JSON.

Serviço	Pasta	Tecnologia	Integrante	Função
Front-end	frontend/	React + Vite (Node.js)	1	Login, cadastro, catálogo com busca e filtro, carrinho, checkout e pedidos
Clientes	[pasta ou link do repositório]	Node.js	1	Cadastro, login (JWT de 8 horas), perfil e endereços
Carrinho	[pasta ou link do repositório]	Python	3	Adicionar/remover item, alterar quantidade e calcular total
Pedidos	pedidos/	Python + FastAPI	3	Cria o pedido, guarda histórico e status; orquestra a compra
Catálogo e Estoque	catalogo-estoque/	Java + Spring Boot	2	Buscar e filtrar produtos, consultar e abater estoque
Pagamento	src/	Java	2	Pix, cartão e consulta de pagamentos

O serviço de Pedidos é o orquestrador: valida o cliente, lê o carrinho, confere preço e estoque no catálogo, cobra no pagamento e salva o pedido. O detalhe do fluxo está em pedidos/API.md.

A autenticação usa JWT. Os serviços que validam o token compartilham o mesmo JWT_SECRET.

Funcionalidades do front-end
Catálogo de produtos com imagens e filtro por categoria, buscado do serviço de Catálogo
Tamanhos e cores de cada produto conforme o estoque; produto sem estoque aparece como "Esgotado"
Cadastro e login
Carrinho de compras
Checkout
Histórico de pedidos

As fotos dos produtos ficam no front-end, em frontend/public/produtos/, e o nome do arquivo é o id do produto no catálogo (1.jpg a 8.jpg).

Rodar o front-end localmente

Requer Node.js 20 ou superior.

bash
cd frontend
npm install
npm run dev

Abra o endereço mostrado no terminal (normalmente http://localhost:5173).

Variáveis de ambiente

Crie o arquivo frontend/.env.local (ele não vai para o GitHub) com os endereços dos serviços:

env
VITE_API_CLIENTES=https://clientes-production-840f3932.up.railway.app/docs
VITE_API_CARRINHO=https://carrinho-production-9f8c9b6d.up.railway.app
VITE_API_CATALOGO=https://clientes-production-840f3932.up.railway.app/docs.json
VITE_API_PEDIDOS=https://pedidos-production-af83d644.up.railway.app

Use as URLs sem barra no final. Sem VITE_API_CATALOGO, o front tenta http://localhost:8082. Na Vercel, as mesmas variáveis são cadastradas em Settings → Environment Variables.

Rodar os outros serviços

Cada serviço tem as instruções na própria pasta:

Pedidos: pedidos/README.md
Catálogo e Estoque: catalogo-estoque/ (./mvnw spring-boot:run, porta 8082)
Deploy
Serviços de back-end: Railway
Front-end: Vercel (a pasta frontend/ tem o vercel.json para as rotas do React)
Estrutura do repositório
E-commerce-de-roupas/
├── frontend/           # React + Vite
├── catalogo-estoque/   # Java + Spring Boot
├── pedidos/            # Python + FastAPI
├── src/                # Modelos e pagamento (Java)
└── docs/               # Diagrama e relatório em PDF
