# controle_andaimes/routes/agendamentos.py
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from database import db
from models import Agendamento, Andaime, LogAtividade
from forms import AgendamentoForm
from datetime import datetime, timedelta
import logging

bp = Blueprint('agendamentos', __name__, url_prefix='/agendamentos')
logger = logging.getLogger(__name__)

@bp.route('/agendar/<int:andaime_id>', methods=['GET', 'POST'])
@login_required
def agendar(andaime_id):
    andaime = Andaime.query.get_or_404(andaime_id)
    form = AgendamentoForm()
    if request.method == 'POST':
        logger.debug(f"Dados recebidos do formulário de agendamento: {request.form}")
        if form.validate_on_submit():
            # Combinar data e hora
            data = form.data.data
            hora_str = form.hora.data  # Ex.: "14:00"
            hora, minuto = map(int, hora_str.split(':'))
            data_com_hora = datetime.combine(data, datetime.min.time()) + timedelta(hours=hora, minutes=minuto)
            agora = datetime.now()
            logger.debug(f"Data do agendamento: {data_com_hora}, Agora: {agora}")

            # Validação da sequência de ações
            if form.tipo.data == 'montagem' and andaime.status == 'montado':
                flash('Este andaime já está montado. Desmonte-o antes de montar novamente.', 'danger')
                logger.debug("Tentativa de montar andaime já montado.")
            elif form.tipo.data in ['desmontagem', 'revalidacao'] and andaime.status != 'montado':
                flash('Este andaime não está montado. Monte-o antes de desmontar ou revalidar.', 'danger')
                logger.debug(f"Tentativa de {form.tipo.data} em andaime não montado: {andaime.status}")
            elif data_com_hora < agora:
                flash('A data não pode ser no passado.', 'danger')
                logger.debug("Tentativa de agendar com data no passado.")
            elif Agendamento.query.filter_by(andaime_id=andaime_id, data=data_com_hora, tipo=form.tipo.data).first():
                flash('Já existe um agendamento para este andaime nesta data e tipo.', 'danger')
                logger.debug("Agendamento duplicado detectado.")
            else:
                # Verificar necessidade de revalidação
                if andaime.status == 'montado' and andaime.data_montagem:
                    dias_desde_montagem = (data_com_hora - andaime.data_montagem).days
                    if dias_desde_montagem >= 30 and andaime.data_revalidacao is None and form.tipo.data != 'revalidacao':
                        flash('Este andaime está montado há mais de 30 dias. Revalide-o antes de prosseguir.', 'danger')
                        logger.debug(f"Revalidação necessária após {dias_desde_montagem} dias.")
                        return redirect(url_for('andaimes.revalidar', andaime_id=andaime_id))

                try:
                    # Salvar agendamento único
                    novo_agendamento = Agendamento(
                        andaime_id=andaime_id,
                        tipo=form.tipo.data,
                        data=data_com_hora,
                        detalhes=form.detalhes.data
                    )
                    db.session.add(novo_agendamento)
                    # Atualizar status e datas conforme a ação
                    if form.tipo.data == 'montagem':
                        andaime.data_montagem = data_com_hora
                        andaime.data_desmontagem = None  # Resetar desmontagem
                        andaime.data_revalidacao = None  # Resetar revalidação
                        andaime.status = 'montado'
                        log = LogAtividade(
                            andaime_id=andaime_id,
                            usuario_id=current_user.id,
                            tipo_acao='montagem',
                            data_inicio=data_com_hora,
                            data_fim=data_com_hora + timedelta(hours=2),  # Exemplo: 2h de duração
                            detalhes=form.detalhes.data or "Montagem agendada"
                        )
                    elif form.tipo.data == 'desmontagem':
                        andaime.data_desmontagem = data_com_hora
                        andaime.status = 'desmontado'
                        log = LogAtividade(
                            andaime_id=andaime_id,
                            usuario_id=current_user.id,
                            tipo_acao='desmontagem',
                            data_inicio=data_com_hora,
                            data_fim=data_com_hora + timedelta(hours=1),  # Exemplo: 1h de duração
                            detalhes=form.detalhes.data or "Desmontagem agendada"
                        )
                    elif form.tipo.data == 'revalidacao':
                        andaime.data_revalidacao = data_com_hora
                        log = LogAtividade(
                            andaime_id=andaime_id,
                            usuario_id=current_user.id,
                            tipo_acao='revalidação',
                            data_inicio=data_com_hora,
                            data_fim=data_com_hora + timedelta(hours=1),  # Exemplo: 1h de duração
                            detalhes=form.detalhes.data or "Revalidação agendada"
                        )
                    db.session.add(log)
                    db.session.commit()
                    flash('Agendamento criado com sucesso!', 'success')
                    return redirect(url_for('andaimes.dashboard'))
                except Exception as e:
                    db.session.rollback()
                    logger.error(f"Erro ao salvar agendamento: {str(e)}")
                    flash(f"Erro ao salvar agendamento: {str(e)}", 'danger')
        else:
            logger.debug(f"Erro de validação no formulário de agendamento: {form.errors}")
            flash(f"Erro no formulário: {form.errors}", 'danger')
    
    # Sugerir data com base no status
    if andaime.status == 'montado' and andaime.data_montagem:
        data_sugerida = andaime.data_montagem + timedelta(days=31)  # 31º dia para revalidação
    else:
        data_sugerida = datetime.now()
    form.data.data = data_sugerida.date()
    form.hora.data = data_sugerida.strftime('%H:00')
    return render_template('agendar.html', form=form, andaime=andaime, data_sugerida=data_sugerida)

@bp.route('/')
@login_required
def listar():
    agendamentos = Agendamento.query.all()
    logger.debug(f"Listados {len(agendamentos)} agendamentos.")
    return render_template('agendamentos.html', agendamentos=agendamentos)