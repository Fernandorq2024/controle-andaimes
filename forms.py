# controle_andaimes/forms.py
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, FloatField, DateTimeField, SelectField
from wtforms.validators import DataRequired, Length, NumberRange

class LoginForm(FlaskForm):
    username = StringField('Usuário', validators=[DataRequired(), Length(min=4, max=80)])
    password = PasswordField('Senha', validators=[DataRequired(), Length(min=6, max=120)])
    submit = SubmitField('Entrar')

class AndaimeForm(FlaskForm):
    local = StringField('Local', validators=[DataRequired(), Length(max=100)])
    obra = StringField('Obra', validators=[DataRequired(), Length(max=100)])
    status = SelectField('Status', choices=[('montado', 'Montado'), ('desmontado', 'Desmontado')], validators=[DataRequired()])
    metragem_linear_total = FloatField('Metragem Linear Total', validators=[DataRequired(), NumberRange(min=0)])
    altura = FloatField('Altura (m)', validators=[DataRequired(), NumberRange(min=0)])
    largura = FloatField('Largura (m)', validators=[DataRequired(), NumberRange(min=0)])
    comprimento = FloatField('Comprimento (m)', validators=[DataRequired(), NumberRange(min=0)])
    encarregado = StringField('Encarregado', validators=[Length(max=100)])
    atividade_realizada = StringField('Atividade Realizada', validators=[Length(max=100)])
    data_montagem = DateTimeField('Data de Montagem', format='%Y-%m-%d %H:%M:%S', validators=[DataRequired()])
    submit = SubmitField('Salvar')

class OrdemServicoForm(FlaskForm):
    data_recebimento = DateTimeField('Data de Recebimento', format='%Y-%m-%d %H:%M:%S', validators=[DataRequired()])
    data_planejada = DateTimeField('Data Planejada', format='%Y-%m-%d %H:%M:%S', validators=[DataRequired()])
    metragem_linear = FloatField('Metragem Linear', validators=[DataRequired(), NumberRange(min=0)])
    tempo_montagem = FloatField('Tempo de Montagem (horas)', validators=[DataRequired(), NumberRange(min=0)])
    montadores = StringField('Montadores', validators=[DataRequired(), Length(max=100)])
    materiais = StringField('Materiais', validators=[DataRequired(), Length(max=200)])
    status = SelectField('Status', choices=[('pendente', 'Pendente'), ('concluída', 'Concluída')], validators=[DataRequired()])
    submit = SubmitField('Salvar')

class AcaoForm(FlaskForm):
    tipo_acao = SelectField('Tipo de Ação', choices=[('montagem', 'Montagem'), ('desmontagem', 'Desmontagem')], validators=[DataRequired()])
    data_inicio = DateTimeField('Data de Início', format='%Y-%m-%d %H:%M:%S', validators=[DataRequired()])
    data_fim = DateTimeField('Data de Fim', format='%Y-%m-%d %H:%M:%S', validators=[DataRequired()])
    metragem_linear = FloatField('Metragem Linear', validators=[DataRequired(), NumberRange(min=0)])
    detalhes = StringField('Detalhes', validators=[Length(max=200)])
    submit = SubmitField('Salvar')