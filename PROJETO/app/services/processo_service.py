# app/services/processo_service.py
"""
Serviço de gerenciamento de processos
"""

from typing import Tuple, Dict, Any, List
from datetime import datetime, date
import logging

from app.database import db
from app.models import Processo

logger = logging.getLogger(__name__)


class ProcessoService:
    """Serviço para operações com processos"""
    
    @staticmethod
    def criar(dados: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Cria novo processo
        
        Args:
            dados: Dicionário com dados do processo
        
        Returns:
            Tupla (sucesso, mensagem)
        """
        try:
            # Validar campos obrigatórios
            campos_obrigatorios = ['numero', 'cliente', 'advogado', 'tipo']
            for campo in campos_obrigatorios:
                if not dados.get(campo):
                    return False, f"Campo '{campo}' é obrigatório"
            
            # Verificar se processo já existe
            if Processo.query.filter_by(numero=dados['numero']).first():
                return False, f"Processo {dados['numero']} já existe"
            
            # Criar processo
            processo = Processo(
                numero=dados['numero'],
                cliente=dados['cliente'],
                advogado_nome=dados['advogado'],
                tipo_acao=dados['tipo'],
                data_intimacao=datetime.strptime(dados.get('dataIntimacao'), '%Y-%m-%d').date() if dados.get('dataIntimacao') else None,
                dias_prazo=int(dados.get('diasPrazo', 15)),
                status=dados.get('status', 'Ativo')
            )
            
            db.session.add(processo)
            db.session.commit()
            
            logger.info(f"Processo criado: {dados['numero']}")
            return True, f"Processo {dados['numero']} criado com sucesso"
            
        except Exception as e:
            logger.error(f"Erro ao criar processo: {e}")
            db.session.rollback()
            return False, f"Erro ao criar processo: {str(e)}"
    
    @staticmethod
    def listar_todos() -> List[Dict[str, Any]]:
        """Lista todos os processos"""
        try:
            processos = Processo.query.all()
            return [processo.to_dict() for processo in processos]
        except Exception as e:
            logger.error(f"Erro ao listar processos: {e}")
            return []
    
    @staticmethod
    def obter_por_numero(numero: str) -> Dict[str, Any]:
        """Obtém processo por número"""
        processo = Processo.query.filter_by(numero=numero).first()
        return processo.to_dict() if processo else None
    
    @staticmethod
    def atualizar(numero: str, dados: Dict[str, Any]) -> Tuple[bool, str]:
        """Atualiza processo"""
        try:
            processo = Processo.query.filter_by(numero=numero).first()
            
            if not processo:
                return False, f"Processo {numero} não encontrado"
            
            # Atualizar campos
            if 'cliente' in dados:
                processo.cliente = dados['cliente']
            if 'advogado' in dados:
                processo.advogado_nome = dados['advogado']
            if 'tipo' in dados:
                processo.tipo_acao = dados['tipo']
            if 'status' in dados:
                processo.status = dados['status']
            if 'dataIntimacao' in dados:
                processo.data_intimacao = datetime.strptime(dados['dataIntimacao'], '%Y-%m-%d').date()
            if 'diasPrazo' in dados:
                processo.dias_prazo = int(dados['diasPrazo'])
            
            db.session.commit()
            
            logger.info(f"Processo atualizado: {numero}")
            return True, f"Processo {numero} atualizado com sucesso"
            
        except Exception as e:
            logger.error(f"Erro ao atualizar processo: {e}")
            db.session.rollback()
            return False, f"Erro ao atualizar processo: {str(e)}"
    
    @staticmethod
    def deletar(numero: str) -> Tuple[bool, str]:
        """Deleta processo"""
        try:
            processo = Processo.query.filter_by(numero=numero).first()
            
            if not processo:
                return False, f"Processo {numero} não encontrado"
            
            db.session.delete(processo)
            db.session.commit()
            
            logger.info(f"Processo deletado: {numero}")
            return True, f"Processo {numero} deletado com sucesso"
            
        except Exception as e:
            logger.error(f"Erro ao deletar processo: {e}")
            db.session.rollback()
            return False, f"Erro ao deletar processo: {str(e)}"
    
    @staticmethod
    def calcular_prazos() -> List[Dict[str, Any]]:
        """Calcula prazos de todos os processos"""
        try:
            processos = Processo.query.all()
            return [processo.calcular_prazo() for processo in processos]
        except Exception as e:
            logger.error(f"Erro ao calcular prazos: {e}")
            return []
    
    @staticmethod
    def buscar(termo: str) -> List[Dict[str, Any]]:
        """Busca processos por termo"""
        try:
            if not termo:
                return ProcessoService.listar_todos()
            
            processos = Processo.query.filter(
                db.or_(
                    Processo.numero.ilike(f'%{termo}%'),
                    Processo.cliente.ilike(f'%{termo}%'),
                    Processo.advogado_nome.ilike(f'%{termo}%'),
                    Processo.tipo_acao.ilike(f'%{termo}%')
                )
            ).all()
            
            return [processo.to_dict() for processo in processos]
            
        except Exception as e:
            logger.error(f"Erro ao buscar processos: {e}")
            return []