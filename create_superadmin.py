#!/usr/bin/env python
"""
Script para criar um super administrador na plataforma
Execute com: python create_superadmin.py
"""
import os
import sys
from app import create_app, db
from app.models import User

def criar_super_admin():
    """Criar um novo super admin"""
    # Adicionar o caminho da aplicação ao Python path
    app = create_app()
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(
        os.path.dirname(__file__), 'instance', 'plataforma_cursos.db'
    )
    
    with app.app_context():
        print("\n" + "="*50)
        print("  CRIAR SUPER ADMINISTRADOR")
        print("="*50 + "\n")
        
        # Verificar se já existe um super admin
        super_admin_existente = User.query.filter_by(eh_super_admin=True).first()
        if super_admin_existente:
            print(f"⚠️  Já existe um super admin: {super_admin_existente.nome} ({super_admin_existente.email})\n")
            continuar = input("Deseja criar outro? (s/n): ").lower()
            if continuar != 's':
                print("Operação cancelada.\n")
                return
        
        # Coletar informações
        nome = input("Nome completo: ").strip()
        if not nome:
            print("❌ Nome não pode estar vazio.\n")
            return
        
        email = input("Email: ").strip()
        if not email or '@' not in email:
            print("❌ Email inválido.\n")
            return
        
        # Verificar se email já existe
        if User.query.filter_by(email=email).first():
            print(f"❌ Email '{email}' já está cadastrado.\n")
            return
        
        # Coletar senha
        import getpass
        while True:
            senha = getpass.getpass("Senha (não será exibida): ")
            if len(senha) < 6:
                print("❌ Senha deve ter no mínimo 6 caracteres.")
                continue
            
            confirmacao = getpass.getpass("Confirme a senha: ")
            if senha != confirmacao:
                print("❌ As senhas não conferem.")
                continue
            
            break
        
        # Criar super admin
        try:
            super_admin = User(
                nome=nome,
                email=email,
                eh_super_admin=True,
                eh_admin=True,
                ativo=True
            )
            super_admin.set_password(senha)
            
            db.session.add(super_admin)
            db.session.commit()
            
            print("\n✅ Super administrador criado com sucesso!")
            print(f"   Nome: {nome}")
            print(f"   Email: {email}")
            print(f"   Status: Ativo")
            print(f"   URL de acesso: /superadmin/dashboard\n")
            
        except Exception as e:
            db.session.rollback()
            print(f"\n❌ Erro ao criar super admin: {str(e)}\n")

if __name__ == '__main__':
    criar_super_admin()
