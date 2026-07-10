# GUIA DE DESENVOLVIMENTO - Campus Rural

Documentação para desenvolvedores que desejam manter, expandir ou entender o código da plataforma.

## 🎯 Princípios de Código

### 1. Nomes Claros e Descritivos

❌ **Evite:**
```python
def proc(u, c):
    return Inscricao.query.filter_by(usuario_id=u, curso_id=c).first()

def sv(data):
    db.session.add(data)
    db.session.commit()
```

✅ **Prefira:**
```python
def usuario_esta_inscrito(usuario_id, curso_id):
    return Inscricao.query.filter_by(
        usuario_id=usuario_id,
        curso_id=curso_id
    ).first() is not None

def salvar_modelo(modelo):
    db.session.add(modelo)
    db.session.commit()
```

### 2. Comentários Significativos

❌ **Evite:**
```python
# Adicionar usuário
db.session.add(user)
db.session.commit()
```

✅ **Prefira:**
```python
# Persistir novo usuário no banco e confirmar transação
db.session.add(user)
db.session.commit()
```

### 3. DRY - Don't Repeat Yourself

❌ **Evite:**
```python
# Em admin.py
curso = Curso.query.get_or_404(curso_id)
if curso.criador_id != current_user.id and not current_user.eh_admin:
    flash('Sem permissão', 'error')
    return redirect(url_for('public.index'))

# Em outra função
aula = Aula.query.get_or_404(aula_id)
if aula.curso.criador_id != current_user.id and not current_user.eh_admin:
    flash('Sem permissão', 'error')
    return redirect(url_for('public.index'))
```

✅ **Prefira:**
```python
def verificar_permissao_editar_curso(curso_id):
    """Verifica se usuário tem permissão para editar curso"""
    curso = Curso.query.get_or_404(curso_id)
    
    if curso.criador_id != current_user.id and not current_user.eh_admin:
        flash('Você não tem permissão para editar este curso.', 'error')
        return None
    
    return curso

# Em admin.py
curso = verificar_permissao_editar_curso(curso_id)
if not curso:
    return redirect(url_for('public.index'))
```

## 🔒 Segurança

### Sempre Validar Entrada

```python
# Routes/admin.py
@admin_bp.route('/curso/novo', methods=['POST'])
@login_required
@admin_required
def novo_curso():
    # ✅ Validar todos os dados
    titulo = request.form.get('titulo', '').strip()  # Remove espaços
    duracao_horas = request.form.get('duracao_horas', 0, type=int)  # Converter tipo
    
    # ✅ Verificar campos obrigatórios
    if not titulo or not descricao:
        flash('Campos obrigatórios não preenchidos', 'error')
        return redirect(url_for('admin.novo_curso'))
    
    # ✅ Validar dados específicos
    if duracao_horas <= 0:
        flash('Duração deve ser maior que 0', 'error')
        return redirect(url_for('admin.novo_curso'))
    
    # ✅ Validar duplicação
    if Curso.query.filter_by(titulo=titulo).first():
        flash('Já existe curso com este título', 'error')
        return redirect(url_for('admin.novo_curso'))
    
    # ✅ Validar permissão (importante!)
    if not current_user.eh_admin:
        flash('Sem permissão', 'error')
        return redirect(url_for('public.index'))
```

### Sanitizar Dados do Usuário

```python
# ✅ Bom
email = request.form.get('email', '').strip().lower()
nome = escape(request.form.get('nome', ''))  # Para HTML

# ❌ Evitar
email = request.form.get('email')  # Pode ter espaços
nome = request.form.get('nome')    # Pode ser None
```

### Sempre Usar Prepared Statements

SQLAlchemy já usa por padrão:

```python
# ✅ Seguro (SQLAlchemy)
User.query.filter_by(email=email).first()

# ❌ Nunca use string concatenation (SQL injection!)
db.execute(f"SELECT * FROM users WHERE email='{email}'")
```

## 📋 Padrões de Código

### Função de Rota

```python
@blueprint_name.route('/rota/<parametro>', methods=['GET', 'POST'])
@login_required  # Se exigir autenticação
@admin_required  # Se exigir admin
def nome_descritivo_da_funcao(parametro):
    """
    Descrição clara do que a função faz
    
    Args:
        parametro: O que é
    
    Returns:
        O que retorna
    """
    # 1. Validar e processar entrada
    if request.method == 'POST':
        dados = request.form.get('campo').strip()
        
        # 2. Validações
        if not dados:
            flash('Campo obrigatório', 'error')
            return redirect(url_for('rota.anterior'))
        
        # 3. Lógica de negócio
        try:
            modelo = Modelo(atributo=dados)
            db.session.add(modelo)
            db.session.commit()
            flash('Sucesso!', 'success')
        except Exception as e:
            db.session.rollback()
            flash('Erro ao processar', 'error')
            app.logger.error(f"Erro: {e}")
        
        # 4. Redirecionar
        return redirect(url_for('rota.anterior'))
    
    # 5. GET request - renderizar template
    return render_template('template.html', dados=dados)
```

