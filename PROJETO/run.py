#!/usr/bin/env python3
"""
Script de inicialização do Sistema Jurídico
"""

import os
import sys
import subprocess

def check_dependencies():
    """Verifica se as dependências estão instaladas"""
    try:
        import flask
        import pandas
        import docx
        from dotenv import load_dotenv
        print("✅ Todas as dependências estão instaladas")
        return True
    except ImportError as e:
        print(f"❌ Dependência não encontrada: {e}")
        print("📦 Instalando dependências...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
            print("✅ Dependências instaladas com sucesso")
            return True
        except subprocess.CalledProcessError:
            print("❌ Erro ao instalar dependências")
            return False


def create_directories():
    """Cria diretórios necessários"""
    directories = ['dados', 'uploads', 'documentos_gerados', 'backups']
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"📁 Diretório {directory} criado/verificado")


def main():
    """Função principal"""
    print("🚀 Iniciando Sistema Jurídico")
    print("=" * 50)
    
    if not check_dependencies():
        print("❌ Não foi possível instalar as dependências")
        sys.exit(1)
    
    create_directories()
    
    try:
        from app import create_app
        
        app = create_app()
        
        # Criação do banco de dados
        
        print("\n📊 Inicializando banco de dados...")
        with app.app_context():
            from app.database import db
            from app.models import Usuario, Processo
            db.create_all()
            
            import os
            db_path = os.path.join('dados', 'sistema.db')
            if os.path.exists(db_path):
                print(f"✅ Banco de dados criado: {db_path}")
                
                usuarios_count = Usuario.query.count()
                print(f"✅ Usuários no banco: {usuarios_count}")
            else:
                print(f"❌ Banco não foi criado em: {usuarios_count}")
        
        print("\n Sistema de Autenticação Ativo!")
        print("Acesse: http://localhost:5000")
        
        print("\n🔐 Sistema de Autenticação Ativo")
        print("📊 Acesse: http://localhost:5000")
        print("\n👤 Contas de demonstração:")
        print("   📧 admin@sistema.com / admin123")
        print("   🏢 escritorio@juridico.com / juridico2025")
        print("   👨‍⚖️ 123.456.789-00 / advogado123")
        print("\n🔒 Recursos implementados:")
        print("   ✅ Sistema de login seguro")
        print("   ✅ Gestão de processos")
        print("   ✅ Controle de prazos")
        print("   ✅ Geração de documentos")
        print("   ✅ Relatórios estatísticos")
        print("   ✅ Interface responsiva")
        print("   ✅ Logging completo")
        print("   ✅ Cache otimizado")
        print("\n" + "=" * 50)
        
        app.run(debug=True, host='0.0.0.0', port=5000)
        
    except Exception as e:
        print(f"❌ Erro ao iniciar aplicação: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()