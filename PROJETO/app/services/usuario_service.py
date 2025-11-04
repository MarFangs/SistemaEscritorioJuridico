# app/services/usuario_service.py
"""
Serviço de gerenciamento de usuários
"""

from typing import Tuple, Dict, Any, List
from datetime import datetime
import logging

from app.database import db
from app.models import Usuario
from app.utils.validators import validar_formato_usuario, validar_senha
from app.utils.helpers import gerar_hash_senha, verificar_hash_senha

logger = logging.getLogger(__name__)


class UsuarioService:
    """Serviço para operações com usuários"""
    
    @staticmethod
    def autenticar(email_ou_cpf: str, senha: str) -> Tuple[bool, Any]:
        """
        Autentica usuário
        
        Args:
            email_ou_cpf: Email ou CPF
            senha: Senha em texto plano
        
        Returns:
            Tupla (sucesso, dados_usuario_ou_erro)
        """
        try:
            if not email_ou_cpf or not senha:
                return False, "Email/CPF e senha são obrigatórios"
            
            email_ou_cpf = email_ou_cpf.strip()
            
            # Buscar usuário
            usuario = Usuario.query.filter_by(email_ou_cpf=email_ou_cpf).first()
            
            if not usuario:
                logger.warning(f"Tentativa de login com usuário inexistente: {email_ou_cpf}")
                return False, "Usuário ou senha incorretos"
            
            # Verificar se está ativo
            if not usuario.ativo:
                logger.warning(f"Tentativa de login com usuário inativo: {email_ou_cpf}")
                return False, "Usuário inativo"
            
            # Verificar senha
            if not verificar_hash_senha(senha, usuario.senha_hash):
                logger.warning(f"Senha incorreta para usuário: {email_ou_cpf}")
                return False, "Usuário ou senha incorretos"
            
            # Atualizar último acesso
            usuario.ultimo_acesso = datetime.utcnow()
            db.session.commit()
            
            logger.info(f"Login bem-sucedido: {email_ou_cpf}")
            return True, usuario.to_dict()
            
        except Exception as e:
            logger.error(f"Erro na autenticação: {e}")
            db.session.rollback()
            return False, "Erro interno na autenticação"
    
    @staticmethod
    def criar(email_ou_cpf: str, senha: str, nome: str, 
              tipo: str = 'advogado', ativo: bool = True) -> Tuple[bool, str]:
        """
        Cria novo usuário
        
        Args:
            email_ou_cpf: Email ou CPF
            senha: Senha
            nome: Nome completo
            tipo: Tipo (admin, escritorio, advogado)
            ativo: Se está ativo
        
        Returns:
            Tupla (sucesso, mensagem)
        """
        try:
            # Validar formato
            formato_valido, _ = validar_formato_usuario(email_ou_cpf)
            if not formato_valido:
                return False, "Formato inválido (use email ou CPF válido)"
            
            # Verificar se já existe
            if Usuario.query.filter_by(email_ou_cpf=email_ou_cpf).first():
                return False, "Usuário já existe"
            
            # Validar senha
            senha_valida, mensagem = validar_senha(senha)
            if not senha_valida:
                return False, mensagem
            
            # Validar nome
            if not nome or not nome.strip():
                return False, "Nome é obrigatório"
            
            # Validar tipo
            tipos_validos = ['admin', 'escritorio', 'advogado']
            if tipo not in tipos_validos:
                return False, f"Tipo inválido. Use: {', '.join(tipos_validos)}"
            
            # Criar usuário
            usuario = Usuario(
                email_ou_cpf=email_ou_cpf.strip(),
                senha_hash=gerar_hash_senha(senha),
                nome=nome.strip(),
                tipo=tipo,
                ativo=ativo
            )
            
            db.session.add(usuario)
            db.session.commit()
            
            logger.info(f"Usuário criado: {email_ou_cpf} ({tipo})")
            return True, f"Usuário {email_ou_cpf} criado com sucesso"
            
        except Exception as e:
            logger.error(f"Erro ao criar usuário: {e}")
            db.session.rollback()
            return False, f"Erro ao criar usuário: {str(e)}"
    
    @staticmethod
    def listar_todos() -> List[Dict[str, Any]]:
        """
        Lista todos os usuários
        
        Returns:
            Lista de dicionários com dados dos usuários
        """
        try:
            usuarios = Usuario.query.all()
            return [usuario.to_dict() for usuario in usuarios]
        except Exception as e:
            logger.error(f"Erro ao listar usuários: {e}")
            return []
    
    @staticmethod
    def obter_por_id(usuario_id: int) -> Dict[str, Any]:
        """Obtém usuário por ID"""
        usuario = Usuario.query.get(usuario_id)
        return usuario.to_dict() if usuario else None
    
    @staticmethod
    def obter_por_email_cpf(email_ou_cpf: str) -> Dict[str, Any]:
        """Obtém usuário por email ou CPF"""
        usuario = Usuario.query.filter_by(email_ou_cpf=email_ou_cpf).first()
        return usuario.to_dict() if usuario else None
    
    @staticmethod
    def atualizar_status(email_ou_cpf: str, ativo: bool) -> Tuple[bool, str]:
        """
        Ativa/desativa usuário
        
        Args:
            email_ou_cpf: Email ou CPF
            ativo: True para ativar, False para desativar
        
        Returns:
            Tupla (sucesso, mensagem)
        """
        try:
            usuario = Usuario.query.filter_by(email_ou_cpf=email_ou_cpf).first()
            
            if not usuario:
                return False, "Usuário não encontrado"
            
            usuario.ativo = ativo
            db.session.commit()
            
            status = "ativado" if ativo else "desativado"
            logger.info(f"Usuário {status}: {email_ou_cpf}")
            return True, f"Usuário {status} com sucesso"
            
        except Exception as e:
            logger.error(f"Erro ao atualizar status: {e}")
            db.session.rollback()
            return False, f"Erro ao atualizar status: {str(e)}"
    
    @staticmethod
    def deletar(email_ou_cpf: str) -> Tuple[bool, str]:
        """
        Deleta usuário
        
        Args:
            email_ou_cpf: Email ou CPF
        
        Returns:
            Tupla (sucesso, mensagem)
        """
        try:
            if email_ou_cpf == 'admin@sistema.com':
                return False, "Não é possível deletar o usuário administrador"
            
            usuario = Usuario.query.filter_by(email_ou_cpf=email_ou_cpf).first()
            
            if not usuario:
                return False, "Usuário não encontrado"
            
            db.session.delete(usuario)
            db.session.commit()
            
            logger.info(f"Usuário deletado: {email_ou_cpf}")
            return True, "Usuário deletado com sucesso"
            
        except Exception as e:
            logger.error(f"Erro ao deletar usuário: {e}")
            db.session.rollback()
            return False, f"Erro ao deletar usuário: {str(e)}"
    
    @staticmethod
    def alterar_senha(email_ou_cpf: str, senha_atual: str, senha_nova: str) -> Tuple[bool, str]:
        """
        Altera senha do usuário
        
        Args:
            email_ou_cpf: Email ou CPF
            senha_atual: Senha atual
            senha_nova: Nova senha
        
        Returns:
            Tupla (sucesso, mensagem)
        """
        try:
            usuario = Usuario.query.filter_by(email_ou_cpf=email_ou_cpf).first()
            
            if not usuario:
                return False, "Usuário não encontrado"
            
            # Verificar senha atual
            if not verificar_hash_senha(senha_atual, usuario.senha_hash):
                return False, "Senha atual incorreta"
            
            # Validar senha nova
            senha_valida, mensagem = validar_senha(senha_nova)
            if not senha_valida:
                return False, mensagem
            
            # Verificar se é diferente
            if senha_atual == senha_nova:
                return False, "Nova senha deve ser diferente da anterior"
            
            # Atualizar
            usuario.senha_hash = gerar_hash_senha(senha_nova)
            db.session.commit()
            
            logger.info(f"Senha alterada: {email_ou_cpf}")
            return True, "Senha alterada com sucesso"
            
        except Exception as e:
            logger.error(f"Erro ao alterar senha: {e}")
            db.session.rollback()
            return False, f"Erro ao alterar senha: {str(e)}"
        
    @staticmethod
    def atualizar(email_ou_cpf: str, dados: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Atualiza dados de um usuário
        
        Args:
            email_ou_cpf: Email ou CPF do usuário
            dados: Dicionário com campos a atualizar
        
        Returns:
            Tupla (sucesso, mensagem)
        """
        try:
            usuario = Usuario.query.filter_by(email_ou_cpf=email_ou_cpf).first()
            
            if not usuario:
                return False, "Usuário não encontrado"
            
            # Atualizar nome
            if 'nome' in dados and dados['nome']:
                nome = dados['nome'].strip()
                if not nome:
                    return False, "Nome não pode estar vazio"
                usuario.nome = nome
            
            # Atualizar tipo
            if 'tipo' in dados:
                tipos_validos = ['admin', 'escritorio', 'advogado']
                if dados['tipo'] not in tipos_validos:
                    return False, f"Tipo inválido. Use: {', '.join(tipos_validos)}"
                usuario.tipo = dados['tipo']
            
            # Atualizar status ativo
            if 'ativo' in dados:
                usuario.ativo = bool(dados['ativo'])
            
            # Atualizar senha se fornecida
            if 'senha' in dados and dados['senha']:
                senha_valida, mensagem = validar_senha(dados['senha'])
                if not senha_valida:
                    return False, mensagem
                usuario.senha_hash = gerar_hash_senha(dados['senha'])
            
            db.session.commit()
            
            logger.info(f"Usuário atualizado: {email_ou_cpf}")
            return True, "Usuário atualizado com sucesso"
            
        except Exception as e:
            logger.error(f"Erro ao atualizar usuário: {e}")
            db.session.rollback()
            return False, f"Erro ao atualizar usuário: {str(e)}"