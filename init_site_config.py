#!/usr/bin/env python
"""
Script para inicializar as configurações padrão do site
"""
from run import app
from app import db
from app.models import SiteConfig

if __name__ == '__main__':
    app.app_context().push()
    
    # Verificar se já existe
    config = SiteConfig.query.first()
    if not config:
        config = SiteConfig()
        db.session.add(config)
        db.session.commit()
        print('✓ Configuração padrão do banner criada com sucesso!')
    else:
        print('✓ Configuração já existe!')
    
    # Exibir dados
    config = SiteConfig.query.first()
    print(f'\n  Título: {config.banner_titulo}')
    print(f'  Subtítulo: {config.banner_subtitulo}')
    print(f'  Cor Primária: {config.banner_cor_primaria}')
    print(f'  Cor Secundária: {config.banner_cor_secundaria}')
    print(f'  Ícone: {config.banner_icone}')
    print(f'  Texto Botão: {config.banner_texto_botao}')
