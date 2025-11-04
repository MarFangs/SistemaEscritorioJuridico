# app/routes/auth.py
"""
Rotas de autenticação (login, logout, usuário)
"""

from flask import Blueprint, request, jsonify, session, render_template, redirect, url_for
from app.services import UsuarioService
import logging

logger = logging.getLogger(__name__)

# Criar blueprint
bp = Blueprint('auth', __name__, url_prefix='/api')


@bp.route('/', methods=['GET'])
def index():
    """Página inicial - redireciona para login ou dashboard"""
    if 'usuario' in session:
        return redirect('/dashboard')
    return render_template('login.html')


@bp.route('/dashboard', methods=['GET'])
def dashboard():
    """Dashboard principal - requer autenticação"""
    if 'usuario' not in session:
        return redirect('/')
    return render_template('dashboard.html')


@bp.route('/login', methods=['POST'])
def login():
    """
    Endpoint de autenticação
    
    Payload esperado:
    {
        "usuario": "email@exemplo.com ou 000.000.000-00",
        "senha": "senha123"
    }
    """
    try:
        dados = request.get_json()
        
        if not dados:
            return jsonify({
                'success': False,
                'error': 'Nenhum dado foi enviado'
            }), 400
        
        usuario = dados.get('usuario', '').strip()
        senha = dados.get('senha', '')
        
        if not usuario or not senha:
            return jsonify({
                'success': False,
                'error': 'Usuário e senha são obrigatórios'
            }), 400
        
        # Autenticar usando o Service
        sucesso, resultado = UsuarioService.autenticar(usuario, senha)
        
        if not sucesso:
            return jsonify({
                'success': False,
                'error': resultado
            }), 401
        
        # Salvar sessão
        session['usuario'] = usuario
        session['dados_usuario'] = {
            'nome': resultado['nome'],
            'tipo': resultado['tipo'],
            'email_ou_cpf': usuario
        }
        session.permanent = True
        
        logger.info(f"Login bem-sucedido: {usuario}")
        
        return jsonify({
            'success': True,
            'message': 'Login realizado com sucesso',
            'usuario': {
                'nome': resultado['nome'],
                'tipo': resultado['tipo']
            }
        })
        
    except Exception as e:
        logger.error(f"Erro no login: {e}")
        return jsonify({
            'success': False,
            'error': f'Erro interno: {str(e)}'
        }), 500


@bp.route('/logout', methods=['POST'])
def logout():
    """Logout do usuário"""
    usuario = session.get('usuario', 'Desconhecido')
    session.clear()
    logger.info(f"Logout: {usuario}")
    return jsonify({
        'success': True,
        'message': 'Logout realizado com sucesso'
    })


@bp.route('/usuario', methods=['GET'])
def get_usuario():
    """Obter dados do usuário logado"""
    if 'usuario' not in session:
        return jsonify({
            'success': False,
            'error': 'Usuário não autenticado'
        }), 401
    
    return jsonify({
        'success': True,
        'usuario': session['dados_usuario']
    })