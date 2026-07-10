# ARQUITETURA - Campus Rural

## 🏗️ Visão Geral

A plataforma Campus Rural foi desenvolvida com uma arquitetura **MVC (Model-View-Controller)** simplificada e profissional, priorizando clareza, manutenibilidade e escalabilidade.

```
┌─────────────────────────────────────────────────────────┐
│                     CAMADA DE APRESENTAÇÃO               │
│              (Templates HTML + CSS + JavaScript)         │
├─────────────────────────────────────────────────────────┤
│                     CAMADA DE ROTAS                      │
│          (auth.py, public.py, admin.py)                  │
├─────────────────────────────────────────────────────────┤
│                     CAMADA DE LÓGICA                     │
│              (Flask, Flask-Login, Validações)            │
├─────────────────────────────────────────────────────────┤
│                     CAMADA DE DADOS                      │
│          (SQLAlchemy ORM + SQLite Database)              │
└─────────────────────────────────────────────────────────┘
```

## 📁 Estrutura de Arquivos

```
plataforma-cursos-online/
│
├── app/                              # Diretório principal da aplicação
│   ├── __init__.py                   # Factory da aplicação Flask
│   ├── models.py                     # Modelos de dados (User, Curso, Aula, Inscricao)
│   │
│   ├── routes/                       # Rotas da aplicação
│   │   ├── __init__.py
│   │   ├── auth.py                   # Autenticação (login, registro, logout)
│   │   ├── public.py                 # Rotas públicas (homepage, cursos, aulas)
│   │   └── admin.py                  # Rotas administrativas (gerenciar cursos)
│   │
│   ├── templates/                    # Templates HTML (Jinja2)
│   │   ├── base.html                 # Template base (usado em todos)
│   │   ├── auth/
│   │   │   ├── login.html            # Página de login
│   │   │   └── registro.html         # Página de registro
│   │   ├── public/
│   │   │   ├── index.html            # Homepage (lista de cursos)
│   │   │   ├── detalhes_curso.html   # Página de detalhes do curso
│   │   │   ├── meus_cursos.html      # Cursos inscritos pelo usuário
│   │   │   ├── assistir_aulas.html   # Interface de assistir aulas
│   │   │   ├── 404.html              # Página 404
│   │   │   └── 500.html              # Página 500
│   │   └── admin/
│   │       ├── dashboard.html        # Dashboard admin
│   │       ├── listar_cursos.html    # Lista de cursos (admin)
│   │       ├── novo_curso.html       # Criar novo curso
│   │       ├── editar_curso.html     # Editar curso
│   │       ├── gerenciar_aulas.html  # Gerenciar aulas do curso
│   │       └── editar_aula.html      # Editar uma aula
│   │
│   └── static/                       # Arquivos estáticos
│       ├── css/
│       │   └── estilo.css            # Estilos CSS (todas as páginas)
│       ├── js/
│       │   └── main.js               # JavaScript principal
│       ├── images/                   # Imagens
│       └── uploads/                  # Uploads de usuários (criado em runtime)
│
├── config.py                         # Configurações da aplicação
├── run.py                            # Arquivo principal para executar app
├── admin.py                          # Script de administração
├── requirements.txt                  # Dependências Python
├── README.md                         # Documentação principal
├── GUIA_USO.md                       # Guia de uso
├── ARQUITETURA.md                    # Este arquivo
└── .gitignore                        # Git ignore
```

## 🗄️ Modelos de Dados

### User (Usuário)

```python
class User(UserMixin, db.Model):
    id              # ID único
    nome            # Nome completo
    email           # Email único
    senha_hash      # Senha com hash (bcrypt)
    eh_admin        # Flag de administrador
    ativo           # Usuário ativo/inativo
    data_criacao    # Timestamp de criação
    data_atualizacao # Timestamp de atualização
```

**Relacionamentos:**
- `inscricoes`: Muitas inscrições em cursos
- `cursos_criados`: Vários cursos que o admin criou

**Métodos principais:**
- `set_password()`: Define senha com hash
- `check_password()`: Valida senha
- `esta_inscrito()`: Verifica inscrição em curso

---

### Curso

```python
class Curso(db.Model):
    id                  # ID único
    titulo              # Título do curso
    descricao           # Descrição detalhada
    conteudo_html       # Conteúdo em HTML (futuro)
    categoria           # Categoria (ex: Horticultura)
    duracao_horas       # Duração em horas
    nivel               # Nível (iniciante/intermediario/avancado)
    imagem_url          # URL da imagem de capa
    ativo               # Curso ativo/inativo
    criador_id          # FK para User
    data_criacao        # Timestamp de criação
    data_atualizacao    # Timestamp de atualização
```

**Relacionamentos:**
- `criador`: Um usuário (admin) que criou
- `inscricoes`: Muitas inscrições
- `aulas`: Muitas aulas

