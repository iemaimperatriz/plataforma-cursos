"""
Rotas para super administrador (gerenciar todos os usuários)
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from functools import wraps
from app import db
from app.models import User, Curso, Inscricao, SiteConfig

superadmin_bp = Blueprint('superadmin', __name__, url_prefix='/superadmin')


def superadmin_required(f):
    """Decorator para exigir acesso de super administrador"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.eh_super_admin:
            flash('Você não tem permissão para acessar esta área.', 'error')
            return redirect(url_for('public.index'))
        return f(*args, **kwargs)
    return decorated_function


@superadmin_bp.route('/dashboard')
@login_required
@superadmin_required
def dashboard():
    """Dashboard principal do super admin"""
    total_usuarios = User.query.count()
    total_admins = User.query.filter_by(eh_admin=True).count()
    total_cursos = Curso.query.count()
    total_inscricoes = Inscricao.query.count()
    
    # Usuários recentes
    usuarios_recentes = User.query.order_by(User.data_criacao.desc()).limit(5).all()
    
    return render_template(
        'superadmin/dashboard.html',
        total_usuarios=total_usuarios,
        total_admins=total_admins,
        total_cursos=total_cursos,
        total_inscricoes=total_inscricoes,
        usuarios_recentes=usuarios_recentes
    )


@superadmin_bp.route('/usuarios')
@login_required
@superadmin_required
def listar_usuarios():
    """Listar todos os usuários da plataforma"""
    pagina = request.args.get('pagina', 1, type=int)
    search = request.args.get('search', '', type=str)
    filtro = request.args.get('filtro', 'todos', type=str)  # todos, admins, usuarios, super_admins
    
    query = User.query
    
    # Aplicar filtro de tipo
    if filtro == 'super_admins':
        query = query.filter_by(eh_super_admin=True)
    elif filtro == 'admins':
        query = query.filter_by(eh_admin=True, eh_super_admin=False)
    elif filtro == 'usuarios':
        query = query.filter_by(eh_admin=False, eh_super_admin=False)
    
    # Aplicar busca
    if search:
        query = query.filter(
            (User.nome.ilike(f'%{search}%')) |
            (User.email.ilike(f'%{search}%'))
        )
    
    usuarios = query.order_by(User.data_criacao.desc()).paginate(
        page=pagina,
        per_page=10
    )
    
    return render_template(
        'superadmin/usuarios.html',
        pagina_obj=usuarios,
        search=search,
        filtro=filtro
    )


@superadmin_bp.route('/usuario/novo', methods=['GET', 'POST'])
@login_required
@superadmin_required
def novo_usuario():
    """Criar novo usuário"""
    if request.method == 'POST':
        nome = request.form.get('nome', '').strip()
        email = request.form.get('email', '').strip()
        senha = request.form.get('senha', '').strip()
        tipo_usuario = request.form.get('tipo_usuario', 'usuario')  # usuario, admin, super_admin
        
        # Validações
        if not nome or not email or not senha:
            flash('Por favor, preencha todos os campos.', 'error')
            return redirect(url_for('superadmin.novo_usuario'))
        
        if User.query.filter_by(email=email).first():
            flash('Este email já está cadastrado.', 'error')
            return redirect(url_for('superadmin.novo_usuario'))
        
        # Criar usuário
        usuario = User(
            nome=nome,
            email=email,
            eh_super_admin=(tipo_usuario == 'super_admin'),
            eh_admin=(tipo_usuario in ['admin', 'super_admin']),
            ativo=True
        )
        usuario.set_password(senha)
        
        db.session.add(usuario)
        db.session.commit()
        
        flash(f'Usuário criado com sucesso como {tipo_usuario}!', 'success')
        return redirect(url_for('superadmin.listar_usuarios'))
    
    return render_template('superadmin/novo_usuario.html')


