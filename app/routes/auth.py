"""
Rotas de autenticação (registro e login)
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import User

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


@auth_bp.route('/registro', methods=['GET', 'POST'])
def registro():
    """Página de registro de novo usuário"""
    if current_user.is_authenticated:
        if current_user.eh_super_admin:
            return redirect(url_for('superadmin.listar_usuarios'))
        elif current_user.eh_admin:
            return redirect(url_for('admin.dashboard'))
        else:
            return redirect(url_for('public.index'))
    
    if request.method == 'POST':
        nome = request.form.get('nome', '').strip()
        email = request.form.get('email', '').strip().lower()
        senha = request.form.get('senha', '')
        confirmar_senha = request.form.get('confirmar_senha', '')
        
        # Validações
        if not nome or not email or not senha:
            flash('Por favor, preencha todos os campos.', 'error')
            return redirect(url_for('auth.registro'))
        
        if len(senha) < 6:
            flash('A senha deve ter no mínimo 6 caracteres.', 'error')
            return redirect(url_for('auth.registro'))
        
        if senha != confirmar_senha:
            flash('As senhas não coincidem.', 'error')
            return redirect(url_for('auth.registro'))
        
        if User.query.filter_by(email=email).first():
            flash('Este email já está cadastrado.', 'error')
            return redirect(url_for('auth.registro'))
        
        # Criar novo usuário
        usuario = User(nome=nome, email=email)
        usuario.set_password(senha)
        
        db.session.add(usuario)
        db.session.commit()
        
        flash('Conta criada com sucesso! Faça login para continuar.', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('auth/registro.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Página de login"""
    if current_user.is_authenticated:
        if current_user.eh_super_admin:
            return redirect(url_for('superadmin.listar_usuarios'))
        elif current_user.eh_admin:
            return redirect(url_for('admin.dashboard'))
        else:
            return redirect(url_for('public.index'))
    
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        senha = request.form.get('senha', '')
        lembrar = request.form.get('lembrar') is not None
        
        if not email or not senha:
            flash('Por favor, preencha email e senha.', 'error')
            return redirect(url_for('auth.login'))
        
        usuario = User.query.filter_by(email=email).first()
        
        if usuario and usuario.check_password(senha) and usuario.ativo:
            login_user(usuario, remember=lembrar)
            
            # Redirecionar para o painel apropriado baseado no tipo de usuário
            if usuario.eh_super_admin:
                return redirect(url_for('superadmin.listar_usuarios'))
            elif usuario.eh_admin:
                return redirect(url_for('admin.dashboard'))
            else:
                proxima_pagina = request.args.get('next')
                if proxima_pagina and proxima_pagina.startswith('/'):
                    return redirect(proxima_pagina)
                return redirect(url_for('public.index'))
        else:
            flash('Email ou senha incorretos.', 'error')
    
    return render_template('auth/login.html')


@auth_bp.route('/logout')
@login_required
def logout():
    """Fazer logout"""
    logout_user()
    return redirect(url_for('public.index'))
