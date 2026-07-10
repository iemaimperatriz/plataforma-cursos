"""
Rotas administrativas (gerenciar cursos)
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from functools import wraps
from app import db
from app.models import Curso, Aula, User, Inscricao

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


def admin_required(f):
    """Decorator para exigir acesso de administrador (mas não super admin)"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Você não tem permissão para acessar esta área.', 'error')
            return redirect(url_for('public.index'))
        # Admin pode acessar, mas super admin não
        if current_user.eh_super_admin or not current_user.eh_admin:
            flash('Você não tem permissão para acessar esta área.', 'error')
            return redirect(url_for('public.index'))
        return f(*args, **kwargs)
    return decorated_function


@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    """Dashboard principal do admin"""
    total_cursos = Curso.query.filter_by(criador_id=current_user.id).count()
    total_inscricoes = Inscricao.query.filter(
        Inscricao.curso_id.in_(
            db.session.query(Curso.id).filter_by(criador_id=current_user.id)
        )
    ).count()
    
    # Dados para gráficos
    # Cursos por categoria
    cursos_por_categoria_query = db.session.query(
        Curso.categoria,
        db.func.count(Curso.id).label('total')
    ).filter_by(criador_id=current_user.id).group_by(Curso.categoria).all()
    
    cursos_por_categoria = {
        'categorias': [item[0] for item in cursos_por_categoria_query],
        'totais': [item[1] for item in cursos_por_categoria_query]
    }
    
    # Inscritos por curso
    cursos = Curso.query.filter_by(criador_id=current_user.id).order_by(Curso.data_criacao.desc()).all()
    inscritos_por_curso = {
        'cursos': [curso.titulo[:30] for curso in cursos],  # Limitar tamanho do título
        'totais': [curso.total_inscritos for curso in cursos]
    }
    
    return render_template(
        'admin/dashboard.html',
        total_cursos=total_cursos,
        total_inscricoes=total_inscricoes,
        cursos_por_categoria=cursos_por_categoria,
        inscritos_por_curso=inscritos_por_curso
    )


@admin_bp.route('/cursos')
@login_required
@admin_required
def listar_cursos():
    """Listar todos os cursos para gerenciamento"""
    pagina = request.args.get('pagina', 1, type=int)
    
    cursos = Curso.query.filter_by(criador_id=current_user.id).order_by(Curso.data_criacao.desc()).paginate(
        page=pagina,
        per_page=10
    )
    
    return render_template('admin/listar_cursos.html', pagina_obj=cursos)


@admin_bp.route('/curso/novo', methods=['GET', 'POST'])
@login_required
@admin_required
def novo_curso():
    """Criar novo curso"""
    if request.method == 'POST':
        titulo = request.form.get('titulo', '').strip()
        descricao = request.form.get('descricao', '').strip()
        categoria = request.form.get('categoria', '').strip()
        duracao_horas = request.form.get('duracao_horas', 0, type=int)
        nivel = request.form.get('nivel', 'iniciante')
        
        # Validações
        if not titulo or not descricao or not categoria or duracao_horas <= 0:
            flash('Por favor, preencha todos os campos corretamente.', 'error')
            return redirect(url_for('admin.novo_curso'))
        
        if Curso.query.filter_by(titulo=titulo).first():
            flash('Já existe um curso com este título.', 'error')
            return redirect(url_for('admin.novo_curso'))
        
        # Criar curso
        curso = Curso(
            titulo=titulo,
            descricao=descricao,
            categoria=categoria,
            duracao_horas=duracao_horas,
            nivel=nivel,
            criador_id=current_user.id
        )
        
        db.session.add(curso)
        db.session.commit()
        
        flash('Curso criado com sucesso!', 'success')
        return redirect(url_for('admin.editar_curso', curso_id=curso.id))
    
    return render_template('admin/novo_curso.html')


@admin_bp.route('/curso/<int:curso_id>/editar', methods=['GET', 'POST'])
@login_required
@admin_required
def editar_curso(curso_id):
    """Editar curso existente"""
    curso = Curso.query.filter_by(id=curso_id, criador_id=current_user.id).first_or_404()
    
    if request.method == 'POST':
        curso.titulo = request.form.get('titulo', curso.titulo).strip()
        curso.descricao = request.form.get('descricao', curso.descricao).strip()
        curso.categoria = request.form.get('categoria', curso.categoria).strip()
        curso.duracao_horas = request.form.get('duracao_horas', curso.duracao_horas, type=int)
        curso.nivel = request.form.get('nivel', curso.nivel)
        curso.ativo = request.form.get('ativo') is not None
        
        try:
            db.session.commit()
            flash('Curso atualizado com sucesso!', 'success')
            return redirect(url_for('admin.editar_curso', curso_id=curso.id))
        except Exception as e:
            db.session.rollback()
            flash('Erro ao atualizar curso.', 'error')
    
    return render_template('admin/editar_curso.html', curso=curso)


