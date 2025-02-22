# controle_andaimes/routes/andaimes.py
from flask import Blueprint, render_template, request, redirect, url_for, flash, Response
from flask_login import login_required, current_user
from database import db
from models import Andaime, OrdemServico, LogAtividade
from forms import AndaimeForm, OrdemServicoForm, AcaoForm
from datetime import datetime, timedelta
import logging
import csv
from io import StringIO

bp = Blueprint('andaimes', __name__)
logger = logging.getLogger(__name__)

@bp.route('/', methods=['GET', 'POST'])
@login_required
def dashboard():
    filtro_local = request.args.get('filtro_local', '').strip()
    filtro_status = request.args.get('filtro_status', 'todos')
    
    query = Andaime.query
    if filtro_local:
        query = query.filter(Andaime.local.ilike(f'%{filtro_local}%'))
    if filtro_status != 'todos':
        query = query.filter(Andaime.status == filtro_status)
    
    andaimes = query.all()
    ordens = OrdemServico.query.filter(OrdemServico.data_planejada >= datetime.now()).order_by(OrdemServico.data_planejada).all()
    logs = LogAtividade.query.all()
    
    total_montados = len([a for a in andaimes if a.status == 'montado'])
    total_desmontados = len([a for a in andaimes if a.status == 'desmontado'])
    
    dias_semana = ['Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb', 'Dom']
    ordens_por_dia = {}
    now = datetime.now()
    for i, dia in enumerate(dias_semana):
        data_inicio = (now + timedelta(days=i)).replace(hour=0, minute=0, second=0, microsecond=0)
        data_fim = data_inicio + timedelta(days=1)
        ordens_dia = [o for o in ordens if data_inicio <= o.data_planejada < data_fim]
        ordens_por_dia[dia] = {
            'data': data_inicio.strftime('%d/%m'),
            'ordens': ordens_dia
        }
    
    metragem_por_dia = {}
    for dia, offset in zip(dias_semana, range(-6, 1)):
        data_inicio = (now + timedelta(days=offset)).replace(hour=0, minute=0, second=0, microsecond=0)
        data_fim = data_inicio + timedelta(days=1)
        metragem = sum(log.metragem_linear or 0 for log in logs 
                      if log.tipo_acao == 'montagem' and data_inicio <= log.data_inicio < data_fim)
        metragem_por_dia[dia] = metragem
    
    andaimes_com_revalidacao = []
    for andaime in andaimes:
        base_data = andaime.data_montagem if andaime.data_montagem else datetime.now()
        proxima_revalidacao = base_data + timedelta(days=30) if andaime.status == 'montado' else None
        dias_restantes = (proxima_revalidacao - datetime.now()).days if proxima_revalidacao else None
        precisa_revalidar = andaime.status == 'montado' and dias_restantes is not None and dias_restantes <= 0
        
        ultima_montagem = LogAtividade.query.filter_by(andaime_id=andaime.id, tipo_acao='montagem')\
            .order_by(LogAtividade.data_inicio.desc()).first()
        ultima_desmontagem = LogAtividade.query.filter_by(andaime_id=andaime.id, tipo_acao='desmontagem')\
            .order_by(LogAtividade.data_inicio.desc()).first()
        ultima_revalidacao = LogAtividade.query.filter_by(andaime_id=andaime.id, tipo_acao='revalidação')\
            .order_by(LogAtividade.data_inicio.desc()).first()
        
        andaimes_com_revalidacao.append({
            'andaime': andaime,
            'proxima_revalidacao': proxima_revalidacao.strftime('%d/%m/%Y') if proxima_revalidacao else '-',
            'dias_restantes': dias_restantes,
            'precisa_revalidar': precisa_revalidar,
            'ultima_montagem': ultima_montagem.data_inicio.strftime('%d/%m/%Y %H:%M') if ultima_montagem else '-',
            'ultima_desmontagem': ultima_desmontagem.data_inicio.strftime('%d/%m/%Y %H:%M') if ultima_desmontagem else '-',
            'ultima_revalidacao': ultima_revalidacao.data_inicio.strftime('%d/%m/%Y %H:%M') if ultima_revalidacao else '-'
        })
    revalidacoes_pendentes = len([item for item in andaimes_com_revalidacao if item['precisa_revalidar']])
    
    logger.debug(f"Carregados {len(andaimes)} andaimes e {len(ordens)} ordens.")
    return render_template('dashboard.html', andaimes=andaimes_com_revalidacao, ordens=ordens, logs=logs, now=datetime.now(), 
                          filtro_local=filtro_local, filtro_status=filtro_status, total_montados=total_montados, 
                          total_desmontados=total_desmontados, revalidacoes_pendentes=revalidacoes_pendentes, 
                          ordens_por_dia=ordens_por_dia, metragem_por_dia=metragem_por_dia)

