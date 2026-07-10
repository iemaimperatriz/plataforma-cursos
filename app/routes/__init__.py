"""
Rotas da aplicação
"""
from .auth import auth_bp
from .public import public_bp
from .admin import admin_bp
from .superadmin import superadmin_bp

__all__ = ['auth_bp', 'public_bp', 'admin_bp', 'superadmin_bp']
