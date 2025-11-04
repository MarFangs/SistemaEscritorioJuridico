# app/routes/processos.py
"""
Rotas de gerenciamento de processos
"""

from flask import Blueprint, request, jsonify, session
from app.services import ProcessoService
import logging

logger = logging.getLogger(__name__)

bp = Blueprint('processos', __name__, url_prefix='/api')


def verificar_autenticacao():
    """Verifica se usuário está autenticado"""
    if 'usuario' not in session:
        return False, "Não autenticado"
    return True, None


@bp.route('/processos', methods=['GET'])
def listar_processos():
    """Lista todos os processos"""
    try:
        # Verificar autenticação
        autenticado, erro = verificar_autenticacao()
        if not autenticado:
            return jsonify({'success': False, 'error': erro}), 401
        
        # Listar processos
        processos = ProcessoService.listar_todos()
        
        return jsonify({
            'success': True,
            'processos': processos
        })
        
    except Exception as e:
        logger.error(f"Erro ao listar processos: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@bp.route('/processos', methods=['POST'])
def criar_processo():
    """Cria novo processo"""
    try:
        # Verificar autenticação
        autenticado, erro = verificar_autenticacao()
        if not autenticado:
            return jsonify({'success': False, 'error': erro}), 401
        
        dados = request.get_json()
        
        if not dados:
            return jsonify({'success': False, 'error': 'Nenhum dado enviado'}), 400
        
        # Criar processo usando Service
        sucesso, mensagem = ProcessoService.criar(dados)
        
        if sucesso:
            logger.info(f"Processo criado: {dados.get('numero')}")
            return jsonify({
                'success': True,
                'message': mensagem
            })
        else:
            return jsonify({
                'success': False,
                'error': mensagem
            }), 400
            
    except Exception as e:
        logger.error(f"Erro ao criar processo: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@bp.route('/processos/<numero>', methods=['GET'])
def obter_processo(numero):
    """Obtém processo por número"""
    try:
        # Verificar autenticação
        autenticado, erro = verificar_autenticacao()
        if not autenticado:
            return jsonify({'success': False, 'error': erro}), 401
        
        processo = ProcessoService.obter_por_numero(numero)
        
        if processo:
            return jsonify({
                'success': True,
                'processo': processo
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Processo não encontrado'
            }), 404
            
    except Exception as e:
        logger.error(f"Erro ao obter processo: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@bp.route('/processos/<numero>', methods=['PUT'])
def atualizar_processo(numero):
    """Atualiza processo existente"""
    try:
        # Verificar autenticação
        autenticado, erro = verificar_autenticacao()
        if not autenticado:
            return jsonify({'success': False, 'error': erro}), 401
        
        dados = request.get_json()
        
        if not dados:
            return jsonify({'success': False, 'error': 'Nenhum dado enviado'}), 400
        
        # Atualizar processo
        sucesso, mensagem = ProcessoService.atualizar(numero, dados)
        
        if sucesso:
            logger.info(f"Processo atualizado: {numero}")
            return jsonify({
                'success': True,
                'message': mensagem
            })
        else:
            return jsonify({
                'success': False,
                'error': mensagem
            }), 400
            
    except Exception as e:
        logger.error(f"Erro ao atualizar processo: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@bp.route('/processos/<numero>', methods=['DELETE'])
def deletar_processo(numero):
    """Deleta processo"""
    try:
        # Verificar autenticação
        autenticado, erro = verificar_autenticacao()
        if not autenticado:
            return jsonify({'success': False, 'error': erro}), 401
        
        # Deletar processo
        sucesso, mensagem = ProcessoService.deletar(numero)
        
        if sucesso:
            logger.info(f"Processo deletado: {numero}")
            return jsonify({
                'success': True,
                'message': mensagem
            })
        else:
            return jsonify({
                'success': False,
                'error': mensagem
            }), 400
            
    except Exception as e:
        logger.error(f"Erro ao deletar processo: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@bp.route('/buscar', methods=['GET'])
def buscar_processos():
    """Busca processos por termo"""
    try:
        # Verificar autenticação
        autenticado, erro = verificar_autenticacao()
        if not autenticado:
            return jsonify({'success': False, 'error': erro}), 401
        
        termo = request.args.get('q', '')
        processos = ProcessoService.buscar(termo)
        
        return jsonify({
            'success': True,
            'processos': processos
        })
        
    except Exception as e:
        logger.error(f"Erro ao buscar processos: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500