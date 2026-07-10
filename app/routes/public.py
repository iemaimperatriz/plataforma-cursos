"""
Rotas públicas (página inicial, listagem de cursos, detalhes)
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, send_file
from flask_login import login_required, current_user
from functools import wraps
from app import db
from app.models import Curso, Inscricao, Aula, AulaCompleta, Certificado, SiteConfig
from app.utils.certificate_generator import criar_certificado_usuario
from datetime import datetime

public_bp = Blueprint('public', __name__)


def user_required(f):
    """Decorator para exigir acesso de usuário comum (não admin, não super admin)"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Você precisa estar logado para acessar esta página.', 'error')
            return redirect(url_for('auth.login'))
        if current_user.eh_admin or current_user.eh_super_admin:
            flash('Você não tem permissão para acessar esta área.', 'error')
            return redirect(url_for('public.index'))
        return f(*args, **kwargs)
    return decorated_function


@public_bp.route('/')
def index():
    """Página inicial com lista de cursos"""
    pagina = request.args.get('pagina', 1, type=int)
    categoria = request.args.get('categoria', '', type=str)
    busca = request.args.get('busca', '', type=str)
    
    query = Curso.query.filter_by(ativo=True)
    
    # Filtrar por categoria
    if categoria:
        query = query.filter_by(categoria=categoria)
    
    # Buscar por título ou descrição
    if busca:
        busca_term = f'%{busca}%'
        query = query.filter(
            (Curso.titulo.ilike(busca_term)) | 
            (Curso.descricao.ilike(busca_term))
        )
    
    # Ordenar por mais recentes
    query = query.order_by(Curso.data_criacao.desc())
    
    # Paginação
    pagina_obj = query.paginate(page=pagina, per_page=12)
    
    # Obter todas as categorias para o filtro
    categorias = db.session.query(Curso.categoria).distinct().filter_by(ativo=True).all()
    categorias = [cat[0] for cat in categorias if cat[0]]
    
    # Obter configurações do banner
    config = SiteConfig.query.first()
    if not config:
        config = SiteConfig()
    
    return render_template(
        'public/index.html',
        pagina_obj=pagina_obj,
        categorias=categorias,
        categoria_selecionada=categoria,
        busca=busca,
        config=config
    )


@public_bp.route('/curso/<int:curso_id>')
def detalhes_curso(curso_id):
    """Página de detalhes de um curso"""
    curso = Curso.query.get_or_404(curso_id)
    
    if not curso.ativo:
        flash('Este curso não está disponível.', 'error')
        return redirect(url_for('public.index'))
    
    ja_inscrito = False
    if current_user.is_authenticated:
        ja_inscrito = current_user.esta_inscrito(curso_id)
    
    return render_template(
        'public/detalhes_curso.html',
        curso=curso,
        ja_inscrito=ja_inscrito
    )


@public_bp.route('/curso/<int:curso_id>/inscrever', methods=['POST'])
@login_required
@user_required
def inscrever_curso(curso_id):
    """Inscrever usuário em um curso"""
    curso = Curso.query.get_or_404(curso_id)
    
    if not curso.ativo:
        return jsonify({'sucesso': False, 'mensagem': 'Curso indisponível'}), 400
    
    if current_user.esta_inscrito(curso_id):
        return jsonify({'sucesso': False, 'mensagem': 'Você já está inscrito neste curso'}), 400
    
    try:
        inscricao = Inscricao(usuario_id=current_user.id, curso_id=curso_id)
        db.session.add(inscricao)
        db.session.commit()
        
        return jsonify({
            'sucesso': True,
            'mensagem': 'Inscrição realizada com sucesso!',
            'url_redirecionamento': url_for('public.meus_cursos')
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'sucesso': False, 'mensagem': 'Erro ao processar inscrição'}), 500


@public_bp.route('/meus-cursos')
@login_required
@user_required
def meus_cursos():
    """Página com cursos em que o usuário está inscrito"""
    pagina = request.args.get('pagina', 1, type=int)
    
    inscricoes = Inscricao.query.filter_by(
        usuario_id=current_user.id,
        ativo=True
    ).order_by(Inscricao.data_inscricao.desc())
    
    pagina_obj = inscricoes.paginate(page=pagina, per_page=12)
    
    return render_template('public/meus_cursos.html', pagina_obj=pagina_obj)


