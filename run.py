"""
Arquivo principal para executar a aplicação Flask
"""
import os
from app import create_app, db
from app.models import User, Curso, Aula, Inscricao

# Detectar modo de execução
config_name = os.environ.get('FLASK_ENV', 'development')

# Criar app
app = create_app(config_name)


@app.shell_context_processor
def make_shell_context():
    """Contexto para CLI do Flask"""
    return {
        'db': db,
        'User': User,
        'Curso': Curso,
        'Aula': Aula,
        'Inscricao': Inscricao
    }


@app.cli.command()
def init_db():
    """Inicializar banco de dados"""
    db.create_all()
    print('Banco de dados inicializado!')


def criar_admin_padrao():
    """Criar usuário admin padrão se não existir"""
    admin_existe = User.query.filter_by(email='admin@example.com').first()
    if not admin_existe:
        admin = User(
            nome='Administrador',
            email='admin@example.com',
            eh_admin=True,
            ativo=True
        )
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        return True
    return False


@app.cli.command()
def seed_db():
    """Popular banco de dados com dados de teste"""
    # Verificar se já existem dados
    if User.query.first():
        print('Banco de dados já possui dados!')
        return
    
    # Criar usuário admin
    admin = User(
        nome='Administrador',
        email='admin@example.com',
        eh_admin=True,
        ativo=True
    )
    admin.set_password('admin123')
    db.session.add(admin)
    
    # Criar cursos de exemplo
    cursos = [
        Curso(
            titulo='Cultivo de Hortaliças Orgânicas',
            descricao='Aprenda técnicas modernas de cultivo de hortaliças sem uso de agrotóxicos. Curso prático com dicas essenciais para iniciantes e produtores.',
            categoria='Horticultura',
            duracao_horas=20,
            nivel='iniciante',
            criador_id=1  # Admin como criador
        ),
        Curso(
            titulo='Manejo de Solo Agrícola',
            descricao='Compreenda os fundamentos do manejo de solo para melhorar a produtividade. Aprenda sobre análise de solo, correção e manutenção.',
            categoria='Solo',
            duracao_horas=25,
            nivel='intermediario',
            criador_id=1
        ),
        Curso(
            titulo='Produção de Leite em Pequenas Propriedades',
            descricao='Guia completo para iniciar e gerenciar produção de leite com qualidade. Inclui tópicos sobre alimentação, saúde animal e processamento.',
            categoria='Pecuária',
            duracao_horas=30,
            nivel='intermediario',
            criador_id=1
        ),
        Curso(
            titulo='Agroecologia: Fundamentos e Práticas',
            descricao='Introdução aos princípios da agroecologia e sua aplicação prática. Sustentabilidade, biodiversidade e sistemas integrados.',
            categoria='Agroecologia',
            duracao_horas=35,
            nivel='avancado',
            criador_id=1
        ),
    ]
    
    for curso in cursos:
        db.session.add(curso)
    
    db.session.commit()
    
    # Criar aulas para o primeiro curso
    aulas_exemplo = [
        Aula(
            titulo='Introdução à Horticultura Orgânica',
            descricao='Conceitos básicos e história da horticultura orgânica',
            conteudo_html='<h2>Introdução</h2><p>Nesta aula, aprenderemos os fundamentos da horticultura orgânica...</p>',
            ordem=1,
            curso_id=1
        ),
        Aula(
            titulo='Preparação do Solo',
            descricao='Como preparar e enriquecer o solo para cultivo',
            conteudo_html='<h2>Preparação do Solo</h2><p>O solo é a base de toda produção agrícola...</p>',
            ordem=2,
            curso_id=1
        ),
    ]
    
    for aula in aulas_exemplo:
        db.session.add(aula)
    
    db.session.commit()
    
    print('Banco de dados populado com sucesso!')


if __name__ == '__main__':
    # Criar admin padrão se não existir
    with app.app_context():
        if criar_admin_padrao():
            print('✅ Admin padrão criado: admin@example.com / admin123')
    
    # Rodar aplicação
    app.run(debug=True, host='0.0.0.0', port=5000)
