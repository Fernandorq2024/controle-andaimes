# controle_andaimes/forms.py
from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, FloatField, TextAreaField, DateTimeField
from wtforms.validators import DataRequired, NumberRange

class AndaimeForm(FlaskForm):
    local = StringField('Local', validators=[DataRequired()])
    status = SelectField('Status', choices=[('desmontado', 'Desmontado'), ('montado', 'Montado')], validators=[DataRequired()])
    metragem_linear_total = FloatField('Metragem Linear Total (m)', validators=[NumberRange(min=0)])
    altura = FloatField('Altura (m)', validators=[NumberRange(min=0)])
    largura = FloatField('Largura (m)', validators=[NumberRange(min=0)])
    comprimento = FloatField('Comprimento (m)', validators=[NumberRange(min=0)])
    encarregado = StringField('Encarregado')
    atividade_realizada = StringField('Atividade Realizada')
    observacoes = TextAreaField('Observações')

class OrdemServicoForm(FlaskForm):
    andaime_id = SelectField('Andaime', coerce=int, validators=[DataRequired()])
    data_recebimento = DateTimeField('Data de Recebimento', format='%Y-%m-%d %H:%M', validators=[DataRequired()])
    data_planejada = DateTimeField('Data Planejada', format='%Y-%m-%d %H:%M', validators=[DataRequired()])
    metragem_linear = FloatField('Metragem Linear (m)', validators=[NumberRange(min=0)])
    tempo_montagem = FloatField('Tempo de Montagem (horas)', validators=[NumberRange(min=0)])
    montadores = StringField('Montadores')
    materiais = TextAreaField('Materiais')
    status = SelectField('Status', choices=[('pendente', 'Pendente'), ('concluída', 'Concluída')], validators=[DataRequired()])
    detalhes = StringField('Detalhes')

class AcaoForm(FlaskForm):
    data_inicio = DateTimeField('Data de Início', format='%Y-%m-%d', validators=[DataRequired()])
    hora_inicio = StringField('Hora de Início (HH:MM)', validators=[DataRequired()])
    data_fim = DateTimeField('Data de Fim', format='%Y-%m-%d', validators=[DataRequired()])
    hora_fim = StringField('Hora de Fim (HH:MM)', validators=[DataRequired()])
    metragem_linear = FloatField('Metragem Linear (m)', validators=[NumberRange(min=0)])