### Modelo de Dados

```python
class ModeloExemplo(db.Model):
    """Descrição do modelo"""
    
    __tablename__ = 'modelo_exemplo'  # Nome explícito da tabela
    
    # Campos
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False, index=True)  # index=True se for buscar
    email = db.Column(db.String(120), unique=True, nullable=False)
    ativo = db.Column(db.Boolean, default=True)
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relacionamentos
    relacionamento = db.relationship('OutroModelo', back_populates='inverso')
    
    # Constraints (se não usando relationship)
    __table_args__ = (
        db.UniqueConstraint('email', 'nome', name='unique_email_nome'),
    )
    
    def __repr__(self):
        return f'<ModeloExemplo {self.nome}>'
    
    # Métodos de negócio
    def metodo_importante(self):
        """Descrição do método"""
        return self.nome.upper()
```

### Template

```html
{% extends "base.html" %}

{% block titulo %}Título da Página{% endblock %}

{% block conteudo %}
<div class="container">
    <!-- Estrutura semântica HTML5 -->
    <header>
        <h1>Título</h1>
    </header>
    
    <main>
        <!-- Usar classes CSS existentes -->
        <div class="seu-componente">
            <!-- Escapar variáveis por padrão -->
            {{ variavel }}
            
            <!-- Usar filtros Jinja2 -->
            {{ data|strftime('%d/%m/%Y') }}
            
            <!-- Loops -->
            {% for item in items %}
                <p>{{ item.nome }}</p>
            {% else %}
                <p>Nenhum item</p>
            {% endfor %}
        </div>
    </main>
</div>
{% endblock %}
```

## 🧪 Testes

### Exemplo de Teste Unitário

```python
# tests/test_models.py
import unittest
from app import create_app, db
from app.models import User

class UserTestCase(unittest.TestCase):
    def setUp(self):
        """Preparar para cada teste"""
        self.app = create_app('testing')
        self.client = self.app.test_client()
        
        with self.app.app_context():
            db.create_all()
    
    def tearDown(self):
        """Limpar após cada teste"""
        with self.app.app_context():
            db.session.remove()
            db.drop_all()
    
    def test_criar_usuario(self):
        """Testa criação de usuário"""
        user = User(nome='Test', email='test@example.com')
        user.set_password('senha123')
        
        self.assertEqual(user.nome, 'Test')
        self.assertTrue(user.check_password('senha123'))
        self.assertFalse(user.check_password('senha_errada'))
    
    def test_email_unico(self):
        """Testa constraint de email único"""
        user1 = User(nome='User1', email='test@example.com')
        user1.set_password('senha123')
        db.session.add(user1)
        db.session.commit()
        
        user2 = User(nome='User2', email='test@example.com')
        user2.set_password('senha123')
        db.session.add(user2)
        
        # Deve lançar erro
        with self.assertRaises(Exception):
            db.session.commit()

if __name__ == '__main__':
    unittest.main()
```

### Exemplo de Teste de Rota

```python
# tests/test_routes.py
def test_homepage_acessivel(self):
    """Testa se homepage é acessível"""
    response = self.client.get('/')
    self.assertEqual(response.status_code, 200)
    self.assertIn(b'Campus Rural', response.data)

def test_login_requerido(self):
    """Testa se rota protegida redireciona"""
    response = self.client.get('/meus-cursos')
    self.assertEqual(response.status_code, 302)  # Redirect
    self.assertIn('/auth/login', response.location)
```

## 🐛 Debug

### Usar Logger

```python
import logging

logger = logging.getLogger(__name__)

try:
    # Código
    pass
except Exception as e:
    logger.error(f"Erro ao processar: {e}", exc_info=True)
    flash('Erro ao processar', 'error')
```

### Modo Debug

```python
# Em run.py
if __name__ == '__main__':
    # Debug ativo mostra stack trace completo
    app.run(debug=True, host='0.0.0.0', port=5000)
```

### Debugger

```python
# Adicionar breakpoint em qualquer lugar
import pdb; pdb.set_trace()

# Em Python 3.7+
breakpoint()  # Para imediatamente e abre debugger
```

## 📈 Performance

### Query Optimization

```python
# ❌ N+1 Query Problem
cursos = Curso.query.all()
for curso in cursos:
    print(curso.criador.nome)  # Query por cada curso!

# ✅ Eager Loading
cursos = Curso.query.options(
    db.joinedload(Curso.criador)
).all()
for curso in cursos:
    print(curso.criador.nome)  # Sem queries adicionais
```