@admin_bp.route('/curso/<int:curso_id>/aulas', methods=['GET', 'POST'])
@login_required
@admin_required
def gerenciar_aulas(curso_id):
    """Gerenciar aulas de um curso"""
    curso = Curso.query.filter_by(id=curso_id, criador_id=current_user.id).first_or_404()
    
    if request.method == 'POST':
        titulo = request.form.get('titulo', '').strip()
        descricao = request.form.get('descricao', '').strip()
        conteudo = request.form.get('conteudo', '').strip()
        video_url = request.form.get('video_url', '').strip()
        
        if not titulo or not conteudo:
            flash('Título e conteúdo são obrigatórios.', 'error')
            return redirect(url_for('admin.gerenciar_aulas', curso_id=curso_id))
        
        # Obter próxima ordem
        ultima_aula = Aula.query.filter_by(curso_id=curso_id).order_by(
            Aula.ordem.desc()
        ).first()
        proxima_ordem = (ultima_aula.ordem + 1) if ultima_aula else 1
        
        aula = Aula(
            titulo=titulo,
            descricao=descricao,
            conteudo_html=conteudo,
            video_url=video_url or None,
            ordem=proxima_ordem,
            curso_id=curso_id
        )
        
        db.session.add(aula)
        db.session.commit()
        
        flash('Aula adicionada com sucesso!', 'success')
        return redirect(url_for('admin.gerenciar_aulas', curso_id=curso_id))
    
    aulas = Aula.query.filter_by(curso_id=curso_id).order_by(Aula.ordem).all()
    
    return render_template(
        'admin/gerenciar_aulas.html',
        curso=curso,
        aulas=aulas
    )


@admin_bp.route('/aula/<int:aula_id>/editar', methods=['GET', 'POST'])
@login_required
@admin_required
def editar_aula(aula_id):
    """Editar uma aula"""
    aula = Aula.query.get_or_404(aula_id)
    
    # Validar que a aula pertence a um curso do admin
    if aula.curso.criador_id != current_user.id:
        return redirect(url_for('public.index'))
    
    if request.method == 'POST':
        aula.titulo = request.form.get('titulo', aula.titulo).strip()
        aula.descricao = request.form.get('descricao', aula.descricao).strip()
        aula.conteudo_html = request.form.get('conteudo', aula.conteudo_html).strip()
        aula.video_url = request.form.get('video_url', '').strip() or None
        
        try:
            db.session.commit()
            flash('Aula atualizada com sucesso!', 'success')
            return redirect(url_for('admin.gerenciar_aulas', curso_id=aula.curso_id))
        except Exception as e:
            db.session.rollback()
            flash('Erro ao atualizar aula.', 'error')
    
    return render_template('admin/editar_aula.html', aula=aula)


@admin_bp.route('/aula/<int:aula_id>/deletar', methods=['POST'])
@login_required
@admin_required
def deletar_aula(aula_id):
    """Deletar uma aula"""
    aula = Aula.query.get_or_404(aula_id)
    
    # Validar que a aula pertence a um curso do admin
    if aula.curso.criador_id != current_user.id:
        flash('Você não tem permissão para deletar esta aula.', 'error')
        return redirect(url_for('admin.listar_cursos'))
    
    curso_id = aula.curso_id
    
    try:
        db.session.delete(aula)
        db.session.commit()
        flash('Aula deletada com sucesso!', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Erro ao deletar aula.', 'error')
    
    return redirect(url_for('admin.gerenciar_aulas', curso_id=curso_id))


@admin_bp.route('/curso/<int:curso_id>/deletar', methods=['POST'])
@login_required
@admin_required
def deletar_curso(curso_id):
    """Deletar um curso"""
    curso = Curso.query.filter_by(id=curso_id, criador_id=current_user.id).first_or_404()
    
    try:
        db.session.delete(curso)
        db.session.commit()
        flash('Curso deletado com sucesso!', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Erro ao deletar curso.', 'error')
    
    return redirect(url_for('admin.listar_cursos'))
