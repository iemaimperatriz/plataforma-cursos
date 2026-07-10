"""
Script de Administração da Plataforma Campus Rural
Facilita gerenciamento da aplicação sem usar terminal interativo
"""

import os
import sys
from app import create_app, db
from app.models import User, Curso, Aula, Inscricao


def limpar_tela():
    """Limpa a tela do console"""
    os.system('cls' if os.name == 'nt' else 'clear')


def exibir_menu():
    """Exibe o menu principal"""
    print("\n" + "="*50)
    print("  CAMPUS RURAL - Administração")
    print("="*50)
    print("\n1. Gerenciar Usuários")
    print("2. Gerenciar Cursos")
    print("3. Gerenciar Banco de Dados")
    print("4. Visualizar Estatísticas")
    print("5. Sair")
    print("\n" + "="*50)


def menu_usuarios(app):
    """Menu de gerenciamento de usuários"""
    while True:
        print("\n--- Gerenciar Usuários ---")
        print("1. Listar usuários")
        print("2. Criar novo usuário admin")
        print("3. Tornar usuário admin")
        print("4. Deletar usuário")
        print("5. Voltar")
        
        opcao = input("\nEscolha uma opção: ").strip()
        
        if opcao == "1":
            listar_usuarios(app)
        elif opcao == "2":
            criar_admin(app)
        elif opcao == "3":
            tornar_admin(app)
        elif opcao == "4":
            deletar_usuario(app)
        elif opcao == "5":
            break
        else:
            print("Opção inválida!")


def listar_usuarios(app):
    """Lista todos os usuários"""
    with app.app_context():
        usuarios = User.query.all()
        if not usuarios:
            print("\nNenhum usuário registrado.")
            return
        
        print("\n" + "="*80)
        print(f"{'ID':<5} {'Nome':<25} {'Email':<35} {'Admin':<10}")
        print("="*80)
        for user in usuarios:
            admin = "✓ Sim" if user.eh_admin else "Não"
            print(f"{user.id:<5} {user.nome:<25} {user.email:<35} {admin:<10}")
        print("="*80)


def criar_admin(app):
    """Cria um novo usuário admin"""
    with app.app_context():
        print("\n--- Criar Novo Usuário Admin ---")
        
        nome = input("Nome completo: ").strip()
        email = input("Email: ").strip().lower()
        senha = input("Senha: ").strip()
        
        if not nome or not email or not senha:
            print("⚠️  Todos os campos são obrigatórios!")
            return
        
        if User.query.filter_by(email=email).first():
            print("⚠️  Este email já existe!")
            return
        
        try:
            usuario = User(nome=nome, email=email, eh_admin=True, ativo=True)
            usuario.set_password(senha)
            db.session.add(usuario)
            db.session.commit()
            print(f"✓ Usuário admin '{nome}' criado com sucesso!")
        except Exception as e:
            db.session.rollback()
            print(f"✗ Erro ao criar usuário: {e}")


def tornar_admin(app):
    """Torna um usuário admin"""
    with app.app_context():
        email = input("Email do usuário: ").strip().lower()
        usuario = User.query.filter_by(email=email).first()
        
        if not usuario:
            print("⚠️  Usuário não encontrado!")
            return
        
        if usuario.eh_admin:
            print("⚠️  Este usuário já é admin!")
            return
        
        usuario.eh_admin = True
        db.session.commit()
        print(f"✓ {usuario.nome} agora é administrador!")


def deletar_usuario(app):
    """Deleta um usuário"""
    with app.app_context():
        email = input("Email do usuário a deletar: ").strip().lower()
        usuario = User.query.filter_by(email=email).first()
        
        if not usuario:
            print("⚠️  Usuário não encontrado!")
            return
        
        confirmacao = input(f"Tem certeza que deseja deletar {usuario.nome}? (s/n): ")
        if confirmacao.lower() != 's':
            print("Operação cancelada.")
            return
        
        try:
            db.session.delete(usuario)
            db.session.commit()
            print(f"✓ Usuário '{usuario.nome}' deletado com sucesso!")
        except Exception as e:
            db.session.rollback()
            print(f"✗ Erro ao deletar usuário: {e}")


