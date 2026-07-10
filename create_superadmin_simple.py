#!/usr/bin/env python
"""
Script simples para criar um super administrador
Execute com argumentos: python create_superadmin_simple.py "Nome" "email@example.com" "senha123"
Ou interativamente: python create_superadmin_simple.py
"""
import os
import sys
from app import create_app, db
from app.models import User

def criar_super_admin_cli(nome=None, email=None, senha=None):
    """Criar um novo super admin via CLI ou interativamente"""
    app = create_app()
    
    with app.app_context():
        print("\n" + "="*50)
        print("  CRIAR SUPER ADMINISTRADOR")
        print("="*50 + "\n")
        
        # Verificar se já existe um super admin
        super_admin_existente = User.query.filter_by(eh_super_admin=True).first()
        if super_admin_existente:
            print(f"⚠️  Já existe um super admin: {super_admin_existente.nome} ({super_admin_existente.email})\n")
            if input("Deseja criar outro? (s/n): ").lower() != 's':
                print("Operação cancelada.\n")
                return False
        
        # Se não forneceu argumentos, pedir interativamente
        if nome is None:
            nome = input("Nome completo: ").strip()
        
        if not nome:
            print("❌ Nome não pode estar vazio.\n")
            return False
        
        if email is None:
            email = input("Email: ").strip()
        
        if not email or '@' not in email:
            print("❌ Email inválido.\n")
            return False
        
        # Verificar se email já existe
        if User.query.filter_by(email=email).first():
            print(f"❌ Email '{email}' já está cadastrado.\n")
            return False
        
        # Coletar senha
        if senha is None:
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
            return True
            
        except Exception as e:
            db.session.rollback()
            print(f"\n❌ Erro ao criar super admin: {str(e)}\n")
            return False

if __name__ == '__main__':
    if len(sys.argv) > 3:
        # Argumentos fornecidos via CLI
        nome = sys.argv[1]
        email = sys.argv[2]
        senha = sys.argv[3]
        sucesso = criar_super_admin_cli(nome, email, senha)
    else:
        # Modo interativo
        sucesso = criar_super_admin_cli()
    
    exit(0 if sucesso else 1)
