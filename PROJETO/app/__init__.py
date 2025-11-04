# app/__init__.py
"""
Factory para criar instância da aplicação Flask
"""

from flask import Flask
from flask_cors import CORS
import logging
import os

from app.config import current_config
from app.utils.logger import setup_logging


def create_app(config=None):
    """
    Factory function para criar a aplicação Flask
    """
    
    app = Flask(__name__, template_folder='templates', static_folder='static')
    
    # Configuração
    if config is None:
        config = current_config
    app.config.from_object(config)
    
    # CORS
    CORS(app, supports_credentials=True)
    
    # Logging
    setup_logging(app.config['LOG_FILE'], app.config['LOG_LEVEL'])
    
    # Criar diretórios necessários
    _create_directories(app.config)
    
    # IMPORTANTE: Inicializar banco ANTES de registrar blueprints
    from app.database import init_db
    init_db(app)
    
    # Registrar blueprints (rotas)
    _register_blueprints(app)
    
    # Tratamento de erros
    _register_error_handlers(app)
    
    return app


def _create_directories(config):
    """Criar diretórios necessários"""
    directories = [
        config['UPLOAD_FOLDER'],
        config['DATA_FOLDER'],
        config['BACKUP_FOLDER'],
        config['DOCUMENTS_FOLDER'],
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)


def _register_blueprints(app):
    """Registrar rotas (blueprints)"""
    from app.routes import auth, processos, prazos, documentos, relatorios, usuarios
    
    # Registrar rotas de página
    app.add_url_rule('/', 'index', auth.index)
    app.add_url_rule('/dashboard', 'dashboard', auth.dashboard)
    
    # Registrar blueprints de API
    app.register_blueprint(auth.bp)
    app.register_blueprint(processos.bp)
    app.register_blueprint(prazos.bp)
    app.register_blueprint(documentos.bp)
    app.register_blueprint(relatorios.bp)
    app.register_blueprint(usuarios.bp)


def _register_error_handlers(app):
    """Registrar tratadores de erro"""
    
    @app.errorhandler(404)
    def not_found(error):
        from flask import jsonify
        return jsonify({
            'success': False,
            'error': 'Endpoint não encontrado'
        }), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        from flask import jsonify
        app.logger.error(f'Erro interno: {error}')
        return jsonify({
            'success': False,
            'error': 'Erro interno do servidor'
        }), 500
    
    @app.errorhandler(401)
    def unauthorized(error):
        from flask import jsonify
        return jsonify({
            'success': False,
            'error': 'Não autenticado'
        }), 401