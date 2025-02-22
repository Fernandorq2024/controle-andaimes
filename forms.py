# controle_andaimes/forms.py
from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, DateField, SubmitField, FloatField, TextAreaField, IntegerField
from wtforms.validators import DataRequired, Optional
from datetime import datetime

class AndaimeForm(FlaskForm):
    local = StringField('Local', validators=[DataRequired()])
    status = SelectField('Status', choices=[('montado', 'Montado'), ('desmontado', 'Desmontado')], validators=[DataRequired()], default='desmontado')
    metragem_linear_total = FloatField('Metragem Linear Total (m)', validators=[Optional()])
    altura = FloatField('Altura (m)', validators=[Optional()])
    largura = FloatField('Largura (m)', validators=[Optional()])
    comprimento = FloatField('Comprimento (m)', validators=[Optional()])
    encarregado = StringField('Encarregado', validators=[Optional()])
    atividade_realizada = StringField('Atividade Realizada', validators=[Optional()])
    observacoes = TextAreaField('Observações', validators=[Optional()])
    submit = SubmitField('Salvar')

class OrdemServicoForm(FlaskForm):
    andaime_id = SelectField('Andaime', coerce=int, validators=[DataRequired()])
    data_recebimento = DateField('Data de Recebimento', format='%Y-%m-%d', validators=[DataRequired()], default=datetime.today)
    data_planejada = DateField('Data Planejada', format='%Y-%m-%d', validators=[DataRequired()])
    metragem_linear = FloatField('Metragem Linear (m)', validators=[DataRequired()])
    tempo_montagem = FloatField('Tempo de Montagem (horas)', validators=[DataRequired()])
    montadores = IntegerField('Quantidade de Montadores', validators=[Optional()])
    materiais = TextAreaField('Materiais Necessários', validators=[Optional()])
    status = SelectField('Status', choices=[('pendente', 'Pendente'), ('em andamento', 'Em Andamento'), ('concluída', 'Concluída'), ('cancelada', 'Cancelada'), ('parcial', 'Parcial'), ('emergencial', 'Emergencial')], validators=[DataRequired()], default='pendente')
    detalhes = StringField('Detalhes', validators=[Optional()])
    submit = SubmitField('Salvar')

class AcaoForm(FlaskForm):
    data_inicio = DateField('Data de Início', format='%Y-%m-%d', validators=[DataRequired()])
    hora_inicio = SelectField('Hora de Início', choices=[(f"{h:02d}:00", f"{h:02d}:00") for h in range(24)], validators=[DataRequired()])
    data_fim = DateField('Data de Fim', format='%Y-%m-%d', validators=[DataRequired()])
    hora_fim = SelectField('Hora de Fim', choices=[(f"{h:02d}:00", f"{h:02d}:00") for h in range(24)], validators=[DataRequired()])
    metragem_linear = FloatField('Metragem Linear (m)', validators=[DataRequired()])
    detalhes = StringField('Detalhes', validators=[Optional()])
    submit = SubmitField('Registrar')