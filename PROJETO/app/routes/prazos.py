# app/routes/prazos.py
from flask import Blueprint

bp = Blueprint('prazos', __name__, url_prefix='/api')

# TODO: Implementar rotas de prazos# app/routes/prazos.py
"""
Rotas de controle de prazos
"""

from flask import Blueprint, request, jsonify, session
from app.services import ProcessoService
import logging

logger = logging.getLogger(__name__)

bp = Blueprint('prazos', __name__, url_prefix='/api')


def verificar_autenticacao():
    """Verifica se usuário está autenticado"""
    if 'usuario' not in session:
        return False, "Não autenticado"
    return True, None


@bp.route('/prazos', methods=['GET'])
def calcular_prazos():
    """Calcula prazos de todos os processos"""
    try:
        # Verificar autenticação
        autenticado, erro = verificar_autenticacao()
        if not autenticado:
            return jsonify({'success': False, 'error': erro}), 401
        
        # Calcular prazos
        prazos = ProcessoService.calcular_prazos()
        
        return jsonify({
            'success': True,
            'prazos': prazos
        })
        
    except Exception as e:
        logger.error(f"Erro ao calcular prazos: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500