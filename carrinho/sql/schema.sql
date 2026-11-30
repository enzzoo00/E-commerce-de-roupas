-- Banco do microsserviço de Carrinho.
-- Em banco hospedado (Railway), as linhas CREATE DATABASE e USE são ignoradas
-- automaticamente pelo AUTO_MIGRATE, pois o provedor já cria o database.
CREATE DATABASE IF NOT EXISTS carrinho_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE carrinho_db;

-- Cada linha é um item no carrinho de um cliente.
-- Não existe tabela "carrinhos": cada cliente tem um único carrinho,
-- formado por todos os itens com o seu cliente_id.
-- Nome e preço são guardados no momento em que o item foi adicionado;
-- o serviço de Pedidos confere o preço real no Catálogo ao finalizar a compra.
CREATE TABLE IF NOT EXISTS itens_carrinho (
  id             INT AUTO_INCREMENT PRIMARY KEY,
  cliente_id     INT            NOT NULL,
  produto_id     INT            NOT NULL,
  nome           VARCHAR(120)   NOT NULL,
  preco          DECIMAL(10, 2) NOT NULL,
  tamanho        VARCHAR(10)    NOT NULL,
  cor            VARCHAR(30)    NOT NULL,
  quantidade     INT            NOT NULL,
  imagem_url     VARCHAR(500),
  criado_em      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  atualizado_em  TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  -- O mesmo produto, no mesmo tamanho e cor, aparece uma vez só (a quantidade é somada)
  UNIQUE KEY uk_item (cliente_id, produto_id, tamanho, cor),
  INDEX idx_cliente (cliente_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