def menu_cursos(app):
    """Menu de gerenciamento de cursos"""
    while True:
        print("\n--- Gerenciar Cursos ---")
        print("1. Listar cursos")
        print("2. Listar aulas de um curso")
        print("3. Deletar um curso")
        print("4. Voltar")
        
        opcao = input("\nEscolha uma opção: ").strip()
        
        if opcao == "1":
            listar_cursos(app)
        elif opcao == "2":
            listar_aulas_curso(app)
        elif opcao == "3":
            deletar_curso(app)
        elif opcao == "4":
            break
        else:
            print("Opção inválida!")


def listar_cursos(app):
    """Lista todos os cursos"""
    with app.app_context():
        cursos = Curso.query.all()
        if not cursos:
            print("\nNenhum curso registrado.")
            return
        
        print("\n" + "="*100)
        print(f"{'ID':<5} {'Título':<30} {'Categoria':<20} {'Aulas':<10} {'Inscritos':<10}")
        print("="*100)
        for curso in cursos:
            print(f"{curso.id:<5} {curso.titulo:<30} {curso.categoria:<20} {curso.total_aulas:<10} {curso.total_inscritos:<10}")
        print("="*100)


def listar_aulas_curso(app):
    """Lista aulas de um curso específico"""
    with app.app_context():
        curso_id = input("ID do curso: ").strip()
        
        try:
            curso_id = int(curso_id)
        except ValueError:
            print("⚠️  ID inválido!")
            return
        
        curso = Curso.query.get(curso_id)
        if not curso:
            print("⚠️  Curso não encontrado!")
            return
        
        print(f"\nAulas do curso '{curso.titulo}':")
        print("="*80)
        for aula in curso.aulas:
            print(f"  {aula.ordem}. {aula.titulo}")
        print("="*80)


def deletar_curso(app):
    """Deleta um curso"""
    with app.app_context():
        curso_id = input("ID do curso a deletar: ").strip()
        
        try:
            curso_id = int(curso_id)
        except ValueError:
            print("⚠️  ID inválido!")
            return
        
        curso = Curso.query.get(curso_id)
        if not curso:
            print("⚠️  Curso não encontrado!")
            return
        
        confirmacao = input(f"Tem certeza que deseja deletar '{curso.titulo}'? (s/n): ")
        if confirmacao.lower() != 's':
            print("Operação cancelada.")
            return
        
        try:
            db.session.delete(curso)
            db.session.commit()
            print(f"✓ Curso '{curso.titulo}' deletado com sucesso!")
        except Exception as e:
            db.session.rollback()
            print(f"✗ Erro ao deletar curso: {e}")


def menu_banco_dados(app):
    """Menu de gerenciamento do banco de dados"""
    while True:
        print("\n--- Gerenciar Banco de Dados ---")
        print("1. Criar tabelas")
        print("2. Popular com dados de teste")
        print("3. Limpar banco (deletar tudo)")
        print("4. Voltar")
        
        opcao = input("\nEscolha uma opção: ").strip()
        
        if opcao == "1":
            criar_tabelas(app)
        elif opcao == "2":
            popular_banco(app)
        elif opcao == "3":
            limpar_banco(app)
        elif opcao == "4":
            break
        else:
            print("Opção inválida!")


def criar_tabelas(app):
    """Cria as tabelas do banco"""
    with app.app_context():
        try:
            db.create_all()
            print("✓ Tabelas criadas/verificadas com sucesso!")
        except Exception as e:
            print(f"✗ Erro ao criar tabelas: {e}")


