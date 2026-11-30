"""Ponto de entrada do serviço de Pedidos.

Rodar localmente:  uvicorn app.main:app --reload --port 8002
Documentação:      http://localhost:8002/docs
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app import config, db
from app.routes import router
from app.servicos_externos import ErroServico

log = logging.getLogger("uvicorn.error")


@asynccontextmanager
async def ciclo_de_vida(app: FastAPI):
    if config.AUTH_ATIVA and not config.JWT_SECRET:
        raise RuntimeError("JWT_SECRET não definido. Copie .env.example para .env e preencha.")

    if config.AUTO_MIGRATE:
        try:
            db.migrar()
            log.info("Tabelas verificadas/criadas")
        except Exception as erro:
            log.error("Falha ao criar as tabelas: %s", erro)

    try:
        db.testar_conexao()
        log.info("Conexão com o MySQL OK")
    except Exception as erro:
        log.error("Não foi possível conectar ao MySQL: %s", erro)

    simulados = [
        nome
        for nome, ativo in (
            ("Clientes", config.USAR_MOCK_CLIENTES),
            ("Catálogo/Estoque", config.USAR_MOCK_CATALOGO),
            ("Pagamento", config.USAR_MOCK_PAGAMENTO),
        )
        if ativo
    ]
    if simulados:
        log.warning("Modo simulado ativo para: %s", ", ".join(simulados))

    yield


app = FastAPI(
    title="Serviço de Pedidos",
    description="E-commerce de Roupas · Integrante 3 · Python + FastAPI + MySQL · orquestra a compra",
    version="1.0.0",
    lifespan=ciclo_de_vida,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.FRONTEND_URLS,
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.exception_handler(ErroServico)
async def erro_servico(request: Request, exc: ErroServico):
    return JSONResponse(status_code=exc.status, content={"mensagem": exc.mensagem})


@app.exception_handler(StarletteHTTPException)
async def erro_http(request: Request, exc: StarletteHTTPException):
    mensagem = exc.detail if isinstance(exc.detail, str) else "Erro na requisição."
    if exc.status_code == 404 and mensagem == "Not Found":
        mensagem = "Rota não encontrada."
    return JSONResponse(status_code=exc.status_code, content={"mensagem": mensagem})


@app.exception_handler(RequestValidationError)
async def erro_validacao(request: Request, exc: RequestValidationError):
    erros = [
        {"campo": ".".join(str(parte) for parte in e["loc"][1:]) or str(e["loc"][0]), "erro": e["msg"]}
        for e in exc.errors()
    ]
    return JSONResponse(status_code=400, content={"mensagem": "Dados inválidos.", "erros": erros})


@app.exception_handler(Exception)
async def erro_interno(request: Request, exc: Exception):
    log.exception("Erro inesperado")
    return JSONResponse(status_code=500, content={"mensagem": "Erro interno no serviço de Pedidos."})


@app.get("/health", tags=["Saúde"], summary="Mostra que o serviço está no ar")
def health():
    return {
        "status": "ok",
        "servico": "pedidos",
        "modoSimulado": {
            "clientes": config.USAR_MOCK_CLIENTES,
            "catalogo": config.USAR_MOCK_CATALOGO,
            "pagamento": config.USAR_MOCK_PAGAMENTO,
        },
    }


app.include_router(router)
