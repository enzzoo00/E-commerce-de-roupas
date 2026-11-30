const fs = require("fs");
const path = require("path");
const mysql = require("mysql2/promise");

// Executa o schema.sql (usa CREATE TABLE IF NOT EXISTS, então é seguro repetir).
// Remove as linhas CREATE DATABASE e USE, pois o Railway já cria o database.
async function migrar() {
  const sql = fs
    .readFileSync(path.join(__dirname, "../../sql/schema.sql"), "utf8")
    .replace(/^\s*CREATE DATABASE.*;\s*$/gim, "")
    .replace(/^\s*USE\s+.*;\s*$/gim, "");

  const conn = await mysql.createConnection({
    host: process.env.DB_HOST,
    port: Number(process.env.DB_PORT) || 3306,
    user: process.env.DB_USER,
    password: process.env.DB_PASSWORD,
    database: process.env.DB_NAME,
    ssl: process.env.DB_SSL === "true" ? { rejectUnauthorized: false } : undefined,
    multipleStatements: true,
  });

  try {
    await conn.query(sql);
  } finally {
    await conn.end();
  }
}

module.exports = { migrar };
