# app/models.py
"""
Models do banco de dados
"""

from datetime import datetime
from app.database import db


class Usuario(db.Model):
    """Model de Usuário"""
    
    __tablename__ = 'usuarios'
    
    id = db.Column(db.Integer, primary_key=True)
    email_ou_cpf = db.Column(db.String(100), unique=True, nullable=False, index=True)
    senha_hash = db.Column(db.String(255), nullable=False)
    nome = db.Column(db.String(200), nullable=False)
    tipo = db.Column(db.String(20), nullable=False, default='advogado')  # admin, escritorio, advogado
    ativo = db.Column(db.Boolean, default=True, nullable=False)
    criado_em = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    ultimo_acesso = db.Column(db.DateTime, nullable=True)
    
    # Relacionamento com processos (1 usuário -> N processos)
    processos = db.relationship('Processo', backref='responsavel', lazy='dynamic')
    
    def __repr__(self):
        return f'<Usuario {self.email_ou_cpf}>'
    
    def to_dict(self, include_senha=False):
        """
        Converte para dicionário
        
        Args:
            include_senha: Se deve incluir hash da senha (False por padrão)
        
        Returns:
            Dicionário com dados do usuário
        """
        data = {
            'id': self.id,
            'usuario': self.email_ou_cpf,
            'email_ou_cpf': self.email_ou_cpf,
            'nome': self.nome,
            'tipo': self.tipo,
            'ativo': self.ativo,
            'criado_em': self.criado_em.strftime('%d/%m/%Y %H:%M:%S'),
            'ultimo_acesso': self.ultimo_acesso.strftime('%d/%m/%Y %H:%M:%S') if self.ultimo_acesso else None
        }
        
        if include_senha:
            data['senha'] = self.senha_hash
        
        return data


class Processo(db.Model):
    """Model de Processo Jurídico"""
    
    __tablename__ = 'processos'
    
    id = db.Column(db.Integer, primary_key=True)
    numero = db.Column(db.String(50), unique=True, nullable=False, index=True)
    cliente = db.Column(db.String(200), nullable=False)
    tipo_acao = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(50), default='Ativo', nullable=False)
    
    # Datas
    data_cadastro = db.Column(db.Date, default=datetime.utcnow, nullable=False)
    data_intimacao = db.Column(db.Date, nullable=True)
    dias_prazo = db.Column(db.Integer, default=15, nullable=False)
    
    # Relacionamento com usuário (advogado responsável)
    advogado_responsavel_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=True)
    advogado_nome = db.Column(db.String(200), nullable=False)  # Nome armazenado para histórico
    
    # Auditoria
    criado_em = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    atualizado_em = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Processo {self.numero}>'
    
    def to_dict(self):
        """Converte para dicionário"""
        return {
            'id': self.id,
            'numero': self.numero,
            'cliente': self.cliente,
            'advogado': self.advogado_nome,
            'tipo': self.tipo_acao,
            'status': self.status,
            'dataCadastro': self.data_cadastro.strftime('%Y-%m-%d'),
            'dataIntimacao': self.data_intimacao.strftime('%Y-%m-%d') if self.data_intimacao else None,
            'diasPrazo': self.dias_prazo,
            'criadoEm': self.criado_em.strftime('%d/%m/%Y %H:%M:%S'),
            'atualizadoEm': self.atualizado_em.strftime('%d/%m/%Y %H:%M:%S') if self.atualizado_em else None
        }
    
    def calcular_prazo(self):
        """
        Calcula status do prazo
        
        Returns:
            Dict com informações de prazo
        """
        from datetime import timedelta, date
        
        if not self.data_intimacao:
            return {
                'numero': self.numero,
                'cliente': self.cliente,
                'advogado': self.advogado_nome,
                'dataIntimacao': None,
                'prazoFinal': None,
                'diasRestantes': None,
                'statusPrazo': 'sem_intimacao'
            }
        
        hoje = date.today()
        prazo_final = self.data_intimacao + timedelta(days=self.dias_prazo)
        dias_restantes = (prazo_final - hoje).days
        
        if dias_restantes < 0:
            status_prazo = 'vencido'
        elif dias_restantes <= 2:
            status_prazo = 'critico'
        elif dias_restantes <= 5:
            status_prazo = 'atencao'
        else:
            status_prazo = 'normal'
        
        return {
            'numero': self.numero,
            'cliente': self.cliente,
            'advogado': self.advogado_nome,
            'dataIntimacao': self.data_intimacao.strftime('%Y-%m-%d'),
            'prazoFinal': prazo_final.strftime('%Y-%m-%d'),
            'diasRestantes': dias_restantes,
            'statusPrazo': status_prazo
        }