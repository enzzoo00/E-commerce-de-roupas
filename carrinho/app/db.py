"""Conexão com o MySQL do Carrinho (carrinho_db). Nenhum outro serviço acessa este banco."""
import re
from contextlib import contextmanager
from pathlib import Path

import pymysql
from pymysql.constants import CLIENT
from pymysql.cursors import DictCursor

from app import config


def _conectar(multi: bool = False) -> pymysql.connections.Connection:
    return pymysql.connect(
        host=config.DB_HOST,
        port=config.DB_PORT,
        user=config.DB_USER,
        password=config.DB_PASSWORD,
        database=config.DB_NAME,
        charset="utf8mb4",
        cursorclass=DictCursor,
        autocommit=False,
        # Conexão criptografada sem conferir o certificado (bancos hospedados)
        ssl={"fake_flag_to_enable_tls": True} if config.DB_SSL else None,
        client_flag=CLIENT.MULTI_STATEMENTS if multi else 0,
        connect_timeout=10,
    )


@contextmanager
def conexao():
    """Abre uma conexão, faz commit se deu tudo certo e rollback se deu erro."""
    conn = _conectar()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def testar_conexao() -> None:
    with conexao() as conn, conn.cursor() as cur:
        cur.execute("SELECT 1")


def migrar() -> None:
    """Executa o sql/schema.sql (CREATE TABLE IF NOT EXISTS, então é seguro repetir).
    Remove as linhas CREATE DATABASE e USE, pois o Railway já cria o database."""
    caminho = Path(__file__).resolve().parent.parent / "sql" / "schema.sql"
    sql = caminho.read_text(encoding="utf-8")
    sql = re.sub(r"^\s*CREATE DATABASE.*;\s*$", "", sql, flags=re.IGNORECASE | re.MULTILINE)
    sql = re.sub(r"^\s*USE\s+.*;\s*$", "", sql, flags=re.IGNORECASE | re.MULTILINE)

    conn = _conectar(multi=True)
    try:
        with conn.cursor() as cur:
            cur.execute(sql)
            while cur.nextset():
                pass
        conn.commit()
    finally:
        conn.close()