**Propriedades:**
- `total_inscritos`: Total de inscritos
- `total_aulas`: Total de aulas

---

### Aula

```python
class Aula(db.Model):
    id                  # ID único
    titulo              # Título da aula
    descricao           # Descrição breve
    conteudo_html       # Conteúdo em HTML
    video_url           # URL embed do YouTube
    ordem               # Ordem na sequência
    curso_id            # FK para Curso
    data_criacao        # Timestamp de criação
```

**Relacionamentos:**
- `curso`: Um curso pai

---

### Inscricao

```python
class Inscricao(db.Model):
    id                  # ID único
    usuario_id          # FK para User
    curso_id            # FK para Curso
    data_inscricao      # Timestamp de inscrição
    progresso           # Percentual de progresso (0-100)
    ativo               # Inscrição ativa/inativa
```

**Constraint:**
- `unique_inscricao`: Um usuário não pode se inscrever 2x no mesmo curso

## 🔄 Fluxos Principais

### 1. Registro de Usuário

```
POST /auth/registro
↓
Validar dados (nome, email, senha)
↓
Verificar se email já existe
↓
Criar User com senha hasheada
↓
Redirecionar para login
```

### 2. Autenticação

```
POST /auth/login
↓
Encontrar usuário por email
↓
Validar senha
↓
Criar sessão (Flask-Login)
↓
Redirecionar para página solicitada
```

### 3. Visualizar Cursos

```
GET /
↓
Query cursos ativos
↓
Aplicar filtros (categoria, busca)
↓
Paginar resultados (12 por página)
↓
Render template
```

### 4. Se Inscrever em Curso

```
POST /curso/<id>/inscrever (requer autenticação)
↓
Verificar se curso existe
↓
Verificar se já está inscrito
↓
Criar registro Inscricao
↓
Return JSON com status
```

### 5. Gerenciar Curso (Admin)

```
Criar Curso:
  POST /admin/curso/novo
  ↓
  Validar dados
  ↓
  Criar Curso
  ↓
  Redirecionar para editar

Adicionar Aula:
  POST /admin/curso/<id>/aulas
  ↓
  Validar dados
  ↓
  Calcular ordem
  ↓
  Criar Aula
  ↓
  Atualizar lista
```

## 🔐 Segurança

### Autenticação
- **Flask-Login**: Gerencia sessões de usuário
- **Werkzeug**: Hash de senhas com PBKDF2

### Autorização
- **Decorator `@login_required`**: Exige autenticação
- **Decorator `@admin_required`**: Exige role de admin
- **Verificação de propriedade**: Admin só vê seus cursos

### Proteção contra Ataques
- **CSRF**: Tokens em todos os formulários (padrão Flask)
- **SQL Injection**: Protegido pelo ORM (SQLAlchemy)
- **XSS**: Templates escapam HTML por padrão
- **Session Cookies**: Seguras (HTTPOnly, SameSite)

## 🎨 Template Inheritance (Jinja2)

```
base.html (template base)
├── auth/login.html
├── auth/registro.html
├── public/index.html
├── public/detalhes_curso.html
├── public/meus_cursos.html
├── public/assistir_aulas.html
├── admin/dashboard.html
├── admin/listar_cursos.html
└── ...etc
```

Cada template filha herda de `base.html` e:
- Sobrescreve `{% block titulo %}`
- Sobrescreve `{% block conteudo %}`
- Pode adicionar CSS com `{% block css_extra %}`
- Pode adicionar JS com `{% block js_extra %}`

## 📡 Rotas API

### Públicas (sem autenticação)

```
GET  /                          # Homepage
GET  /auth/registro             # Página de registro
POST /auth/registro             # Submeter registro
GET  /auth/login                # Página de login
POST /auth/login                # Submeter login
GET  /curso/<id>                # Detalhes do curso
```

### Autenticadas

```
GET  /auth/logout               # Fazer logout
GET  /meus-cursos               # Meus cursos
POST /curso/<id>/inscrever      # Se inscrever
GET  /curso/<id>/aulas          # Assistir aulas
GET  /api/aula/<id>             # Carregar aula (JSON)
```

### Administrativas

```
GET  /admin/dashboard           # Dashboard
GET  /admin/cursos              # Lista de cursos
GET  /admin/curso/novo          # Formulário novo curso
POST /admin/curso/novo          # Criar curso
GET  /admin/curso/<id>/editar   # Formulário editar
POST /admin/curso/<id>/editar   # Atualizar curso
GET  /admin/curso/<id>/aulas    # Gerenciar aulas
POST /admin/curso/<id>/aulas    # Adicionar aula
GET  /admin/aula/<id>/editar    # Editar aula
POST /admin/aula/<id>/editar    # Atualizar aula
POST /admin/aula/<id>/deletar   # Deletar aula
POST /admin/curso/<id>/deletar  # Deletar curso
```

## ⚙️ Configuração