### Paginação

```python
# ✅ Sempre paginar grandes datasets
page = request.args.get('page', 1, type=int)
pagina_obj = Curso.query.paginate(page=page, per_page=12)

# Usar em template
{{ pagina_obj.items }}  # Items da página atual
{{ pagina_obj.pages }}  # Total de páginas
{{ pagina_obj.has_prev }} / {{ pagina_obj.has_next }}
```

### Índices

```python
# ✅ Criar índices para campos muito buscados
class User(db.Model):
    email = db.Column(db.String(120), unique=True, index=True)
    nome = db.Column(db.String(120), index=True)

class Curso(db.Model):
    categoria = db.Column(db.String(100), index=True)
```

## 🎨 CSS

### Convenções

```css
/* ✅ Bem Organizado */

/* ============================================
   SEÇÃO
   ============================================ */

.classe-pai {
    propriedade: valor;
}

.classe-pai-filha {
    propriedade: valor;
}

/* Usar variáveis CSS */
:root {
    --cor-principal: #27ae60;
    --cor-secundaria: #f39c12;
}

.botao {
    background-color: var(--cor-principal);
}
```

### Responsividade

```css
/* ✅ Mobile First */

/* Estilos base (mobile) */
.classe {
    width: 100%;
}

/* Tablets e acima */
@media (min-width: 768px) {
    .classe {
        width: 50%;
    }
}

/* Desktop */
@media (min-width: 1024px) {
    .classe {
        width: 25%;
    }
}
```

## 🚀 Checklist para Novas Features

- [ ] Criar modelo em `models.py`
- [ ] Criar rotas em `routes/`
- [ ] Registrar blueprint em `app/__init__.py`
- [ ] Criar templates HTML
- [ ] Adicionar CSS se necessário
- [ ] Adicionar JavaScript se necessário
- [ ] Validar entrada e saída
- [ ] Adicionar tratamento de erros
- [ ] Escrever documentação
- [ ] Testar manualmente
- [ ] Testar em mobile
- [ ] Fazer code review

## 📚 Recursos Úteis

- [Flask Documentation](https://flask.palletsprojects.com/)
- [SQLAlchemy ORM](https://docs.sqlalchemy.org/)
- [Jinja2 Templates](https://jinja.palletsprojects.com/)
- [Flask-Login](https://flask-login.readthedocs.io/)
- [Python PEP 8 Style Guide](https://www.python.org/dev/peps/pep-0008/)

## 🎓 Exemplo Completo: Adicionar Sistema de Comentários

### 1. Criar Modelo

```python
# models.py
class Comentario(db.Model):
    __tablename__ = 'comentarios'
    
    id = db.Column(db.Integer, primary_key=True)
    texto = db.Column(db.Text, nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    aula_id = db.Column(db.Integer, db.ForeignKey('aulas.id'), nullable=False)
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    
    usuario = db.relationship('User')
    aula = db.relationship('Aula', back_populates='comentarios')
    
    def __repr__(self):
        return f'<Comentario {self.id}>'

# models.py - adicionar a Aula
class Aula(db.Model):
    # ... campos existentes ...
    comentarios = db.relationship('Comentario', cascade='all, delete-orphan')
```

### 2. Criar Rotas

```python
# routes/comentarios.py
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import Comentario, Aula

comentario_bp = Blueprint('comentario', __name__)

@comentario_bp.route('/aula/<int:aula_id>/comentario', methods=['POST'])
@login_required
def adicionar_comentario(aula_id):
    aula = Aula.query.get_or_404(aula_id)
    texto = request.form.get('texto', '').strip()
    
    if not texto:
        return jsonify({'erro': 'Comentário vazio'}), 400
    
    comentario = Comentario(
        texto=texto,
        usuario_id=current_user.id,
        aula_id=aula_id
    )
    
    db.session.add(comentario)
    db.session.commit()
    
    return jsonify({
        'sucesso': True,
        'autor': current_user.nome,
        'texto': texto
    })
```

### 3. Registrar em __init__.py

```python
# app/__init__.py
from app.routes import comentario_bp
app.register_blueprint(comentario_bp)
```

### 4. Template HTML

```html
<!-- templates/public/assistir_aulas.html -->
<div id="comentarios">
    <h3>Comentários</h3>
    
    <form id="form-comentario" method="POST" 
          action="{{ url_for('comentario.adicionar_comentario', aula_id=aula.id) }}">
        <textarea name="texto" required></textarea>
        <button type="submit">Comentar</button>
    </form>
    
    <div id="lista-comentarios">
        <!-- Comentários carregados via JS -->
    </div>
</div>
```

---

**Código limpo, bem estruturado e fácil de manter! ✨**
