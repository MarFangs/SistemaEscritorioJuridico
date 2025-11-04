# app/utils/logger.py
"""
Sistema centralizado de logging
"""

import logging
import logging.handlers
import os


def setup_logging(log_file, log_level='INFO'):
    """
    Configurar sistema de logging
    
    Args:
        log_file: Arquivo de log
        log_level: Nível de logging (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    """
    
    # Converter string para nível
    level = getattr(logging, log_level.upper(), logging.INFO)
    
    # Formato detalhado
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%d/%m/%Y %H:%M:%S'
    )
    
    # Logger raiz
    root_logger = logging.getLogger()
    root_logger.setLevel(level)
    
    # Handler para arquivo
    file_handler = logging.handlers.RotatingFileHandler(
        log_file,
        maxBytes=10485760,  # 10MB
        backupCount=5,
        encoding='utf-8'
    )
    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)
    root_logger.addHandler(file_handler)
    
    # Handler para console
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)


def get_logger(name):
    """
    Obter logger com nome específico
    
    Args:
        name: Nome do logger (geralmente __name__)
    
    Returns:
        Logger instance
    """
    return logging.getLogger(name)