@public_bp.route('/curso/<int:curso_id>/aulas')
@login_required
@user_required
def assistir_aulas(curso_id):
    """Página para assistir aulas de um curso inscrito"""
    curso = Curso.query.get_or_404(curso_id)
    
    # Verificar se usuário está inscrito
    inscricao = Inscricao.query.filter_by(
        usuario_id=current_user.id,
        curso_id=curso_id
    ).first_or_404()
    
    # Obter todas as aulas concluídas do usuário neste curso
    aulas_concluidas = AulaCompleta.query.filter(
        AulaCompleta.inscricao_id == inscricao.id,
        AulaCompleta.aula.has(Aula.curso_id == curso_id)
    ).all()
    
    aulas_concluidas_ids = {ac.aula_id for ac in aulas_concluidas}
    
    # Obter aula inicial
    aula = curso.aulas[0] if curso.aulas else None
    
    return render_template(
        'public/assistir_aulas.html',
        curso=curso,
        aula_selecionada=aula,
        inscricao=inscricao,
        aulas_concluidas_ids=aulas_concluidas_ids
    )


@public_bp.route('/api/aula/<int:aula_id>')
@login_required
@user_required
def get_aula(aula_id):
    """API para carregar conteúdo de uma aula e marcar como completa"""
    aula = Aula.query.get_or_404(aula_id)
    
    # Verificar se usuário está inscrito no curso
    inscricao = Inscricao.query.filter_by(
        usuario_id=current_user.id,
        curso_id=aula.curso_id
    ).first_or_404()
    
    # Verificar se aula já foi completa
    aula_completa = AulaCompleta.query.filter_by(
        inscricao_id=inscricao.id,
        aula_id=aula_id
    ).first()
    
    return jsonify({
        'id': aula.id,
        'titulo': aula.titulo,
        'descricao': aula.descricao,
        'conteudo_html': aula.conteudo_html,
        'video_url': aula.video_url,
        'ordem': aula.ordem,
        'progresso': inscricao.progresso,
        'concluida': aula_completa is not None
    })


@public_bp.route('/api/aula/<int:aula_id>/concluir', methods=['POST'])
@login_required
@user_required
def concluir_aula(aula_id):
    """Marca uma aula como concluída (chamado quando vídeo termina)"""
    print(f"🔵 [BACKEND] Endpoint /api/aula/{aula_id}/concluir chamado")
    
    aula = Aula.query.get_or_404(aula_id)
    print(f"✅ Aula encontrada: {aula.titulo}")
    
    # Verificar se usuário está inscrito no curso
    inscricao = Inscricao.query.filter_by(
        usuario_id=current_user.id,
        curso_id=aula.curso_id
    ).first_or_404()
    print(f"✅ Inscrição encontrada. Usuário: {current_user.nome}")
    
    # Verificar se aula já foi concluída
    aula_completa = AulaCompleta.query.filter_by(
        inscricao_id=inscricao.id,
        aula_id=aula_id
    ).first()
    
    certificado_gerado = False
    numero_certificado = None
    
    if not aula_completa:
        print(f"⏳ Aula ainda não foi concluída. Marcando...")
        
        # Marcar aula como completa
        aula_completa = AulaCompleta(
            inscricao_id=inscricao.id,
            aula_id=aula_id
        )
        db.session.add(aula_completa)
        print(f"✔️ AulaCompleta adicionada à sessão")
        
        # Atualizar progresso da inscrição
        novo_progresso = inscricao.calcular_progresso()
        inscricao.progresso = novo_progresso
        print(f"📊 Progresso atualizado: {novo_progresso}%")
        
        # Se atingiu 100%, gerar certificado
        if novo_progresso == 100:
            print(f"🏆 Atingiu 100%! Gerando certificado...")
            certificado = criar_certificado_usuario(current_user, aula.curso, inscricao)
            if certificado:
                numero_certificado = certificado.numero_certificado
                certificado_gerado = True
                print(f"✅ Certificado gerado: {numero_certificado}")
        
        db.session.commit()
        print(f"💾 Dados gravados no banco de dados!")
    else:
        print(f"⚠️ Aula já estava concluída")
    
    resultado = {
        'sucesso': True,
        'progresso': inscricao.progresso,
        'certificado_gerado': certificado_gerado,
        'numero_certificado': numero_certificado
    }
    print(f"📤 Retornando: {resultado}")
    
    return jsonify(resultado)


