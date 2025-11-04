# app/routes/usuarios.py
"""
Rotas de gerenciamento de usuários (Admin)
"""

from flask import Blueprint, request, jsonify, session
from app.services import UsuarioService
import logging

logger = logging.getLogger(__name__)

bp = Blueprint('usuarios', __name__, url_prefix='/api')


def verificar_admin():
    """Verifica se usuário logado é admin"""
    if 'usuario' not in session:
        return False, "Não autenticado"
    
    if session.get('dados_usuario', {}).get('tipo') != 'admin':
        return False, "Acesso negado. Apenas administradores"
    
    return True, None


@bp.route('/usuarios', methods=['GET'])
def listar_usuarios():
    """Lista todos os usuários (apenas admin)"""
    try:
        # Verificar permissão
        eh_admin, erro = verificar_admin()
        if not eh_admin:
            return jsonify({'success': False, 'error': erro}), 403
        
        # Listar usuários
        usuarios = UsuarioService.listar_todos()
        
        return jsonify({
            'success': True,
            'usuarios': usuarios
        })
        
    except Exception as e:
        logger.error(f"Erro ao listar usuários: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@bp.route('/usuarios', methods=['POST'])
def criar_usuario():
    """Cria novo usuário (apenas admin)"""
    try:
        # Verificar permissão
        eh_admin, erro = verificar_admin()
        if not eh_admin:
            return jsonify({'success': False, 'error': erro}), 403
        
        dados = request.get_json()
        
        if not dados:
            return jsonify({'success': False, 'error': 'Nenhum dado enviado'}), 400
        
        # Criar usuário usando Service
        sucesso, mensagem = UsuarioService.criar(
            email_ou_cpf=dados.get('usuario'),
            senha=dados.get('senha'),
            nome=dados.get('nome'),
            tipo=dados.get('tipo', 'advogado'),
            ativo=dados.get('ativo', True)
        )
        
        if sucesso:
            logger.info(f"Usuário criado: {dados.get('usuario')}")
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
        logger.error(f"Erro ao criar usuário: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@bp.route('/usuarios/<email_ou_cpf>/toggle', methods=['PUT'])
def toggle_usuario(email_ou_cpf):
    """Ativa/desativa usuário (apenas admin)"""
    try:
        # Verificar permissão
        eh_admin, erro = verificar_admin()
        if not eh_admin:
            return jsonify({'success': False, 'error': erro}), 403
        
        # Obter usuário atual
        usuario = UsuarioService.obter_por_email_cpf(email_ou_cpf)
        
        if not usuario:
            return jsonify({'success': False, 'error': 'Usuário não encontrado'}), 404
        
        # Toggle status
        novo_status = not usuario['ativo']
        sucesso, mensagem = UsuarioService.atualizar_status(email_ou_cpf, novo_status)
        
        if sucesso:
            logger.info(f"Status alterado: {email_ou_cpf} -> {novo_status}")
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
        logger.error(f"Erro ao toggle usuário: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@bp.route('/usuarios/<email_ou_cpf>', methods=['DELETE'])
def deletar_usuario(email_ou_cpf):
    """Deleta usuário (apenas admin)"""
    try:
        # Verificar permissão
        eh_admin, erro = verificar_admin()
        if not eh_admin:
            return jsonify({'success': False, 'error': erro}), 403
        
        # Deletar
        sucesso, mensagem = UsuarioService.deletar(email_ou_cpf)
        
        if sucesso:
            logger.info(f"Usuário deletado: {email_ou_cpf}")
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
        logger.error(f"Erro ao deletar usuário: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@bp.route('/usuarios/senha', methods=['PUT'])
def alterar_senha():
    """Altera senha do usuário logado"""
    try:
        if 'usuario' not in session:
            return jsonify({'success': False, 'error': 'Não autenticado'}), 401
        
        dados = request.get_json()
        
        if not dados:
            return jsonify({'success': False, 'error': 'Nenhum dado enviado'}), 400
        
        email_ou_cpf = session['usuario']
        senha_atual = dados.get('senhaAtual')
        senha_nova = dados.get('senhaNova')
        
        if not senha_atual or not senha_nova:
            return jsonify({
                'success': False,
                'error': 'Senha atual e nova senha são obrigatórias'
            }), 400
        
        # Alterar senha
        sucesso, mensagem = UsuarioService.alterar_senha(
            email_ou_cpf,
            senha_atual,
            senha_nova
        )
        
        if sucesso:
            logger.info(f"Senha alterada: {email_ou_cpf}")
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
        logger.error(f"Erro ao alterar senha: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
        
    @bp.route('/usuarios/<email_ou_cpf>', methods=['PUT'])
    def atualizar_usuario(email_ou_cpf):
        """Atualiza dados de um usuário (apenas admin)"""
        try:
            # Verificar permissão
            eh_admin, erro = verificar_admin()
            if not eh_admin:
                return jsonify({'success': False, 'error': erro}), 403
            
            dados = request.get_json()
            
            if not dados:
                return jsonify({'success': False, 'error': 'Nenhum dado enviado'}), 400
            
            # Atualizar usuário
            sucesso, mensagem = UsuarioService.atualizar(email_ou_cpf, dados)
            
            if sucesso:
                logger.info(f"Usuário atualizado: {email_ou_cpf}")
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
            logger.error(f"Erro ao atualizar usuário: {e}")
            return jsonify({
                'success': False,
                'error': str(e)
            }), 500