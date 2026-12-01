const express = require("express");
const cors = require("cors");
const swaggerUi = require("swagger-ui-express");
const openapi = require("./docs/openapi.json");
const routes = require("./routes");
const { notFound, errorHandler } = require("./middlewares/erros");

const app = express();
app.disable("x-powered-by");

// Origens permitidas (separe por vírgula): o frontend local e o da Vercel
const origens = (process.env.FRONTEND_URL || "http://localhost:5173")
  .split(",")
  .map((o) => o.trim())
  .filter(Boolean);

app.use(cors({ origin: origens }));
app.use(express.json({ limit: "100kb" }));

app.get("/health", (req, res) => res.json({ status: "ok", servico: "clientes" }));
// Documentação interativa (Swagger UI) e a especificação OpenAPI em JSON
app.get("/docs.json", (req, res) => res.json(openapi));
app.use("/docs", swaggerUi.serve, swaggerUi.setup(openapi, { customSiteTitle: "API de Clientes" }));

app.use("/clientes", routes);

app.use(notFound);
app.use(errorHandler);

module.exports = app;
