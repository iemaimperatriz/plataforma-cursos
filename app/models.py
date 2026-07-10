"""
Modelos de dados da aplicação
"""
from app import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime


class User(UserMixin, db.Model):
    """Modelo para usuários"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    senha_hash = db.Column(db.String(255), nullable=False)
    eh_super_admin = db.Column(db.Boolean, default=False)
    eh_admin = db.Column(db.Boolean, default=False)
    ativo = db.Column(db.Boolean, default=True)
    criado_por_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    data_atualizacao = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relacionamentos
    inscricoes = db.relationship('Inscricao', back_populates='usuario', cascade='all, delete-orphan')
    cursos_criados = db.relationship('Curso', back_populates='criador', cascade='all, delete-orphan')
    usuarios_criados = db.relationship('User', remote_side=[id], backref='criador_admin', cascade='all, delete-orphan', single_parent=True)
    
    def set_password(self, senha):
        """Define a senha com hash"""
        self.senha_hash = generate_password_hash(senha)
    
    def check_password(self, senha):
        """Verifica se a senha está correta"""
        return check_password_hash(self.senha_hash, senha)
    
    def esta_inscrito(self, curso_id):
        """Verifica se o usuário está inscrito em um curso"""
        return Inscricao.query.filter_by(
            usuario_id=self.id,
            curso_id=curso_id
        ).first() is not None
    
    def __repr__(self):
        return f'<User {self.email}>'


class Curso(db.Model):
    """Modelo para cursos"""
    __tablename__ = 'cursos'
    
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(200), nullable=False)
    descricao = db.Column(db.Text, nullable=False)
    conteudo_html = db.Column(db.Text, nullable=True)
    categoria = db.Column(db.String(100), nullable=False)
    duracao_horas = db.Column(db.Integer, nullable=False)
    nivel = db.Column(db.String(50), default='iniciante')  # iniciante, intermediario, avancado
    imagem_url = db.Column(db.String(255), nullable=True)
    ativo = db.Column(db.Boolean, default=True)
    criador_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    data_atualizacao = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relacionamentos
    criador = db.relationship('User', back_populates='cursos_criados')
    inscricoes = db.relationship('Inscricao', back_populates='curso', cascade='all, delete-orphan')
    aulas = db.relationship('Aula', back_populates='curso', cascade='all, delete-orphan')
    
    @property
    def total_inscritos(self):
        """Retorna o total de inscritos"""
        return len(self.inscricoes)
    
    @property
    def total_aulas(self):
        """Retorna o total de aulas"""
        return len(self.aulas)
    
    def __repr__(self):
        return f'<Curso {self.titulo}>'


class Aula(db.Model):
    """Modelo para aulas dentro de um curso"""
    __tablename__ = 'aulas'
    
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(200), nullable=False)
    descricao = db.Column(db.Text, nullable=True)
    conteudo_html = db.Column(db.Text, nullable=False)
    video_url = db.Column(db.String(255), nullable=True)  # URL do YouTube ou outro
    ordem = db.Column(db.Integer, nullable=False)
    curso_id = db.Column(db.Integer, db.ForeignKey('cursos.id'), nullable=False)
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relacionamentos
    curso = db.relationship('Curso', back_populates='aulas')
    
    def __repr__(self):
        return f'<Aula {self.titulo}>'


class Inscricao(db.Model):
    """Modelo para inscrições de usuários em cursos"""
    __tablename__ = 'inscricoes'
    
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    curso_id = db.Column(db.Integer, db.ForeignKey('cursos.id'), nullable=False)
    data_inscricao = db.Column(db.DateTime, default=datetime.utcnow)
    progresso = db.Column(db.Integer, default=0)  # Percentual de progresso
    ativo = db.Column(db.Boolean, default=True)
    
    # Relacionamentos
    usuario = db.relationship('User', back_populates='inscricoes')
    curso = db.relationship('Curso', back_populates='inscricoes')
    aulas_completas = db.relationship('AulaCompleta', back_populates='inscricao', cascade='all, delete-orphan')
    
    __table_args__ = (db.UniqueConstraint('usuario_id', 'curso_id', name='unique_inscricao'),)
    
    def calcular_progresso(self):
        """Calcula o percentual de progresso baseado nas aulas completas"""
        total_aulas = len(self.curso.aulas)
        if total_aulas == 0:
            return 0
        
        aulas_concluidas = len(self.aulas_completas)
        progresso = int((aulas_concluidas / total_aulas) * 100)
        return progresso
    
    def __repr__(self):
        return f'<Inscricao {self.usuario_id} - {self.curso_id}>'


class AulaCompleta(db.Model):
    """Modelo para rastrear aulas completas pelo usuário"""
    __tablename__ = 'aulas_completas'
    
    id = db.Column(db.Integer, primary_key=True)
    inscricao_id = db.Column(db.Integer, db.ForeignKey('inscricoes.id'), nullable=False)
    aula_id = db.Column(db.Integer, db.ForeignKey('aulas.id'), nullable=False)
    data_conclusao = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relacionamentos
    inscricao = db.relationship('Inscricao', back_populates='aulas_completas')
    aula = db.relationship('Aula')
    
    __table_args__ = (db.UniqueConstraint('inscricao_id', 'aula_id', name='unique_aula_completa'),)
    
    def __repr__(self):
        return f'<AulaCompleta inscricao={self.inscricao_id} aula={self.aula_id}>'


class Certificado(db.Model):
    """Modelo para certificados de conclusão de cursos"""
    __tablename__ = 'certificados'
    
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    curso_id = db.Column(db.Integer, db.ForeignKey('cursos.id'), nullable=False)
    inscricao_id = db.Column(db.Integer, db.ForeignKey('inscricoes.id'), nullable=False)
    numero_certificado = db.Column(db.String(50), unique=True, nullable=False, index=True)
    data_emissao = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relacionamentos
    usuario = db.relationship('User')
    curso = db.relationship('Curso')
    inscricao = db.relationship('Inscricao')
    
    def __repr__(self):
        return f'<Certificado {self.numero_certificado}>'


class SiteConfig(db.Model):
    """Modelo para configurações do site"""
    __tablename__ = 'site_config'
    
    id = db.Column(db.Integer, primary_key=True)
    # Banner Hero
    banner_titulo = db.Column(db.String(200), default='Educação para o Campo')
    banner_subtitulo = db.Column(db.Text, default='Aprenda técnicas modernas de agricultura, pecuária e agroecologia')
    banner_cor_primaria = db.Column(db.String(7), default='#4CAF50')  # Verde
    banner_cor_secundaria = db.Column(db.String(7), default='#CDDC39')  # Amarelo
    banner_icone = db.Column(db.String(50), default='fa-leaf')
    banner_texto_botao = db.Column(db.String(100), default='Explorar Cursos ↓')
    # Outros
    data_atualizacao = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return '<SiteConfig>'
