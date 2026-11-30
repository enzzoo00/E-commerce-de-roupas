-- Banco do microsserviço de Pedidos.
-- Em banco hospedado (Railway), as linhas CREATE DATABASE e USE são ignoradas
-- automaticamente pelo AUTO_MIGRATE, pois o provedor já cria o database.
CREATE DATABASE IF NOT EXISTS pedidos_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE pedidos_db;

-- Status possíveis:
--   AGUARDANDO_PAGAMENTO  pedido salvo, estoque abatido, cobrança em andamento
--   PAGO                  pagamento aprovado
--   PAGAMENTO_RECUSADO    pagamento recusado (o estoque é devolvido)
CREATE TABLE IF NOT EXISTS pedidos (
  id                INT AUTO_INCREMENT PRIMARY KEY,
  cliente_id        INT            NOT NULL,
  status            VARCHAR(30)    NOT NULL,
  metodo_pagamento  VARCHAR(10)    NOT NULL,
  valor_total       DECIMAL(10, 2) NOT NULL,
  pagamento_id      VARCHAR(64),
  endereco_entrega  VARCHAR(300),
  criado_em         TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  atualizado_em     TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_cliente (cliente_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Cópia dos itens no momento da compra: o histórico não muda
-- se o produto mudar de preço ou sair do catálogo depois.
CREATE TABLE IF NOT EXISTS itens_pedido (
  id              INT AUTO_INCREMENT PRIMARY KEY,
  pedido_id       INT            NOT NULL,
  produto_id      INT            NOT NULL,
  nome            VARCHAR(120)   NOT NULL,
  tamanho         VARCHAR(10)    NOT NULL,
  cor             VARCHAR(30)    NOT NULL,
  quantidade      INT            NOT NULL,
  preco_unitario  DECIMAL(10, 2) NOT NULL,
  subtotal        DECIMAL(10, 2) NOT NULL,
  CONSTRAINT fk_itens_pedido
    FOREIGN KEY (pedido_id) REFERENCES pedidos(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
