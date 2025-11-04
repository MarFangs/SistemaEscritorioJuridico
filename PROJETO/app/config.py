# app/config.py
"""
Configurações centralizadas da aplicação
"""

import os
from datetime import timedelta
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()

# Diretório base do projeto - CORRIGIDO PRO WINDOWS
basedir = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))


class Config:
    """Configurações base"""
    
    # Flask
    SECRET_KEY = os.environ.get('SECRET_KEY') or os.urandom(24).hex()
    FLASK_ENV = os.environ.get('FLASK_ENV', 'development')
    
    # Session
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SECURE = False
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # Upload
    MAX_CONTENT_LENGTH = int(os.environ.get('MAX_FILE_SIZE', 16 * 1024 * 1024))
    UPLOAD_FOLDER = 'uploads'
    ALLOWED_EXTENSIONS = {'xlsx', 'xls', 'pdf', 'docx', 'txt'}
    
    # Diretórios
    DATA_FOLDER = 'dados'
    BACKUP_FOLDER = 'backups'
    DOCUMENTS_FOLDER = 'documentos_gerados'
    
    # Logging
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    LOG_FILE = 'sistema_juridico.log'
    
    # Database - Usando caminho absoluto no windows
    db_path = os.path.join(basedir, 'dados', 'sistema.db')
    SQLALCHEMY_DATABASE_URI = f'sqlite:///{db_path}'
    
    # RPA
    RPA_ENABLED = os.environ.get('RPA_ENABLED', 'False').lower() == 'true'
    RPA_TIMEOUT = int(os.environ.get('RPA_TIMEOUT', 30))


class DevelopmentConfig(Config):
    """Configurações de desenvolvimento"""
    DEBUG = True
    TESTING = False
    SESSION_COOKIE_SECURE = False
    SQLALCHEMY_ECHO = True


class TestingConfig(Config):
    """Configurações de testes"""
    DEBUG = True
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'


class ProductionConfig(Config):
    """Configurações de produção"""
    DEBUG = False
    TESTING = False
    SESSION_COOKIE_SECURE = True
    SQLALCHEMY_ECHO = False


# Selecionar configuração baseado no ambiente
config_by_name = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
}

current_config = config_by_name.get(
    os.environ.get('FLASK_ENV', 'development'),
    DevelopmentConfig
)