@bp.route('/cadastro_andaime', methods=['GET', 'POST'])
@login_required
def cadastro_andaime():
    form = AndaimeForm()
    if request.method == 'POST':
        if form.validate_on_submit():
            novo_andaime = Andaime(
                local=form.local.data,
                status=form.status.data,
                metragem_linear_total=form.metragem_linear_total.data,
                altura=form.altura.data,
                largura=form.largura.data,
                comprimento=form.comprimento.data,
                encarregado=form.encarregado.data,
                atividade_realizada=form.atividade_realizada.data,
                observacoes=form.observacoes.data
            )
            try:
                db.session.add(novo_andaime)
                db.session.flush()
                log = LogAtividade(
                    andaime_id=novo_andaime.id,
                    usuario_id=current_user.id,
                    tipo_acao='criação',
                    data_inicio=datetime.now(),
                    detalhes=f"Andaime criado por {current_user.username}"
                )
                db.session.add(log)
                db.session.commit()
                logger.debug(f"Andaime salvo: ID={novo_andaime.id}, Local={novo_andaime.local}")
                flash('Andaime cadastrado com sucesso!', 'success')
                return redirect(url_for('andaimes.dashboard'))
            except Exception as e:
                db.session.rollback()
                logger.error(f"Erro ao salvar andaime: {str(e)}")
                flash(f"Erro ao salvar andaime: {str(e)}", 'danger')
        else:
            flash(f"Erro no formulário: {form.errors}", 'danger')
    return render_template('cadastro_andaime.html', form=form)

@bp.route('/cadastro_os', methods=['GET', 'POST'])
@login_required
def cadastro_os():
    form = OrdemServicoForm()
    form.andaime_id.choices = [(a.id, a.local) for a in Andaime.query.all()]
    if request.method == 'POST':
        if form.validate_on_submit():
            nova_os = OrdemServico(
                andaime_id=form.andaime_id.data,
                data_recebimento=form.data_recebimento.data,
                data_planejada=form.data_planejada.data,
                metragem_linear=form.metragem_linear.data,
                tempo_montagem=form.tempo_montagem.data,
                montadores=form.montadores.data,
                materiais=form.materiais.data,
                status=form.status.data,
                detalhes=form.detalhes.data
            )
            try:
                db.session.add(nova_os)
                db.session.flush()
                log = LogAtividade(
                    andaime_id=nova_os.andaime_id,
                    usuario_id=current_user.id,
                    tipo_acao='criação_os',
                    data_inicio=datetime.now(),
                    detalhes=f"OS criada por {current_user.username} para andaime ID {nova_os.andaime_id}"
                )
                db.session.add(log)
                db.session.commit()
                if form.status.data == 'concluída':
                    andaime = Andaime.query.get(form.andaime_id.data)
                    andaime.status = 'montado'
                    andaime.data_montagem = form.data_planejada.data
                    log_montagem = LogAtividade(
                        andaime_id=andaime.id,
                        usuario_id=current_user.id,
                        tipo_acao='montagem',
                        data_inicio=form.data_planejada.data,
                        data_fim=form.data_planejada.data + timedelta(hours=form.tempo_montagem.data),
                        metragem_linear=form.metragem_linear.data,
                        detalhes="Montagem concluída via OS"
                    )
                    db.session.add(log_montagem)
                    db.session.commit()
                logger.debug(f"OS salva: ID={nova_os.id}, Andaime ID={nova_os.andaime_id}")
                flash('Ordem de Serviço cadastrada com sucesso!', 'success')
                return redirect(url_for('andaimes.dashboard'))
            except Exception as e:
                db.session.rollback()
                logger.error(f"Erro ao salvar OS: {str(e)}")
                flash(f"Erro ao salvar OS: {str(e)}", 'danger')
        else:
            flash(f"Erro no formulário: {form.errors}", 'danger')
    return render_template('cadastro_os.html', form=form)

