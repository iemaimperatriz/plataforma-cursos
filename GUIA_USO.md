# GUIA DE USO - Campus Rural

## 🚀 Começando Rápido

### Passo 1: Instalar Dependências

```bash
pip install -r requirements.txt
```

### Passo 2: Iniciar a Aplicação

```bash
python run.py
```

### Passo 3: Acessar a Plataforma

Abra seu navegador e acesse: **http://localhost:5000**

### Passo 4: Popular com Dados de Teste (Opcional)

Abra outro terminal e execute:

```bash
python run.py seed-db
```

Isso criará:
- **Admin**: `admin@example.com` / `admin123`
- **4 cursos de exemplo**

---

## 👤 Fluxo de Usuário Normal

### 1. Visitar a Plataforma
- Acesse http://localhost:5000
- Veja todos os cursos disponíveis

### 2. Registrar-se
- Clique em "Registrar"
- Preencha nome, email e senha
- Confirme a senha

### 3. Fazer Login
- Clique em "Login"
- Digite seu email e senha
- Clique em "Entrar"

### 4. Navegar Cursos
- Na página inicial, veja todos os cursos
- Use a busca para encontrar por título
- Filtre por categoria
- Clique em "Ver Detalhes" para mais informações

### 5. Se Inscrever em um Curso
- Na página de detalhes, clique "Se Inscrever Agora"
- Confirme a inscrição

### 6. Assistir Aulas
- Acesse "Meus Cursos"
- Clique em "Continuar Aprendizado"
- Assista as aulas na ordem

---

## 👨‍💼 Fluxo de Administrador

### 1. Fazer Login como Admin
- Email: `admin@example.com`
- Senha: `admin123`

### 2. Acessar Dashboard
- Clique em "Admin" na barra de navegação
- Veja estatísticas da plataforma

### 3. Criar um Novo Curso
- Clique em "Admin" > "Novo Curso"
- Preencha:
  - **Título**: Nome do curso
  - **Descrição**: Descrição detalhada
  - **Categoria**: Ex: Horticultura, Pecuária
  - **Nível**: Iniciante, Intermediário ou Avançado
  - **Duração**: Em horas
- Clique "Criar Curso"

### 4. Adicionar Aulas ao Curso
- No curso criado, clique "Gerenciar Aulas"
- Preencha:
  - **Título da Aula**: Nome da aula
  - **Descrição**: Breve descrição (opcional)
  - **Conteúdo HTML**: O conteúdo da aula em HTML
  - **URL do Vídeo**: Link embed do YouTube (opcional)
- Clique "Adicionar Aula"

### 5. Editar Curso/Aula
- Acesse "Admin" > "Cursos"
- Clique "Editar" na aula ou curso desejado
- Modifique as informações
- Clique "Salvar Alterações"

### 6. Deletar Curso/Aula
- Na listagem, clique "Deletar"
- Confirme a exclusão

---

## 📝 Exemplo de Conteúdo HTML para Aula

Ao adicionar uma aula, você pode usar HTML para formatar o conteúdo:

```html
<h2>Introdução ao Cultivo Orgânico</h2>

<p>Nesta aula aprenderemos os fundamentos do cultivo orgânico de hortaliças.</p>

<h3>Pontos Principais:</h3>
<ul>
  <li>Sem uso de agrotóxicos</li>
  <li>Sustentabilidade ambiental</li>
  <li>Maior valor nutricional</li>
</ul>

<h3>Técnicas Básicas:</h3>
<ol>
  <li>Preparação do solo</li>
  <li>Plantio das sementes</li>
  <li>Cuidados diários</li>
  <li>Colheita</li>
</ol>

<blockquote>
  <p>"A agricultura orgânica é mais que uma técnica, é uma filosofia de respeito à natureza."</p>
</blockquote>

<img src="https://exemplo.com/imagem.jpg" alt="Cultivo de hortaliças">
```

---

## 🎥 Adicionar Vídeos

Para adicionar vídeos de YouTube:

1. Acesse o vídeo no YouTube
2. Clique em "Compartilhar" > "Incorporar"
3. Copie a URL do iframe (normalmente começa com `https://www.youtube.com/embed/`)
4. Cole no campo "URL do Vídeo" ao criar/editar uma aula

