# controle_andaimes/routes/auth.py
from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_user, login_required, logout_user, current_user
from models import User
from forms import LoginForm
from werkzeug.security import check_password_hash
import logging

bp = Blueprint('auth', __name__)

# Configuração de logs
logger = logging.getLogger(__name__)

@bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('andaimes.index'))
    form = LoginForm()
    if form.validate_on_submit():
        try:
            user = User.query.filter_by(username=form.username.data).first()
            if user and check_password_hash(user.password, form.password.data):
                login_user(user)
                logger.debug(f"Usuário {form.username.data} logado com sucesso.")
                return redirect(url_for('andaimes.index'))
            else:
                flash('Usuário ou senha inválidos', 'error')
                logger.warning(f"Falha no login para usuário: {form.username.data}")
        except Exception as e:
            logger.error(f"Erro no login: {str(e)}")
            flash('Erro interno. Tente novamente mais tarde.', 'error')
    return render_template('login.html', form=form)

@bp.route('/logout')
@login_required
def logout():
    try:
        username = current_user.username
        logout_user()
        logger.debug(f"Usuário {username} deslogado com sucesso.")
        return redirect(url_for('auth.login'))
    except Exception as e:
        logger.error(f"Erro no logout: {str(e)}")
        flash('Erro ao deslogar. Tente novamente.', 'error')
        return redirect(url_for('auth.login'))