@bp.route('/editar/<int:andaime_id>', methods=['GET', 'POST'])
@login_required
def editar(andaime_id):
    andaime = Andaime.query.get_or_404(andaime_id)
    form = AndaimeForm(obj=andaime)
    if request.method == 'POST':
        if form.validate_on_submit():
            andaime.local = form.local.data
            andaime.metragem_linear_total = form.metragem_linear_total.data
            andaime.altura = form.altura.data
            andaime.largura = form.largura.data
            andaime.comprimento = form.comprimento.data
            andaime.encarregado = form.encarregado.data
            andaime.atividade_realizada = form.atividade_realizada.data
            andaime.observacoes = form.observacoes.data
            try:
                log = LogAtividade(
                    andaime_id=andaime.id,
                    usuario_id=current_user.id,
                    tipo_acao='edição',
                    data_inicio=datetime.now(),
                    detalhes=f"Andaime editado por {current_user.username}"
                )
                db.session.add(log)
                db.session.commit()
                logger.debug(f"Andaime editado: ID={andaime.id}, Local={andaime.local}")
                flash('Andaime atualizado com sucesso!', 'success')
                return redirect(url_for('andaimes.dashboard'))
            except Exception as e:
                db.session.rollback()
                logger.error(f"Erro ao editar andaime: {str(e)}")
                flash(f"Erro ao editar andaime: {str(e)}", 'danger')
        else:
            flash(f"Erro no formulário: {form.errors}", 'danger')
    return render_template('editar.html', form=form, andaime=andaime)

@bp.route('/desmontar/<int:andaime_id>', methods=['GET', 'POST'])
@login_required
def desmontar(andaime_id):
    andaime = Andaime.query.get_or_404(andaime_id)
    form = AcaoForm()
    if andaime.status != 'montado':
        flash('Este andaime não está montado.', 'danger')
        return redirect(url_for('andaimes.dashboard'))
    
    if andaime.data_montagem:
        dias_desde_montagem = (datetime.now() - andaime.data_montagem).days
        if dias_desde_montagem >= 30 and andaime.data_revalidacao is None:
            flash('Este andaime está montado há mais de 30 dias. Revalide-o antes de desmontar.', 'danger')
            return redirect(url_for('andaimes.revalidar', andaime_id=andaime_id))

    if request.method == 'POST':
        if form.validate_on_submit():
            data_inicio = form.data_inicio.data
            hora_inicio_str = form.hora_inicio.data
            data_fim = form.data_fim.data
            hora_fim_str = form.hora_fim.data
            
            hora_inicio = datetime.combine(data_inicio, datetime.min.time()) + timedelta(hours=int(hora_inicio_str.split(':')[0]))
            hora_fim = datetime.combine(data_fim, datetime.min.time()) + timedelta(hours=int(hora_fim_str.split(':')[0]))
            
            try:
                andaime.data_desmontagem = hora_fim
                andaime.status = 'desmontado'
                log = LogAtividade(
                    andaime_id=andaime.id,
                    usuario_id=current_user.id,
                    tipo_acao='desmontagem',
                    data_inicio=hora_inicio,
                    data_fim=hora_fim,
                    metragem_linear=form.metragem_linear.data,
                    detalhes=f"Desmontagem registrada por {current_user.username}"
                )
                db.session.add(log)
                db.session.commit()
                flash('Desmontagem registrada com sucesso!', 'success')
                return redirect(url_for('andaimes.dashboard'))
            except Exception as e:
                db.session.rollback()
                logger.error(f"Erro ao registrar desmontagem: {str(e)}")
                flash(f"Erro ao registrar desmontagem: {str(e)}", 'danger')
        else:
            flash(f"Erro no formulário: {form.errors}", 'danger')
    return render_template('acao.html', form=form, andaime=andaime, acao='Desmontagem')

