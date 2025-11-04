# app/routes/__init__.py
"""
Blueprints (rotas) da aplicação
"""

# Importar cada módulo de rota individualmente
from app.routes import auth
from app.routes import processos
from app.routes import prazos
from app.routes import documentos
from app.routes import relatorios
from app.routes import usuarios

__all__ = [
    'auth',
    'processos',
    'prazos',
    'documentos',
    'relatorios',
    'usuarios'
]