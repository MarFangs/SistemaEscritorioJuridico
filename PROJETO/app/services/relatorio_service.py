# app/services/relatorio_service.py
"""
Serviço de geração de relatórios
"""

from typing import Dict, Any
from datetime import datetime, date
import logging
from sqlalchemy import extract

from app.database import db
from app.models import Processo

logger = logging.getLogger(__name__)


class RelatorioService:
    """Serviço para geração de relatórios"""
    
    @staticmethod
    def gerar_mensal(mes: int = None, ano: int = None) -> Dict[str, Any]:
        """
        Gera relatório mensal de processos
        
        Args:
            mes: Mês (1-12)
            ano: Ano (ex: 2025)
        
        Returns:
            Dicionário com estatísticas do período
        """
        try:
            if mes is None:
                mes = datetime.now().month
            if ano is None:
                ano = datetime.now().year
            
            if not (1 <= mes <= 12):
                mes = datetime.now().month
            
            processos_periodo = Processo.query.filter(
                extract('month', Processo.data_cadastro) == mes,
                extract('year', Processo.data_cadastro) == ano
            ).all()
            
            total_processos = len(processos_periodo)
            
            if total_processos == 0:
                return {
                    'periodo': str(mes).zfill(2) + '/' + str(ano),
                    'mes': mes,
                    'ano': ano,
                    'totalProcessos': 0,
                    'mensagem': 'Não há processos cadastrados em ' + str(mes).zfill(2) + '/' + str(ano),
                    'dataGeracao': datetime.now().strftime('%d/%m/%Y %H:%M:%S')
                }
            
            processos_por_advogado = {}
            for processo in processos_periodo:
                adv = processo.advogado_nome
                processos_por_advogado[adv] = processos_por_advogado.get(adv, 0) + 1
            
            processos_por_tipo = {}
            for processo in processos_periodo:
                tipo = processo.tipo_acao
                processos_por_tipo[tipo] = processos_por_tipo.get(tipo, 0) + 1
            
            processos_por_status = {}
            for processo in processos_periodo:
                status = processo.status
                processos_por_status[status] = processos_por_status.get(status, 0) + 1
            
            hoje = date.today()
            status_prazos = {
                'vencidos': 0,
                'criticos': 0,
                'atencao': 0,
                'normais': 0
            }
            
            for processo in processos_periodo:
                prazo_info = processo.calcular_prazo()
                status = prazo_info.get('statusPrazo', 'normal')
                if status == 'vencido':
                    status_prazos['vencidos'] += 1
                elif status == 'critico':
                    status_prazos['criticos'] += 1
                elif status == 'atencao':
                    status_prazos['atencao'] += 1
                elif status == 'normal':
                    status_prazos['normais'] += 1
            
            logger.info('Relatório gerado para ' + str(mes).zfill(2) + '/' + str(ano) + ': ' + str(total_processos) + ' processos')
            
            return {
                'periodo': str(mes).zfill(2) + '/' + str(ano),
                'mes': mes,
                'ano': ano,
                'totalProcessos': total_processos,
                'processosPorAdvogado': processos_por_advogado,
                'processosPorTipo': processos_por_tipo,
                'processosPorStatus': processos_por_status,
                'statusPrazos': status_prazos,
                'dataGeracao': datetime.now().strftime('%d/%m/%Y %H:%M:%S')
            }
            
        except Exception as e:
            logger.error('Erro ao gerar relatório: ' + str(e))
            return {
                'periodo': str(mes).zfill(2) + '/' + str(ano),
                'totalProcessos': 0,
                'erro': str(e),
                'dataGeracao': datetime.now().strftime('%d/%m/%Y %H:%M:%S')
            }