@bp.route('/revalidar/<int:andaime_id>', methods=['GET', 'POST'])
@login_required
def revalidar(andaime_id):
    andaime = Andaime.query.get_or_404(andaime_id)
    form = AcaoForm()
    if andaime.status != 'montado':
        flash('Este andaime não está montado.', 'danger')
        return redirect(url_for('andaimes.dashboard'))

    if request.method == 'POST':
        if form.validate_on_submit():
            data_inicio = form.data_inicio.data
            hora_inicio_str = form.hora_inicio.data
            data_fim = form.data_fim.data
            hora_fim_str = form.hora_fim.data
            
            hora_inicio = datetime.combine(data_inicio, datetime.min.time()) + timedelta(hours=int(hora_inicio_str.split(':')[0]))
            hora_fim = datetime.combine(data_fim, datetime.min.time()) + timedelta(hours=int(hora_fim_str.split(':')[0]))
            
            try:
                andaime.data_revalidacao = hora_fim
                log = LogAtividade(
                    andaime_id=andaime.id,
                    usuario_id=current_user.id,
                    tipo_acao='revalidação',
                    data_inicio=hora_inicio,
                    data_fim=hora_fim,
                    metragem_linear=form.metragem_linear.data,
                    detalhes=f"Revalidação registrada por {current_user.username}"
                )
                db.session.add(log)
                db.session.commit()
                flash('Revalidação registrada com sucesso!', 'success')
                return redirect(url_for('andaimes.dashboard'))
            except Exception as e:
                db.session.rollback()
                logger.error(f"Erro ao registrar revalidação: {str(e)}")
                flash(f"Erro ao registrar revalidação: {str(e)}", 'danger')
        else:
            flash(f"Erro no formulário: {form.errors}", 'danger')
    return render_template('acao.html', form=form, andaime=andaime, acao='Revalidação')

@bp.route('/historico/<int:andaime_id>')
@login_required
def historico(andaime_id):
    andaime = Andaime.query.get_or_404(andaime_id)
    logs = LogAtividade.query.filter_by(andaime_id=andaime_id).order_by(LogAtividade.data_inicio.desc()).all()
    logger.debug(f"Histórico carregado para andaime ID={andaime_id}: {len(logs)} logs.")
    return render_template('historico.html', andaime=andaime, logs=logs)

@bp.route('/excluir_andaime/<int:andaime_id>', methods=['POST'])
@login_required
def excluir_andaime(andaime_id):
    if not current_user.is_admin:
        flash('Apenas administradores podem excluir andaimes.', 'danger')
        return redirect(url_for('andaimes.dashboard'))
    
    andaime = Andaime.query.get_or_404(andaime_id)
    try:
        LogAtividade.query.filter_by(andaime_id=andaime_id).delete()
        OrdemServico.query.filter_by(andaime_id=andaime_id).delete()
        log = LogAtividade(
            andaime_id=andaime_id,
            usuario_id=current_user.id,
            tipo_acao='exclusão',
            data_inicio=datetime.now(),
            detalhes=f"Andaime excluído por {current_user.username}"
        )
        db.session.add(log)
        db.session.delete(andaime)
        db.session.commit()
        logger.debug(f"Andaime excluído: ID={andaime_id}")
        flash('Andaime excluído com sucesso!', 'success')
        return redirect(url_for('andaimes.dashboard'))
    except Exception as e:
        db.session.rollback()
        logger.error(f"Erro ao excluir andaime: {str(e)}")
        flash(f"Erro ao excluir andaime: {str(e)}", 'danger')
        return redirect(url_for('andaimes.dashboard'))

