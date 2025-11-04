# app/routes/relatorios.py
"""
Rotas de relatórios e estatísticas
"""

from flask import Blueprint, request, jsonify, session
from app.services import RelatorioService
import logging

logger = logging.getLogger(__name__)

bp = Blueprint('relatorios', __name__, url_prefix='/api')


def verificar_autenticacao():
    """Verifica se usuário está autenticado"""
    if 'usuario' not in session:
        return False, "Não autenticado"
    return True, None


@bp.route('/relatorios', methods=['GET'])
def gerar_relatorio():
    """Gera relatório mensal de processos"""
    try:
        # Verificar autenticação
        autenticado, erro = verificar_autenticacao()
        if not autenticado:
            return jsonify({'success': False, 'error': erro}), 401
        
        # Obter parâmetros
        mes = request.args.get('mes', type=int)
        ano = request.args.get('ano', type=int)
        
        # Gerar relatório
        relatorio = RelatorioService.gerar_mensal(mes, ano)
        
        return jsonify({
            'success': True,
            'relatorio': relatorio
        })
        
    except Exception as e:
        logger.error(f"Erro ao gerar relatório: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500