**Exemplo:**
```
https://www.youtube.com/embed/dQw4w9WgXcQ
```

---

## 🔑 Gerenciar Usuários

### Ver Todos os Usuários

Para acessar a lista de usuários, use o terminal:

```python
from app import create_app, db
from app.models import User

app = create_app()
with app.app_context():
    usuarios = User.query.all()
    for user in usuarios:
        print(f"ID: {user.id}, Nome: {user.nome}, Email: {user.email}, Admin: {user.eh_admin}")
```

### Tornar um Usuário Admin

```python
from app import create_app, db
from app.models import User

app = create_app()
with app.app_context():
    user = User.query.filter_by(email="email@example.com").first()
    if user:
        user.eh_admin = True
        db.session.commit()
        print(f"{user.nome} agora é administrador!")
```

### Deletar um Usuário

```python
from app import create_app, db
from app.models import User

app = create_app()
with app.app_context():
    user = User.query.filter_by(email="email@example.com").first()
    if user:
        db.session.delete(user)
        db.session.commit()
        print(f"{user.nome} foi deletado!")
```

---

## 🐛 Resetar o Banco de Dados

Se algo der errado, você pode resetar tudo:

```bash
# 1. Delete o arquivo do banco
rm plataforma_cursos.db

# 2. Reinicie a aplicação
python run.py

# 3. (Opcional) Popule com dados de teste
python run.py seed-db
```

---

## ⚙️ Configurações Importantes

### Alterar a Porta

No arquivo `run.py`, mude a linha final:

```python
# Padrão: porta 5000
app.run(debug=True, host='0.0.0.0', port=5000)

# Para porta diferente:
app.run(debug=True, host='0.0.0.0', port=8000)
```

### Desativar Debug em Produção

No arquivo `config.py`:

```python
class ProductionConfig(Config):
    DEBUG = False
    TESTING = False
```

### Alterar Chave Secreta

Na aplicação, defina uma variável de ambiente:

```bash
# Linux/macOS
export SECRET_KEY="sua_chave_muito_secreta_aqui"

# Windows
set SECRET_KEY=sua_chave_muito_secreta_aqui
```

---

## 📊 Estatísticas e Monitoramento

### Verificar Inscrições

```python
from app import create_app, db
from app.models import Inscricao

app = create_app()
with app.app_context():
    total = Inscricao.query.count()
    print(f"Total de inscrições: {total}")
    
    # Por curso
    from app.models import Curso
    for curso in Curso.query.all():
        print(f"{curso.titulo}: {len(curso.inscricoes)} inscritos")
```

### Cursos Mais Populares

```python
from app import create_app
from app.models import Curso

app = create_app()
with app.app_context():
    cursos = Curso.query.order_by(Curso.id.desc()).all()
    for curso in sorted(cursos, key=lambda c: len(c.inscricoes), reverse=True):
        print(f"{curso.titulo}: {len(curso.inscricoes)} inscritos")
```

---

## 💡 Dicas e Boas Práticas

1. **Sempre use descrições detalhadas** nos cursos para melhor SEO
2. **Organize as aulas em ordem lógica** - a ordem importa!
3. **Use nomes informativos** para categorias (ex: "Horticultura", "Pecuária", "Solo")
4. **Adicione vídeos quando possível** - vídeos aumentam o engajamento
5. **Revise regularmente** o conteúdo das aulas
6. **Backup do banco** periodicamente antes de fazer mudanças grandes

---

## ❓ Perguntas Frequentes

**P: Como adicionar imagens nas aulas?**
R: Use HTML na aula:
```html
<img src="https://url-da-imagem.com/imagem.jpg" alt="Descrição">
```

**P: Posso editar um curso após criá-lo?**
R: Sim! Acesse "Admin" > "Cursos" e clique em "Editar"

**P: Os usuários podem deletar suas contas?**
R: Atualmente não. Você como admin pode deletar via código Python (veja acima)

**P: Posso usar a plataforma sem internet?**
R: Sim, mas o YouTube embed não funcionará (se houver vídeos)

---

**Divirta-se criando conteúdo educativo! 🌾📚**
