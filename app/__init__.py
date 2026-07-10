"""
Factory para criar a aplicação Flask
"""
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from config import config
import os


db = SQLAlchemy()
login_manager = LoginManager()


def create_app(config_name='development'):
    """
    Factory function para criar a aplicação Flask
    
    Args:
        config_name: Nome da configuração (development, production, testing)
    
    Returns:
        app: Instância da aplicação Flask
    """
    app = Flask(__name__)
    
    # Carregar configurações
    app.config.from_object(config[config_name])
    
    # Criar pasta de uploads se não existir
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # Inicializar extensões
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Por favor, faça login para acessar esta página.'
    
    # Registrar blueprints
    from app.routes import auth_bp, public_bp, admin_bp, superadmin_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(public_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(superadmin_bp)
    
    # Criar contexto de aplicação para CLI
    with app.app_context():
        # Importar modelos
        from app.models import User, Curso, Inscricao
        
        # Criar tabelas
        db.create_all()
        
        # Registrar user loader para Flask-Login
        @login_manager.user_loader
        def load_user(user_id):
            return User.query.get(int(user_id))
    
    return app
