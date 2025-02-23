# controle_andaimes/app.py
from flask import Flask, render_template, request
from flask_login import LoginManager
from config import Config
from database import db, init_db
from routes import andaimes, auth
from models import User, Andaime, OrdemServico, LogAtividade, Equipe
from datetime import datetime, timedelta
from sqlalchemy.sql import text  # Para consultas SQL textuais
import logging
import os
import sys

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
try:
    init_db(app)
except Exception as e:
    logger.error(f"Erro ao inicializar o banco de dados: {str(e)}")
    sys.exit(1)  # Sai com erro se o banco falhar

# Configura o Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'auth.login'

@login_manager.user_loader
def load_user(user_id):
    try:
        return User.query.get(int(user_id))
    except Exception as e:
        logger.error(f"Erro ao carregar usuário: {str(e)}")
        return None

# Registra os blueprints
app.register_blueprint(andaimes.bp)
app.register_blueprint(auth.bp)

# Teste básico de conexão com o banco remoto
with app.app_context():
    try:
        db.session.execute(text('SELECT 1'))
        logger.debug("Conexão com o banco de dados remoto bem-sucedida.")
    except Exception as e:
        logger.error(f"Erro ao conectar ao banco remoto: {str(e)}")
        raise

# Dados de exemplo para apresentação (comente ou remova se o banco remoto já contém dados)
with app.app_context():
    try:
        if User.query.count() == 0:
            usuario_exemplo = User(username="admin", is_admin=True)
            usuario_exemplo.set_password("admin123")
            db.session.add(usuario_exemplo)
            db.session.commit()
            logger.debug("Usuário exemplo 'admin' criado como administrador.")

        if Andaime.query.count() == 0:
            exemplos_andaimes = [
                Andaime(
                    local="Prédio A",
                    obra="Linha de Produção 1 - Ternium",
                    status="montado",
                    metragem_linear_total=20.0,
                    altura=5.0,
                    largura=2.0,
                    comprimento=10.0,
                    encarregado="João Silva",
                    atividade_realizada="Pintura",
                    data_montagem=datetime.now() - timedelta(days=35)
                ),
                Andaime(
                    local="Obra B",
                    obra="Linha de Produção 2 - Ternium",
                    status="desmontado",
                    metragem_linear_total=12.0,
                    altura=4.0,
                    largura=1.5,
                    comprimento=8.0,
                    encarregado="Maria Souza",
                    atividade_realizada="Construção"
                ),
            ]
            db.session.add_all(exemplos_andaimes)
            db.session.commit()

            exemplos_os = [
                OrdemServico(
                    andaime_id=1,
                    data_recebimento=datetime.now() - timedelta(days=7),
                    data_planejada=datetime.now() - timedelta(days=5),
                    metragem_linear=20.0,
                    tempo_montagem=4.0,
                    montadores=2,
                    materiais="Tubos, plataformas",
                    status="concluída"
                ),
                OrdemServico(
                    andaime_id=2,
                    data_recebimento=datetime.now() - timedelta(days=7),
                    data_planejada=datetime.now() + timedelta(days=1),
                    metragem_linear=12.0,
                    tempo_montagem=3.0,
                    montadores=2,
                    materiais="Tubos, bases",
                    status="pendente"
                ),
            ]
            db.session.add_all(exemplos_os)
            db.session.commit()

            logs = [
                LogAtividade(
                    andaime_id=1,
                    usuario_id=1,
                    tipo_acao="montagem",
                    data_inicio=datetime.now() - timedelta(days=45),
                    data_fim=datetime.now() - timedelta(days=45, hours=2),
                    metragem_linear=20.0,
                    detalhes="Primeira montagem"
                ),
                LogAtividade(
                    andaime_id=1,
                    usuario_id=1,
                    tipo_acao="desmontagem",
                    data_inicio=datetime.now() - timedelta(days=35),
                    data_fim=datetime.now() - timedelta(days=35, hours=1),
                    metragem_linear=20.0,
                    detalhes="Primeira desmontagem"
                ),
                LogAtividade(
                    andaime_id=1,
                    usuario_id=1,
                    tipo_acao="montagem",
                    data_inicio=datetime.now() - timedelta(days=35, hours=2),
                    data_fim=datetime.now() - timedelta(days=35, hours=1),
                    metragem_linear=20.0,
                    detalhes="Montagem atual"
                ),
                LogAtividade(
                    andaime_id=2,
                    usuario_id=1,
                    tipo_acao="montagem",
                    data_inicio=datetime.now() - timedelta(days=50),
                    data_fim=datetime.now() - timedelta(days=50, hours=2),
                    metragem_linear=12.0,
                    detalhes="Montagem antiga"
                ),
                LogAtividade(
                    andaime_id=2,
                    usuario_id=1,
                    tipo_acao="desmontagem",
                    data_inicio=datetime.now() - timedelta(days=40),
                    data_fim=datetime.now() - timedelta(days=40, hours=1),
                    metragem_linear=12.0,
                    detalhes="Desmontagem antiga"
                ),
            ]
            db.session.add_all(logs)
            db.session.commit()
            logger.debug("Dados de exemplo inseridos com sucesso: andaimes, OS e logs.")
    except Exception as e:
        logger.error(f"Erro ao inserir dados de exemplo: {str(e)}")
        raise

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)