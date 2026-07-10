from app import create_app

app = create_app()
with app.test_client() as client:
    response = client.get('/')
    print(f'Status: {response.status_code}')
    if response.status_code == 200:
        html = response.data.decode()
        if 'Educação para o Campo' in html:
            print('✅ Hero carregado com sucesso!')
            if '🌾' in html:
                print('✅ Ícone de trigo adicionado!')
            if 'bounce' in html:
                print('✅ Animação adicionada!')
        else:
            print('❌ Hero não encontrado')
    else:
        print(f'❌ Erro: {response.status_code}')
