# app/auth/sistema.py
"""
Sistema de autenticação
"""

from typing import Tuple, Dict, Any
from datetime import datetime
import logging

from app.utils.validators import (
    validar_email,
    validar_cpf,
    validar_senha,
    validar_formato_usuario
)
from app.utils.helpers import (
    gerar_hash_senha,
    verificar_hash_senha,
    gerar_hash_demo
)

logger = logging.getLogger(__name__)


class SistemaAutenticacao:
    """
    Sistema de autenticação para a aplicação
    
    Gerencia:
    - Criação de usuários
    - Autenticação
    - Validação de credenciais
    - Hash de senhas
    """
    
    def __init__(self):
        """Inicializa com usuários de demonstração"""
        self.usuarios = self._criar_usuarios_demo()
    
    def _criar_usuarios_demo(self) -> Dict[str, Dict[str, Any]]:
        """
        Cria usuários de demonstração
        
        Returns:
            Dicionário de usuários
        """
        return {
            'admin@sistema.com': {
                'senha': gerar_hash_demo('admin123'),
                'nome': 'Administrador do Sistema',
                'tipo': 'admin',
                'ativo': True,
                'criado_em': datetime.now().strftime('%d/%m/%Y %H:%M:%S')
            },
            'escritorio@juridico.com': {
                'senha': gerar_hash_demo('juridico2025'),
                'nome': 'Escritório Jurídico',
                'tipo': 'escritorio',
                'ativo': True,
                'criado_em': datetime.now().strftime('%d/%m/%Y %H:%M:%S')
            },
            '123.456.789-00': {
                'senha': gerar_hash_demo('advogado123'),
                'nome': 'Dr. Silva Santos',
                'tipo': 'advogado',
                'ativo': True,
                'criado_em': datetime.now().strftime('%d/%m/%Y %H:%M:%S')
            }
        }
    
    def autenticar_usuario(self, usuario: str, senha: str) -> Tuple[bool, Any]:
        """
        Autentica o usuário
        
        Args:
            usuario: Email ou CPF
            senha: Senha
        
        Returns:
            Tupla (sucesso, dados_usuario_ou_mensagem_erro)
        """
        try:
            # Validar entrada
            if not usuario or not senha:
                logger.warning("Tentativa de login com dados vazios")
                return False, "Usuário e senha são obrigatórios"
            
            usuario = usuario.strip()
            
            # Verificar se usuário existe
            if usuario not in self.usuarios:
                logger.warning(f"Tentativa de login com usuário inexistente: {usuario}")
                return False, "Usuário ou senha incorretos"
            
            dados_usuario = self.usuarios[usuario]
            
            # Verificar se usuário está ativo
            if not dados_usuario.get('ativo', False):
                logger.warning(f"Tentativa de login com usuário inativo: {usuario}")
                return False, "Usuário inativo"
            
            # Verificar senha
            if not verificar_hash_senha(senha, dados_usuario['senha']):
                logger.warning(f"Tentativa de login com senha incorreta: {usuario}")
                return False, "Usuário ou senha incorretos"
            
            # Atualizar último acesso
            dados_usuario['ultimo_acesso'] = datetime.now().strftime('%d/%m/%Y %H:%M:%S')
            
            logger.info(f"Login bem-sucedido: {usuario}")
            return True, dados_usuario
            
        except Exception as e:
            logger.error(f"Erro na autenticação: {e}")
            return False, "Erro interno na autenticação"
    
    def criar_usuario(
        self,
        usuario: str,
        senha: str,
        nome: str,
        tipo: str = 'advogado',
        ativo: bool = True
    ) -> Tuple[bool, str]:
        """
        Cria um novo usuário
        
        Args:
            usuario: Email ou CPF
            senha: Senha
            nome: Nome completo
            tipo: Tipo (admin, escritorio, advogado)
            ativo: Se está ativo
        
        Returns:
            Tupla (sucesso, mensagem)
        """
        try:
            # Validar formato do usuário
            formato_valido, tipo_usuario = validar_formato_usuario(usuario)
            if not formato_valido:
                return False, "Formato de usuário inválido (use email ou CPF válido)"
            
            # Verificar se usuário já existe
            if usuario in self.usuarios:
                return False, "Usuário já existe"
            
            # Validar senha
            senha_valida, mensagem_erro = validar_senha(senha)
            if not senha_valida:
                return False, mensagem_erro
            
            # Validar nome
            if not nome or not isinstance(nome, str) or not nome.strip():
                return False, "Nome é obrigatório"
            
            # Validar tipo
            tipos_validos = ['admin', 'escritorio', 'advogado']
            if tipo not in tipos_validos:
                return False, f"Tipo inválido. Use: {', '.join(tipos_validos)}"
            
            # Criar hash da senha
            hash_senha = gerar_hash_senha(senha)
            
            # Adicionar usuário
            self.usuarios[usuario] = {
                'senha': hash_senha,
                'nome': nome.strip(),
                'tipo': tipo,
                'ativo': ativo,
                'criado_em': datetime.now().strftime('%d/%m/%Y %H:%M:%S'),
                'ultimo_acesso': None
            }
            
            logger.info(f"Usuário criado: {usuario} ({tipo})")
            return True, f"Usuário {usuario} criado com sucesso"
            
        except Exception as e:
            logger.error(f"Erro ao criar usuário: {e}")
            return False, f"Erro ao criar usuário: {str(e)}"
    
    def obter_usuario(self, usuario: str) -> Dict[str, Any]:
        """
        Obtém dados de um usuário (sem senha)
        
        Args:
            usuario: Email ou CPF
        
        Returns:
            Dicionário com dados do usuário (sem campo 'senha')
        """
        if usuario not in self.usuarios:
            return None
        
        dados = self.usuarios[usuario].copy()
        # Remover senha por segurança
        dados.pop('senha', None)
        return dados
    
    def listar_usuarios(self) -> list:
        """
        Lista todos os usuários (sem senhas)
        
        Returns:
            Lista de dicionários com dados dos usuários
        """
        usuarios = []
        for usuario, dados in self.usuarios.items():
            dados_copia = dados.copy()
            dados_copia.pop('senha', None)
            dados_copia['usuario'] = usuario
            usuarios.append(dados_copia)
        return usuarios
    
    def atualizar_status_usuario(self, usuario: str, ativo: bool) -> Tuple[bool, str]:
        """
        Ativa ou desativa um usuário
        
        Args:
            usuario: Email ou CPF
            ativo: True para ativar, False para desativar
        
        Returns:
            Tupla (sucesso, mensagem)
        """
        if usuario not in self.usuarios:
            return False, "Usuário não encontrado"
        
        self.usuarios[usuario]['ativo'] = ativo
        status_texto = "ativado" if ativo else "desativado"
        
        logger.info(f"Usuário {status_texto}: {usuario}")
        return True, f"Usuário {status_texto} com sucesso"
    
    def deletar_usuario(self, usuario: str) -> Tuple[bool, str]:
        """
        Deleta um usuário
        
        Args:
            usuario: Email ou CPF
        
        Returns:
            Tupla (sucesso, mensagem)
        """
        if usuario not in self.usuarios:
            return False, "Usuário não encontrado"
        
        if usuario == 'admin@sistema.com':
            return False, "Não é possível deletar o usuário administrador"
        
        del self.usuarios[usuario]
        
        logger.info(f"Usuário deletado: {usuario}")
        return True, "Usuário deletado com sucesso"
    
    def alterar_senha(self, usuario: str, senha_atual: str, senha_nova: str) -> Tuple[bool, str]:
        """
        Altera a senha de um usuário
        
        Args:
            usuario: Email ou CPF
            senha_atual: Senha atual
            senha_nova: Nova senha
        
        Returns:
            Tupla (sucesso, mensagem)
        """
        if usuario not in self.usuarios:
            return False, "Usuário não encontrado"
        
        # Verificar senha atual
        if not verificar_hash_senha(senha_atual, self.usuarios[usuario]['senha']):
            return False, "Senha atual incorreta"
        
        # Validar senha nova
        senha_valida, mensagem = validar_senha(senha_nova)
        if not senha_valida:
            return False, mensagem
        
        # Verificar se é diferente
        if senha_atual == senha_nova:
            return False, "Nova senha deve ser diferente da anterior"
        
        # Atualizar senha
        self.usuarios[usuario]['senha'] = gerar_hash_senha(senha_nova)
        
        logger.info(f"Senha alterada: {usuario}")
        return True, "Senha alterada com sucesso"