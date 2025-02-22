# controle_andaimes/app.py
from flask import Flask
from flask_login import LoginManager
from config import Config
from database import db, init_db
from routes import andaimes, auth
from models import User, Andaime, OrdemServico, LogAtividade, Equipe
from datetime import datetime, timedelta
import logging
import os

app = Flask(__name__, template_folder='templates', static_folder='static')
app.config.from_object(Config)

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

# Inicializa o banco de dados
init_db(app)

# Configura o Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'auth.login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Registra os blueprints
app.register_blueprint(andaimes.bp)
app.register_blueprint(auth.bp)

if __name__ == '__main__':
    # Para produção, use um servidor WSGI como Gunicorn e HTTPS
    app.run(host='0.0.0.0', port=8080, ssl_context='adhoc')  # Para teste local com SSL temporário
    # Para produção: app.run(host='0.0.0.0', port=443, ssl_context=('/path/to/cert.pem', '/path/to/key.pem'))	