### config.py

```python
class Config:                   # Base para todas
    SECRET_KEY                  # Chave para sessões
    SQLALCHEMY_DATABASE_URI     # URL do banco
    SQLALCHEMY_TRACK_MODIFICATIONS
    PERMANENT_SESSION_LIFETIME
    SESSION_COOKIE_SECURE
    SESSION_COOKIE_HTTPONLY
    SESSION_COOKIE_SAMESITE

class DevelopmentConfig(Config):
    DEBUG = True                # Modo debug ativo

class ProductionConfig(Config):
    DEBUG = False               # Modo debug desativo
    SESSION_COOKIE_SECURE = True # Requer HTTPS

class TestingConfig(Config):
    TESTING = True              # Modo teste
    DATABASE em memória
```

## 🔄 Factory Pattern

O arquivo `app/__init__.py` implementa o **Application Factory Pattern**:

```python
def create_app(config_name='development'):
    app = Flask(__name__)
    
    # Carregar configurações
    app.config.from_object(config[config_name])
    
    # Inicializar extensões
    db.init_app(app)
    login_manager.init_app(app)
    
    # Registrar blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(public_bp)
    app.register_blueprint(admin_bp)
    
    # Criar tabelas
    with app.app_context():
        db.create_all()
    
    return app
```

**Vantagens:**
- Facilita testes
- Permite múltiplas instâncias da app
- Código mais limpo e modular

## 🧪 Padrões de Código

### Blueprints

Cada módulo de rotas é um Blueprint:

```python
# auth.py
auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    ...
```

### Decorators

```python
# Autenticação obrigatória
@login_required

# Role de admin
@admin_required

# Tratamento de erros
@app.errorhandler(404)
```

### Validações

```python
# Frontend: HTML5 validation
<input type="email" required>

# Backend: Python validation
if not email or not senha:
    flash('Campo obrigatório', 'error')
    
if not validar_email(email):
    flash('Email inválido', 'error')
```

## 📊 Fluxo de Dados

```
Browser (User)
    ↓
HTTP Request
    ↓
Flask Router (routes/)
    ↓
View Function (Logic)
    ↓
Models (SQLAlchemy)
    ↓
SQLite Database
    ↓
(retorna na ordem inversa)
    ↓
Template (Jinja2)
    ↓
HTML/CSS/JS
    ↓
Browser (Rendered)
```

## 🚀 Performance

### Otimizações Implementadas

1. **Paginação**: 12 cursos por página
2. **Índices**: Email de User é único/indexado
3. **Lazy Loading**: Relações de modelo lazy
4. **Session Caching**: Flask-Login cacheia usuário
5. **Static Files**: CSS/JS servidos pelo Flask/Nginx

### Possíveis Melhorias

1. Cache com Redis
2. CDN para arquivos estáticos
3. Compressão Gzip
4. Query optimization com EXPLAIN
5. Async tasks com Celery

## 🔧 Extensibilidade

### Como Adicionar Nova Funcionalidade

1. **Criar modelo** em `models.py`
2. **Criar migração** com Alembic (futuro)
3. **Criar rotas** em novo arquivo `routes/nova_rota.py`
4. **Registrar blueprint** em `app/__init__.py`
5. **Criar templates** em `templates/`
6. **Testes** em novo arquivo `tests/test_nova.py`

### Exemplo: Adicionar Certificados

```python
# models.py
class Certificado(db.Model):
    id
    usuario_id
    curso_id
    data_emissao
    
# routes/certificado.py
certificado_bp = Blueprint('certificado', __name__)

@certificado_bp.route('/certificado/<id>')
@login_required
def ver_certificado(id):
    ...

# app/__init__.py
app.register_blueprint(certificado_bp)
```

## 📚 Stack Técnico Completo

| Camada | Tecnologia | Versão |
|--------|------------|---------|
| **Backend** | Flask | 2.3.3 |
| **ORM** | SQLAlchemy | 3.0.5 |
| **Autenticação** | Flask-Login | 0.6.2 |
| **Banco** | SQLite | 3.x |
| **Frontend** | HTML5/CSS3/JS | Vanilla |
| **Templating** | Jinja2 | 3.x |
| **Task Runner** | Flask CLI | Built-in |

## 🎯 Princípios de Design

1. **DRY** (Don't Repeat Yourself)
   - Template base herda em todos
   - Helpers reutilizáveis

2. **KISS** (Keep It Simple, Stupid)
   - Sem frameworks complexos de frontend
   - Código claro e direto

3. **SOLID**
   - Single Responsibility: cada rota tem propósito único
   - Open/Closed: fácil estender
   - Dependency Inversion: factory pattern

4. **Separation of Concerns**
   - Models: dados
   - Routes: lógica
   - Templates: apresentação
   - Static: frontend

---

**Arquitetura desenvolvida para ser:** clara, manutenível e escalável! 🏗️
