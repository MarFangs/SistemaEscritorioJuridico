# app/database.py
"""
Configuração do banco de dados
"""

from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

# Instâncias globais
db = SQLAlchemy()
migrate = Migrate()


def init_db(app):
    """
    Inicializa o banco de dados com a aplicação
    
    Args:
        app: Instância Flask
    """
    # IMPORTANTE: Inicializar ANTES de usar
    db.init_app(app)
    migrate.init_app(app, db)
    
    # Registrar models ANTES de criar tabelas
    with app.app_context():
        # Importar models para registrar com SQLAlchemy
        from app import models  # Importa o módulo inteiro
        
        # Criar todas as tabelas
        db.create_all()
        
        print("✅ Tabelas criadas no banco de dados")
        
        # Criar usuários demo
        criar_usuarios_demo()


def criar_usuarios_demo():
    """Cria usuários de demonstração se não existirem"""
    from app.models import Usuario
    from app.utils.helpers import gerar_hash_demo
    
    usuarios_demo = [
        {
            'email_ou_cpf': 'admin@sistema.com',
            'senha': 'admin123',
            'nome': 'Administrador do Sistema',
            'tipo': 'admin',
            'ativo': True
        },
        {
            'email_ou_cpf': 'escritorio@juridico.com',
            'senha': 'juridico2025',
            'nome': 'Escritório Jurídico',
            'tipo': 'escritorio',
            'ativo': True
        },
        {
            'email_ou_cpf': '123.456.789-00',
            'senha': 'advogado123',
            'nome': 'Dr. Silva Santos',
            'tipo': 'advogado',
            'ativo': True
        }
    ]
    
    for dados in usuarios_demo:
        # Verificar se já existe
        usuario_existente = Usuario.query.filter_by(
            email_ou_cpf=dados['email_ou_cpf']
        ).first()
        
        if not usuario_existente:
            usuario = Usuario(
                email_ou_cpf=dados['email_ou_cpf'],
                senha_hash=gerar_hash_demo(dados['senha']),
                nome=dados['nome'],
                tipo=dados['tipo'],
                ativo=dados['ativo']
            )
            db.session.add(usuario)
            print(f"✅ Usuário demo criado: {dados['email_ou_cpf']}")
    
    try:
        db.session.commit()
        print("✅ Usuários demo salvos no banco")
    except Exception as e:
        print(f"❌ Erro ao criar usuários demo: {e}")
        db.session.rollback()