@public_bp.route('/api/aula/<int:aula_id>/desmarcar', methods=['POST'])
@login_required
@user_required
def desmarcar_aula(aula_id):
    """Desmarca uma aula como concluída"""
    aula = Aula.query.get_or_404(aula_id)
    
    # Verificar se usuário está inscrito no curso
    inscricao = Inscricao.query.filter_by(
        usuario_id=current_user.id,
        curso_id=aula.curso_id
    ).first_or_404()
    
    # Buscar aula completa
    aula_completa = AulaCompleta.query.filter_by(
        inscricao_id=inscricao.id,
        aula_id=aula_id
    ).first()
    
    if aula_completa:
        # Remover marca de conclusão
        db.session.delete(aula_completa)
        
        # Atualizar progresso da inscrição
        novo_progresso = inscricao.calcular_progresso()
        inscricao.progresso = novo_progresso
        
        # Deletar certificado se existir (já que progresso mudou)
        certificado = Certificado.query.filter_by(
            usuario_id=current_user.id,
            curso_id=aula.curso_id
        ).first()
        if certificado and novo_progresso < 100:
            db.session.delete(certificado)
        
        db.session.commit()
    
    return jsonify({
        'sucesso': True,
        'progresso': inscricao.progresso
    })


@public_bp.route('/certificados')
@login_required
@user_required
def listar_certificados():
    """Página com os certificados do usuário"""
    certificados = Certificado.query.filter_by(
        usuario_id=current_user.id
    ).all()
    
    return render_template('public/certificados.html', certificados=certificados)


@public_bp.route('/certificado/<int:cert_id>/download')
@login_required
@user_required
def baixar_certificado(cert_id):
    """Gerar e servir certificado em PDF"""
    from app.utils.certificate_generator import gerar_certificado_pdf
    
    certificado = Certificado.query.get_or_404(cert_id)
    
    # Verificar se o certificado pertence ao usuário
    if certificado.usuario_id != current_user.id:
        flash('Você não tem permissão para acessar este certificado.', 'error')
        return redirect(url_for('public.listar_certificados'))
    
    try:
        # Gerar PDF em memória
        pdf_buffer = gerar_certificado_pdf(
            usuario_nome=certificado.usuario.nome,
            curso_titulo=certificado.curso.titulo,
            numero_certificado=certificado.numero_certificado,
            data_emissao=certificado.data_emissao
        )
        
        if pdf_buffer is None:
            flash('Erro ao gerar o certificado. Tente novamente.', 'error')
            return redirect(url_for('public.listar_certificados'))
        
        # Gerar nome com nome do aluno
        nome_download = f"Certificado_{certificado.usuario.nome}_{certificado.numero_certificado}.pdf"
        
        # Verificar se é para visualizar no navegador ou fazer download
        visualizar = request.args.get('view', 'false').lower() == 'true'
        
        return send_file(
            pdf_buffer,
            as_attachment=not visualizar,  # True para download, False para visualizar
            download_name=nome_download,
            mimetype='application/pdf'
        )
    except Exception as e:
        print(f"Erro ao gerar certificado: {e}")
        flash('Erro ao gerar o certificado. Tente novamente.', 'error')
        return redirect(url_for('public.listar_certificados'))


@public_bp.route('/validar-certificado', methods=['GET', 'POST'])
def validar_certificado():
    """Página pública para validar certificados"""
    certificado_encontrado = None
    erro = None
    
    if request.method == 'POST':
        numero_certificado = request.form.get('numero_certificado', '').strip().upper()
        
        if not numero_certificado:
            erro = 'Por favor, insira o número do certificado.'
        else:
            # Buscar certificado no banco de dados
            certificado_encontrado = Certificado.query.filter_by(
                numero_certificado=numero_certificado
            ).first()
            
            if not certificado_encontrado:
                erro = 'Certificado não encontrado. Verifique o número e tente novamente.'
    
    return render_template(
        'public/validar_certificado.html',
        certificado=certificado_encontrado,
        erro=erro
    )


@public_bp.errorhandler(404)
def nao_encontrado(e):
    """Página de erro 404"""
    return render_template('public/404.html'), 404


@public_bp.errorhandler(500)
def erro_servidor(e):
    """Página de erro 500"""
    return render_template('public/500.html'), 500
