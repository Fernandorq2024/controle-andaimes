# controle_andaimes/app.py
from flask import Flask, render_template
from flask_login import LoginManager, UserMixin
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired
import logging
import os

# Configuração básica do app Flask
app = Flask(__name__, template_folder='templates', static_folder='static')
app.config['SECRET_KEY'] = 'your-secret-key-here'  # Substitua por uma chave segura (ex.: uma string aleatória longa)

# Configuração de logs para depuração
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Verificar se as pastas existem
if not os.path.exists(app.template_folder):
    logger.error(f"Pasta de templates não encontrada: {app.template_folder}")
else:
    logger.debug(f"Pasta de templates encontrada: {app.template_folder}")

if not os.path.exists(app.static_folder):
    os.makedirs(app.static_folder)
    logger.debug(f"Pasta static criada: {app.static_folder}")
else:
    logger.debug(f"Pasta static encontrada: {app.static_folder}")

# Configuração do Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Classe de usuário simples para simulação (sem banco de dados)
class User(UserMixin):
    def __init__(self, id):
        self.id = id

# Carregar usuário (simulação em memória)
@login_manager.user_loader
def load_user(user_id):
    if user_id == "1":  # Usuário fictício para teste
        return User(user_id)
    return None

# Formulário de login simples
class LoginForm(FlaskForm):
    username = StringField('Usuário', validators=[DataRequired()])
    password = PasswordField('Senha', validators=[DataRequired()])
    submit = SubmitField('Entrar')

# Rotas básicas para o PWA
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        if form.username.data == 'admin' and form.password.data == 'admin123':
            user = User('1')
            login_manager.login_user(user)
            return render_template('dashboard.html')
    return render_template('login.html', form=form)

@app.route('/dashboard')
def dashboard():
    if not login_manager._login_disabled and not login_manager._login_user:
        return login()
    return render_template('dashboard.html')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)