@superadmin_bp.route('/usuario/<int:usuario_id>/editar', methods=['GET', 'POST'])
@login_required
@superadmin_required
def editar_usuario(usuario_id):
    """Editar usuário"""
    usuario = User.query.get_or_404(usuario_id)
    
    # Não permitir editar a si mesmo
    if usuario.id == current_user.id and request.method == 'POST':
        flash('Você não pode editar sua própria conta através desta página.', 'error')
        return redirect(url_for('superadmin.listar_usuarios'))
    
    if request.method == 'POST':
        usuario.nome = request.form.get('nome', usuario.nome).strip()
        usuario.email = request.form.get('email', usuario.email).strip()
        tipo_usuario = request.form.get('tipo_usuario', 'usuario')
        usuario.ativo = request.form.get('ativo') is not None
        
        # Atualizar tipo de usuário
        usuario.eh_super_admin = (tipo_usuario == 'super_admin')
        usuario.eh_admin = (tipo_usuario in ['admin', 'super_admin'])
        
        # Se uma nova senha foi fornecida, atualizar
        nova_senha = request.form.get('nova_senha', '').strip()
        if nova_senha:
            usuario.set_password(nova_senha)
        
        try:
            db.session.commit()
            flash('Usuário atualizado com sucesso!', 'success')
            return redirect(url_for('superadmin.listar_usuarios'))
        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao atualizar usuário: {str(e)}', 'error')
    
    # Determinar tipo de usuário para exibição
    if usuario.eh_super_admin:
        tipo_usuario = 'super_admin'
    elif usuario.eh_admin:
        tipo_usuario = 'admin'
    else:
        tipo_usuario = 'usuario'
    
    return render_template(
        'superadmin/editar_usuario.html',
        usuario=usuario,
        tipo_usuario=tipo_usuario
    )


@superadmin_bp.route('/usuario/<int:usuario_id>/deletar', methods=['POST'])
@login_required
@superadmin_required
def deletar_usuario(usuario_id):
    """Deletar usuário"""
    usuario = User.query.get_or_404(usuario_id)
    
    # Não permitir deletar a si mesmo
    if usuario.id == current_user.id:
        flash('Você não pode deletar sua própria conta.', 'error')
        return redirect(url_for('superadmin.listar_usuarios'))
    
    try:
        db.session.delete(usuario)
        db.session.commit()
        flash(f'Usuário {usuario.nome} deletado com sucesso!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Erro ao deletar usuário: {str(e)}', 'error')
    
    return redirect(url_for('superadmin.listar_usuarios'))


@superadmin_bp.route('/usuario/<int:usuario_id>/ativar', methods=['POST'])
@login_required
@superadmin_required
def ativar_usuario(usuario_id):
    """Ativar usuário"""
    usuario = User.query.get_or_404(usuario_id)
    usuario.ativo = True
    db.session.commit()
    flash(f'Usuário {usuario.nome} ativado!', 'success')
    return redirect(url_for('superadmin.listar_usuarios'))


@superadmin_bp.route('/usuario/<int:usuario_id>/desativar', methods=['POST'])
@login_required
@superadmin_required
def desativar_usuario(usuario_id):
    """Desativar usuário"""
    usuario = User.query.get_or_404(usuario_id)
    
    # Não permitir desativar a si mesmo
    if usuario.id == current_user.id:
        flash('Você não pode desativar sua própria conta.', 'error')
        return redirect(url_for('superadmin.listar_usuarios'))
    
    usuario.ativo = False
    db.session.commit()
    flash(f'Usuário {usuario.nome} desativado!', 'success')
    return redirect(url_for('superadmin.listar_usuarios'))


@superadmin_bp.route('/configuracoes/banner', methods=['GET', 'POST'])
@login_required
@superadmin_required
def editar_banner():
    """Editar configurações do banner da página inicial"""
    config = SiteConfig.query.first()
    
    if not config:
        config = SiteConfig()
        db.session.add(config)
        db.session.commit()
    
    if request.method == 'POST':
        config.banner_titulo = request.form.get('banner_titulo', '').strip()
        config.banner_subtitulo = request.form.get('banner_subtitulo', '').strip()
        config.banner_cor_primaria = request.form.get('banner_cor_primaria', '#4CAF50')
        config.banner_cor_secundaria = request.form.get('banner_cor_secundaria', '#CDDC39')
        config.banner_icone = request.form.get('banner_icone', 'fa-leaf').strip()
        config.banner_texto_botao = request.form.get('banner_texto_botao', '').strip()
        
        try:
            db.session.commit()
            flash('Configurações do banner atualizadas com sucesso!', 'success')
            return redirect(url_for('superadmin.editar_banner'))
        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao atualizar configurações: {str(e)}', 'error')
    
    return render_template('superadmin/editar_banner.html', config=config)