def popular_banco(app):
    """Popula o banco com dados de teste"""
    with app.app_context():
        # Verificar se já existem dados
        if User.query.first():
            print("⚠️  O banco já possui dados!")
            return
        
        try:
            # Criar admin
            admin = User(
                nome='Administrador',
                email='admin@example.com',
                eh_admin=True,
                ativo=True
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            
            # Criar cursos
            cursos_dados = [
                {
                    'titulo': 'Cultivo de Hortaliças Orgânicas',
                    'descricao': 'Aprenda técnicas modernas de cultivo de hortaliças sem uso de agrotóxicos.',
                    'categoria': 'Horticultura',
                    'duracao_horas': 20,
                    'nivel': 'iniciante'
                },
                {
                    'titulo': 'Manejo de Solo Agrícola',
                    'descricao': 'Compreenda os fundamentos do manejo de solo para melhorar a produtividade.',
                    'categoria': 'Solo',
                    'duracao_horas': 25,
                    'nivel': 'intermediario'
                },
                {
                    'titulo': 'Produção de Leite em Pequenas Propriedades',
                    'descricao': 'Guia completo para iniciar e gerenciar produção de leite com qualidade.',
                    'categoria': 'Pecuária',
                    'duracao_horas': 30,
                    'nivel': 'intermediario'
                },
                {
                    'titulo': 'Agroecologia: Fundamentos e Práticas',
                    'descricao': 'Introdução aos princípios da agroecologia e sua aplicação prática.',
                    'categoria': 'Agroecologia',
                    'duracao_horas': 35,
                    'nivel': 'avancado'
                }
            ]
            
            for dados in cursos_dados:
                curso = Curso(
                    titulo=dados['titulo'],
                    descricao=dados['descricao'],
                    categoria=dados['categoria'],
                    duracao_horas=dados['duracao_horas'],
                    nivel=dados['nivel'],
                    criador_id=admin.id
                )
                db.session.add(curso)
            
            db.session.commit()
            print("✓ Banco populado com sucesso!")
            print("  - Admin criado: admin@example.com / admin123")
            print("  - 4 cursos de exemplo adicionados")
        except Exception as e:
            db.session.rollback()
            print(f"✗ Erro ao popular banco: {e}")


def limpar_banco(app):
    """Limpa o banco (deleta tudo)"""
    confirmacao = input("⚠️  CUIDADO! Isso deletará TUDO do banco de dados!\n" + 
                       "Digite 'CONFIRMAR' para prosseguir: ")
    
    if confirmacao != 'CONFIRMAR':
        print("Operação cancelada.")
        return
    
    with app.app_context():
        try:
            db.drop_all()
            db.create_all()
            print("✓ Banco de dados limpo com sucesso!")
        except Exception as e:
            print(f"✗ Erro ao limpar banco: {e}")


def visualizar_estatisticas(app):
    """Visualiza estatísticas da plataforma"""
    with app.app_context():
        total_usuarios = User.query.count()
        total_cursos = Curso.query.count()
        total_aulas = Aula.query.count()
        total_inscricoes = Inscricao.query.count()
        
        print("\n" + "="*50)
        print("  ESTATÍSTICAS DA PLATAFORMA")
        print("="*50)
        print(f"Total de Usuários:      {total_usuarios}")
        print(f"Total de Cursos:        {total_cursos}")
        print(f"Total de Aulas:         {total_aulas}")
        print(f"Total de Inscrições:    {total_inscricoes}")
        print("="*50)
        
        if total_cursos > 0:
            print("\nCursos Mais Populares:")
            print("-"*50)
            cursos = Curso.query.all()
            cursos_populares = sorted(cursos, key=lambda c: len(c.inscricoes), reverse=True)[:5]
            for idx, curso in enumerate(cursos_populares, 1):
                print(f"{idx}. {curso.titulo} ({len(curso.inscricoes)} inscritos)")


def main():
    """Função principal"""
    app = create_app()
    
    while True:
        limpar_tela()
        exibir_menu()
        opcao = input("Escolha uma opção: ").strip()
        
        if opcao == "1":
            menu_usuarios(app)
        elif opcao == "2":
            menu_cursos(app)
        elif opcao == "3":
            menu_banco_dados(app)
        elif opcao == "4":
            visualizar_estatisticas(app)
        elif opcao == "5":
            print("\nAté logo! 👋")
            sys.exit(0)
        else:
            print("Opção inválida!")
            input("Pressione Enter para continuar...")


if __name__ == "__main__":
    main()
