#!/usr/bin/env python
"""
Script de migração para adicionar coluna eh_super_admin ao banco de dados
"""
import os
import sqlite3
from app import create_app, db

def migrar_banco():
    """Adiciona a coluna eh_super_admin se ela não existir"""
    app = create_app()
    
    with app.app_context():
        # Tentar encontrar o banco de dados em diferentes locais
        root_dir = os.path.dirname(__file__)
        db_candidates = [
            os.path.join(root_dir, 'instance', 'plataforma_cursos.db'),
            os.path.join(root_dir, 'plataforma_cursos.db'),
        ]
        
        db_path = None
        for candidate in db_candidates:
            if os.path.exists(candidate):
                db_path = candidate
                break
        
        if not db_path:
            # Se não encontrou, usar o padrão da instância
            db_path = os.path.join(root_dir, 'instance', 'plataforma_cursos.db')
        
        print("\n" + "="*50)
        print("  MIGRAÇÃO: Adicionar coluna eh_super_admin")
        print("="*50 + "\n")
        print(f"Banco de dados: {db_path}")
        print(f"Existe: {os.path.exists(db_path)}\n")
        
        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Listar tabelas
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tabelas = [row[0] for row in cursor.fetchall()]
            print(f"Tabelas encontradas: {tabelas}\n")
            
            if 'users' not in tabelas:
                print("❌ Tabela 'users' não encontrada no banco de dados.")
                print("   Execute primeiro: python run.py (para criar as tabelas)\n")
                conn.close()
                return False
            
            # Verificar se a coluna já existe
            cursor.execute("PRAGMA table_info(users)")
            colunas = [col[1] for col in cursor.fetchall()]
            print(f"Colunas em 'users': {colunas}\n")
            
            if 'eh_super_admin' in colunas:
                print("✅ A coluna 'eh_super_admin' já existe no banco de dados.\n")
                conn.close()
                return True
            
            print("⏳ Adicionando coluna 'eh_super_admin' à tabela 'users'...")
            
            # Adicionar coluna
            cursor.execute("""
                ALTER TABLE users 
                ADD COLUMN eh_super_admin BOOLEAN DEFAULT 0
            """)
            
            conn.commit()
            print("✅ Coluna adicionada com sucesso!\n")
            
            # Verificar status
            cursor.execute("PRAGMA table_info(users)")
            colunas = [col[1] for col in cursor.fetchall()]
            
            if 'eh_super_admin' in colunas:
                print("✅ Migração completada com sucesso!")
                print("   Agora você pode executar: python create_superadmin.py\n")
                conn.close()
                return True
            else:
                print("❌ Erro: coluna não foi adicionada.\n")
                conn.close()
                return False
                
        except sqlite3.Error as e:
            print(f"❌ Erro ao migrar banco de dados: {str(e)}\n")
            return False
        except Exception as e:
            print(f"❌ Erro inesperado: {str(e)}\n")
            return False

if __name__ == '__main__':
    sucesso = migrar_banco()
    exit(0 if sucesso else 1)
