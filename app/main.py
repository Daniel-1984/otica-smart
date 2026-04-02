import os
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.database import init_db
from app.routes import clientes, produtos, vendas, dashboard, auth
from app.routes import ordens, receitas, caixa, fornecedores, agendamentos, usuarios, relatorios

app = FastAPI(title='Ótica Smart API', version='2.0.0')

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)


@app.on_event('startup')
def startup_event():
    init_db()


@app.get('/api/health')
def healthcheck():
    return {'message': 'Ótica Smart API online'}


# Rotas da API com prefixo /api
app.include_router(auth.router, prefix='/api')
app.include_router(clientes.router, prefix='/api')
app.include_router(produtos.router, prefix='/api')
app.include_router(vendas.router, prefix='/api')
app.include_router(dashboard.router, prefix='/api')
app.include_router(ordens.router, prefix='/api')
app.include_router(receitas.router, prefix='/api')
app.include_router(caixa.router, prefix='/api')
app.include_router(fornecedores.router, prefix='/api')
app.include_router(agendamentos.router, prefix='/api')
app.include_router(usuarios.router, prefix='/api')
app.include_router(relatorios.router, prefix='/api')

# Serve o frontend React (deve ser o último)
STATIC_DIR = Path(__file__).resolve().parent.parent / 'static'
if STATIC_DIR.exists():
    app.mount('/', StaticFiles(directory=str(STATIC_DIR), html=True), name='static')
