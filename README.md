# Plataforma de Cursos Online - Campus Rural

Uma plataforma educacional moderna para oferecimento de cursos online com foco em educação do campo. Desenvolvida com Flask, HTML, CSS e JavaScript.

## 🌾 Características

- **Portal Público**: Visualização de todos os cursos disponíveis
- **Sistema de Autenticação**: Registro e login de usuários
- **Inscrição em Cursos**: Usuários podem se inscrever em cursos gratuitos
- **Painel de Aulas**: Interface intuitiva para assistir aulas
- **Área Administrativa**: Gerenciamento completo de cursos e aulas
- **Design Responsivo**: Interface otimizada para desktop, tablet e mobile
- **Layout Profissional**: Design moderno e intuitivo

## 🚀 Tecnologias

- **Backend**: Flask 2.3.3
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **Banco de Dados**: SQLite
- **Autenticação**: Flask-Login
- **ORM**: SQLAlchemy

## 📋 Requisitos

- Python 3.8+
- pip (gerenciador de pacotes Python)

## 🔧 Instalação

### 1. Clonar ou descompactar o projeto

```bash
cd plataforma-cursos-online
```

### 2. Criar ambiente virtual (recomendado)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/macOS
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar dependências

```bash
pip install -r requirements.txt
```

### 4. Inicializar o banco de dados

```bash
# Criar tabelas
python run.py shell
>>> db.create_all()
>>> exit()

# Ou usar o comando CLI
python run.py init-db
```

### 5. Popular banco com dados de teste (opcional)

```bash
python run.py seed-db
```

Isso criará:
- Um usuário admin: `admin@example.com` / `admin123`
- 4 cursos de exemplo

### 6. Executar a aplicação

```bash
python run.py
```

A plataforma estará disponível em: `http://localhost:5000`

## 📚 Estrutura do Projeto

```
plataforma-cursos-online/
├── app/                          # Diretório principal da aplicação
│   ├── templates/                # Templates HTML
│   │   ├── base.html             # Template base
│   │   ├── auth/                 # Templates de autenticação
│   │   ├── public/               # Templates públicos
│   │   └── admin/                # Templates administrativos
│   ├── static/                   # Arquivos estáticos
│   │   ├── css/
│   │   │   └── estilo.css        # Estilos principais
│   │   ├── js/
│   │   │   └── main.js           # JavaScript principal
│   │   └── images/               # Imagens
│   ├── routes/                   # Rotas da aplicação
│   │   ├── auth.py               # Rotas de autenticação
│   │   ├── public.py             # Rotas públicas
│   │   └── admin.py              # Rotas administrativas
│   ├── models.py                 # Modelos de dados
│   ├── __init__.py               # Factory da app
│
├── config.py                     # Configurações
├── run.py                        # Arquivo principal
├── requirements.txt              # Dependências
└── README.md                     # Este arquivo
```

## 👤 Usuários e Autenticação

### Tipos de Usuário

1. **Usuário Normal**: Pode visualizar e se inscrever em cursos
2. **Administrador**: Pode gerenciar cursos e aulas

### Criar Novo Usuário Admin

```python
from app import create_app, db
from app.models import User

app = create_app()
with app.app_context():
    admin = User(
        nome="Seu Nome",
        email="seu_email@example.com",
        eh_admin=True
    )
    admin.set_password("sua_senha")
    db.session.add(admin)
    db.session.commit()
    print("Admin criado com sucesso!")
```

## 📖 Funcionalidades

### Para Usuários Normais

1. **Visualizar Cursos**: Página inicial com lista de cursos
2. **Buscar Cursos**: Busca por título ou descrição
3. **Filtrar Cursos**: Por categoria
4. **Ver Detalhes**: Informações completas do curso
5. **Se Inscrever**: Em qualquer curso disponível
6. **Assistir Aulas**: Interface limpa para assistir vídeos e ler conteúdo
7. **Acompanhar Progresso**: Barra de progresso do curso

### Para Administradores

1. **Dashboard**: Visão geral da plataforma
2. **Gerenciar Cursos**: Criar, editar e deletar cursos
3. **Adicionar Aulas**: Criar aulas com conteúdo HTML e vídeos
4. **Gerenciar Aulas**: Editar e deletar aulas
5. **Visualizar Estatísticas**: Total de cursos, usuários e inscrições

## 🎨 Personalização

### Cores

As cores principais podem ser alteradas no arquivo `app/static/css/estilo.css` na seção `:root`:

```css
:root {
    --primary-color: #27ae60;      /* Verde (principal)*/
    --secondary-color: #f39c12;    /* Laranja (secundário) */
    --dark-color: #2c3e50;         /* Escuro */
    --light-color: #ecf0f1;        /* Claro */
}
```

### Logo e Branding

Edite o arquivo `app/templates/base.html` para alterar o logo e nome da plataforma.

## 🗄️ Banco de Dados

### Modelos

1. **User**: Usuários da plataforma
2. **Curso**: Cursos oferecidos
3. **Aula**: Aulas dentro dos cursos
4. **Inscricao**: Inscrições de usuários em cursos

### Relações

- Um usuário pode criar vários cursos
- Um curso pode ter várias aulas
- Um usuário pode se inscrever em vários cursos
- Um curso pode ter várias inscrições

## 🔐 Segurança

- Senhas armazenadas com hash (Werkzeug)
- CSRF protection (ativa em formulários)
- Sessões seguras com Flask-Login
- Validação de entrada em todos os formulários

## 📱 Responsividade

A plataforma é totalmente responsiva e funciona perfeitamente em:
- Desktop (1920px+)
- Tablet (768px - 1024px)
- Mobile (320px - 767px)

## 🐛 Troubleshooting

### Erro: "ModuleNotFoundError: No module named 'flask'"

Solução: Instale as dependências com `pip install -r requirements.txt`

### Erro: "database is locked"

Solução: Feche a aplicação e delete o arquivo `plataforma_cursos.db`, depois reinicie.

### Porta 5000 já em uso

Solução: Altere a porta em `run.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5001)
```

## 📝 Exemplos de Conteúdo de Aula

O conteúdo das aulas aceita HTML puro. Exemplos:

```html
<h2>Título da Seção</h2>
<p>Parágrafo com conteúdo educativo.</p>
<ul>
    <li>Ponto importante 1</li>
    <li>Ponto importante 2</li>
</ul>

<blockquote>
    <p>"Uma citação importante" - Autor</p>
</blockquote>
```

## 📞 Suporte

Para problemas e dúvidas:
1. Verifique a documentação do Flask: https://flask.palletsprojects.com/
2. Consulte a documentação do SQLAlchemy: https://www.sqlalchemy.org/
3. Verifique os logs da aplicação no terminal

## 📄 Licença

Este projeto é fornecido como está para fins educacionais.

## 🎓 Próximas Melhorias Sugeridas

- [ ] Sistema de certificados
- [ ] Fórum de discussão
- [ ] Sistema de avaliações
- [ ] Quiz e testes
- [ ] Relatórios de progresso
- [ ] Integração com pagamento
- [ ] Notificações por email
- [ ] Backup automático
- [ ] APIs REST para mobile
- [ ] Dark mode completo

---

**Desenvolvido com ❤️ para educação do campo**
