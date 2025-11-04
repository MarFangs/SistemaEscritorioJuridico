# app/services/__init__.py
"""
Serviços de lógica de negócio
"""

try:
    from app.services.usuario_service import UsuarioService
except ImportError as e:
    print(f"Erro ao importar UsuarioService: {e}")
    UsuarioService = None

try:
    from app.services.processo_service import ProcessoService
except ImportError as e:
    print(f"Erro ao importar ProcessoService: {e}")
    ProcessoService = None
    
try:
    from app.services.relatorio_service import RelatorioService
except ImportError as e:
    print(f"Erro ao importar RelatorioService: {e}")
    RelatorioService = None

__all__ = ['UsuarioService', 'ProcessoService', 'RelatorioService']