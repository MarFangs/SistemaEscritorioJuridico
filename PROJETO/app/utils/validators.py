# app/utils/validators.py
"""
Validadores de dados (email, CPF, etc)
"""

import re
from typing import Tuple


def validar_email(email: str) -> bool:
    """
    Valida formato de email
    
    Args:
        email: Email a validar
    
    Returns:
        True se válido, False caso contrário
    """
    if not email or not isinstance(email, str):
        return False
    
    pattern = r'^[^\s@]+@[^\s@]+\.[^\s@]+$'
    return re.match(pattern, email) is not None


def validar_cpf(cpf: str) -> bool:
    """
    Valida CPF brasileiro
    
    Args:
        cpf: CPF a validar (formato: XXX.XXX.XXX-XX ou XXXXXXXXXXX)
    
    Returns:
        True se válido, False caso contrário
    """
    if not cpf or not isinstance(cpf, str):
        return False
    
    # Remover caracteres não dígitos
    cpf = ''.join(filter(str.isdigit, cpf))
    
    # Verificar se tem 11 dígitos
    if len(cpf) != 11:
        return False
    
    # Verificar se não é sequência repetida
    if cpf == cpf[0] * 11:
        return False
    
    # Validar primeiro dígito verificador
    soma = sum(int(cpf[i]) * (10 - i) for i in range(9))
    resto = 11 - (soma % 11)
    if resto < 2:
        resto = 0
    if resto != int(cpf[9]):
        return False
    
    # Validar segundo dígito verificador
    soma = sum(int(cpf[i]) * (11 - i) for i in range(10))
    resto = 11 - (soma % 11)
    if resto < 2:
        resto = 0
    if resto != int(cpf[10]):
        return False
    
    return True


def validar_senha(senha: str, min_length: int = 6) -> Tuple[bool, str]:
    """
    Valida força da senha
    
    Args:
        senha: Senha a validar
        min_length: Comprimento mínimo (padrão 6)
    
    Returns:
        Tupla (é_válida, mensagem_erro)
    """
    if not senha or not isinstance(senha, str):
        return False, "Senha é obrigatória"
    
    if len(senha) < min_length:
        return False, f"Senha deve ter pelo menos {min_length} caracteres"
    
    return True, "OK"


def validar_formato_usuario(usuario: str) -> Tuple[bool, str]:
    """
    Valida se o usuário é email ou CPF válido
    
    Args:
        usuario: Email ou CPF
    
    Returns:
        Tupla (é_válido, tipo) onde tipo é 'email', 'cpf' ou 'inválido'
    """
    if not usuario or not isinstance(usuario, str):
        return False, "inválido"
    
    if validar_email(usuario):
        return True, "email"
    elif validar_cpf(usuario):
        return True, "cpf"
    else:
        return False, "inválido"