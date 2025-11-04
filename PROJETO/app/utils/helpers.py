# app/utils/helpers.py
"""
Funções auxiliares (hash, formatação, etc)
"""

import hashlib
import secrets
from typing import Tuple


def gerar_hash_senha(senha: str, salt: str = None) -> str:
    """
    Gera hash seguro da senha usando PBKDF2
    
    Args:
        senha: Senha em texto plano
        salt: Salt opcional (gerado se não fornecido)
    
    Returns:
        Hash no formato: hash:salt
    """
    if salt is None:
        salt = secrets.token_hex(16)
    
    hash_obj = hashlib.pbkdf2_hmac(
        'sha256',
        senha.encode(),
        salt.encode(),
        100000  # iterations
    )
    
    return hash_obj.hex() + ':' + salt


def verificar_hash_senha(senha: str, hash_salvo: str) -> bool:
    """
    Verifica se a senha corresponde ao hash salvo
    
    Args:
        senha: Senha em texto plano
        hash_salvo: Hash salvo no formato hash:salt
    
    Returns:
        True se match, False caso contrário
    """
    try:
        hash_part, salt = hash_salvo.split(':')
        hash_calculado = hashlib.pbkdf2_hmac(
            'sha256',
            senha.encode(),
            salt.encode(),
            100000
        ).hex()
        return hash_calculado == hash_part
    except (ValueError, AttributeError):
        return False


def gerar_hash_demo(senha: str) -> str:
    """
    Gera hash para demonstração (salt fixo)
    
    IMPORTANTE: Use apenas para contas de demonstração!
    Em produção, use gerar_hash_senha()
    
    Args:
        senha: Senha
    
    Returns:
        Hash com salt fixo
    """
    salt = "demo_salt_2025"
    return gerar_hash_senha(senha, salt)