@bp.route('/excluir_os/<int:os_id>', methods=['POST'])
@login_required
def excluir_os(os_id):
    if not current_user.is_admin:
        flash('Apenas administradores podem excluir ordens de serviço.', 'danger')
        return redirect(url_for('andaimes.dashboard'))
    
    os = OrdemServico.query.get_or_404(os_id)
    try:
        log = LogAtividade(
            andaime_id=os.andaime_id,
            usuario_id=current_user.id,
            tipo_acao='exclusão_os',
            data_inicio=datetime.now(),
            detalhes=f"OS excluída por {current_user.username}"
        )
        db.session.add(log)
        db.session.delete(os)
        db.session.commit()
        logger.debug(f"Ordem de Serviço excluída: ID={os_id}")
        flash('Ordem de Serviço excluída com sucesso!', 'success')
        return redirect(url_for('andaimes.dashboard'))
    except Exception as e:
        db.session.rollback()
        logger.error(f"Erro ao excluir OS: {str(e)}")
        flash(f"Erro ao excluir OS: {str(e)}", 'danger')
        return redirect(url_for('andaimes.dashboard'))

@bp.route('/exportar_csv')
@login_required
def exportar_csv():
    andaimes = Andaime.query.all()
    output = StringIO()
    writer = csv.writer(output)
    
    writer.writerow(['ID', 'Local', 'Metragem Linear Total', 'Altura', 'Largura', 'Comprimento', 'Encarregado', 'Atividade', 'Data Montagem', 'Data Desmontagem', 'Data Revalidação', 'Status', 'Próxima Revalidação'])
    for andaime in andaimes:
        base_data = andaime.data_montagem if andaime.data_montagem else datetime.now()
        proxima_revalidacao = base_data + timedelta(days=30)
        writer.writerow([
            andaime.id,
            andaime.local,
            andaime.metragem_linear_total or '-',
            andaime.altura or '-',
            andaime.largura or '-',
            andaime.comprimento or '-',
            andaime.encarregado or '-',
            andaime.atividade_realizada or '-',
            andaime.data_montagem.strftime('%d/%m/%Y %H:%M') if andaime.data_montagem else '-',
            andaime.data_desmontagem.strftime('%d/%m/%Y %H:%M') if andaime.data_desmontagem else '-',
            andaime.data_revalidacao.strftime('%d/%m/%Y %H:%M') if andaime.data_revalidacao else '-',
            andaime.status.capitalize(),
            proxima_revalidacao.strftime('%d/%m/%Y')
        ])
    
    output.seek(0)
    return Response(output, mimetype='text/csv', headers={"Content-Disposition": "attachment;filename=andaimes.csv"})

@bp.route('/relatorios')
@login_required
def relatorios():
    from sqlalchemy import func
    # Tempo médio de montagem por obra
    tempo_medio_por_obra = db.session.query(
        Andaime.obra,
        func.avg(LogAtividade.data_fim - LogAtividade.data_inicio).label('tempo_medio')
    ).join(LogAtividade, Andaime.id == LogAtividade.andaime_id)\
     .filter(LogAtividade.tipo_acao == 'montagem', LogAtividade.data_fim != None)\
     .group_by(Andaime.obra).all()
    
    # Andaimes ativos por equipe
    andaimes_ativos_por_equipe = db.session.query(
        Equipe.nome,
        func.count(Andaime.id).label('ativos')
    ).join(LogAtividade, Equipe.id == LogAtividade.equipe_id)\
     .join(Andaime, LogAtividade.andaime_id == Andaime.id)\
     .filter(Andaime.status == 'montado')\
     .group_by(Equipe.nome).all()
    
    return render_template('relatorios.html', 
                          tempo_medio_por_obra=tempo_medio_por_obra,
                          andaimes_ativos_por_equipe=andaimes_ativos_por_equipe)