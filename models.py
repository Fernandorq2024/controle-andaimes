# controle_andaimes/models.py
from database import db
from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Andaime(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    local = db.Column(db.String(100), nullable=False)
    obra = db.Column(db.String(100), nullable=True)  # Novo campo para obra da Ternium
    status = db.Column(db.String(20), nullable=False, default='desmontado')
    metragem_linear_total = db.Column(db.Float, nullable=True)
    altura = db.Column(db.Float, nullable=True)
    largura = db.Column(db.Float, nullable=True)
    comprimento = db.Column(db.Float, nullable=True)
    encarregado = db.Column(db.String(100), nullable=True)
    atividade_realizada = db.Column(db.String(200), nullable=True)
    data_montagem = db.Column(db.DateTime, nullable=True)
    data_desmontagem = db.Column(db.DateTime, nullable=True)
    data_revalidacao = db.Column(db.DateTime, nullable=True)
    observacoes = db.Column(db.Text, nullable=True)
    ordens_servico = db.relationship('OrdemServico', backref='andaime', lazy=True)
    logs = db.relationship('LogAtividade', backref='andaime', lazy=True)

class OrdemServico(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    andaime_id = db.Column(db.Integer, db.ForeignKey('andaime.id'), nullable=False)
    data_recebimento = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    data_planejada = db.Column(db.DateTime, nullable=True)
    metragem_linear = db.Column(db.Float, nullable=True)
    tempo_montagem = db.Column(db.Float, nullable=True)
    montadores = db.Column(db.Integer, nullable=True)
    materiais = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), nullable=False, default='pendente')
    detalhes = db.Column(db.String(200), nullable=True)

class Equipe(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)

class LogAtividade(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    andaime_id = db.Column(db.Integer, db.ForeignKey('andaime.id'), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    equipe_id = db.Column(db.Integer, db.ForeignKey('equipe.id'), nullable=True)  # Relacionamento com equipe
    tipo_acao = db.Column(db.String(20), nullable=False)
    data_inicio = db.Column(db.DateTime, nullable=False)
    data_fim = db.Column(db.DateTime, nullable=True)
    metragem_linear = db.Column(db.Float, nullable=True)
    detalhes = db.Column(db.String(200), nullable=True)
    equipe = db.relationship('Equipe', backref='logs')