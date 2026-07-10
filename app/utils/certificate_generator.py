"""
Gerador de certificados em PDF usando ReportLab
"""
import os
from datetime import datetime
from reportlab.lib.pagesizes import landscape, A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch, cm
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


def gerar_certificado_pdf(usuario_nome, curso_titulo, numero_certificado, data_emissao):
    """
    Gera um certificado em PDF na memória com design moderno e profissional
    
    Args:
        usuario_nome: Nome do usuário que completou o curso
        curso_titulo: Título do curso
        numero_certificado: Número único do certificado
        data_emissao: Data de emissão (datetime object)
    
    Returns:
        BytesIO: Buffer contendo o PDF ou None se falhar
    """
    try:
        from io import BytesIO
        
        # Configurar página em paisagem (landscape)
        width, height = landscape(A4)
        
        # Criar PDF em memória
        pdf_buffer = BytesIO()
        c = canvas.Canvas(pdf_buffer, pagesize=landscape(A4))
        
        # Cores profissionais - Paleta moderna
        cor_ouro = HexColor('#D4AF37')
        cor_verde_escuro = HexColor('#1B5E20')
        cor_verde_claro = HexColor('#2E7D32')
        cor_cinza_escuro = HexColor('#2C3E50')
        cor_cinza_claro = HexColor('#F5F5F5')
        cor_branco = HexColor('#FFFFFF')
        
        # ============ Fundo cinza claro moderno ============
        c.setFillColor(cor_cinza_claro)
        c.rect(0, 0, width, height, fill=1, stroke=0)
        
        # ============ Header superior com degradê (simulado com retângulos) ============
        header_height = 2.2*cm
        
        # Retângulo verde escuro na parte superior
        c.setFillColor(cor_verde_escuro)
        c.rect(0, height - header_height, width, header_height, fill=1, stroke=0)
        
        # Faixa ouro decorativa
        c.setFillColor(cor_ouro)
        c.rect(0, height - header_height - 0.15*cm, width, 0.15*cm, fill=1, stroke=0)
        
        # ============ Decoração lateral esquerda (triângulo/forma) ============
        # Bloco verde claro na lateral esquerda
        c.setFillColor(HexColor('#E8F5E9'))
        c.rect(0, 0, 0.8*cm, height, fill=1, stroke=0)
        
        # ============ Borda elegante ============
        c.setLineWidth(1.5)
        c.setStrokeColor(cor_ouro)
        c.rect(0.5*cm, 1*cm, width - 1*cm, height - 1.5*cm)
        
        # ============ Linha decorativa no rodapé ============
        c.setLineWidth(0.5)
        c.setStrokeColor(cor_verde_escuro)
        c.line(2*cm, 1.5*cm, width - 2*cm, 1.5*cm)
        
        # ============ Cabeçalho Moderno ============
        y_cabecalho = height - 1.2*cm
        
        c.setFont("Helvetica-Bold", 12)
        c.setFillColor(cor_branco)
        c.drawCentredString(width/2, y_cabecalho, "CAMPUS RURAL • CERTIFICADO DE CONCLUSÃO")
        
        # ============ Ícone/Símbolo (círculo decorativo) ============
        icon_x = width/2 - 0.25*cm
        icon_y = height - 3.5*cm
        
        c.setFillColor(cor_ouro)
        c.circle(icon_x, icon_y, 0.3*cm, fill=1, stroke=0)
        
        # ============ Título Principal Moderno ============
        y_titulo = height - 4.8*cm
        
        c.setFont("Helvetica-Bold", 48)
        c.setFillColor(cor_verde_escuro)
        c.drawCentredString(width/2, y_titulo, "CERTIFICADO")
        
        # Underline decorativo
        c.setLineWidth(2)
        c.setStrokeColor(cor_ouro)
        c.line(width/2 - 4.5*cm, y_titulo - 0.7*cm, width/2 + 4.5*cm, y_titulo - 0.7*cm)
        
        # ============ Subtítulo ============
        y_subtitulo = y_titulo - 1.3*cm
        
        c.setFont("Helvetica", 12)
        c.setFillColor(cor_cinza_escuro)
        c.drawCentredString(width/2, y_subtitulo, "Certificamos que")
        
        # ============ NOME DO ALUNO - DESTAQUE ============
        y_nome = y_subtitulo - 1.5*cm
        
        c.setFont("Helvetica-Bold", 44)
        c.setFillColor(cor_verde_claro)
        c.drawCentredString(width/2, y_nome, usuario_nome.upper())
        
        # ============ Texto de conclusão ============
        y_conclusao = y_nome - 1.3*cm
        
        c.setFont("Helvetica", 11)
        c.setFillColor(cor_cinza_escuro)
        c.drawCentredString(width/2, y_conclusao, "completou com êxito o curso de")
        
        # ============ Caixa de destaque para o título do curso ============
        y_curso_box = y_conclusao - 1.8*cm
        
        # Fundo da caixa - aumentada para acomodar texto
        c.setFillColor(HexColor('#F9F9F9'))
        c.rect(1.5*cm, y_curso_box - 1.3*cm, width - 3*cm, 1.35*cm, fill=1, stroke=0)
        
        # Borda com cor
        c.setLineWidth(1)
        c.setStrokeColor(cor_ouro)
        c.rect(1.5*cm, y_curso_box - 1.3*cm, width - 3*cm, 1.35*cm, fill=0, stroke=1)
        
        # ============ Título do Curso na caixa ============
        c.setFont("Helvetica-Bold", 16)
        c.setFillColor(cor_verde_escuro)
        
        # Centro vertical da caixa
        altura_caixa = 1.35*cm
        centro_vertical_caixa = y_curso_box - 1.3*cm + altura_caixa / 2
        
        # Quebra de linhas se necessário
        if len(curso_titulo) > 85:
            palavras = curso_titulo.split()
            linhas = []
            linha_atual = ""
            for palavra in palavras:
                if len(linha_atual + palavra) <= 85:
                    linha_atual += palavra + " "
                else:
                    if linha_atual:
                        linhas.append(linha_atual.strip())
                    linha_atual = palavra + " "
            if linha_atual:
                linhas.append(linha_atual.strip())
            
            # Calcular altura total do texto
            num_linhas = len(linhas)
            espacamento_linha = 0.45*cm
            altura_total_texto = (num_linhas - 1) * espacamento_linha
            
            # Começar do ponto que centraliza tudo verticalmente
            y_texto_inicio = centro_vertical_caixa + altura_total_texto / 2
            for i, linha in enumerate(linhas):
                c.drawCentredString(width/2, y_texto_inicio - (i * espacamento_linha), linha)
        else:
            # Centralizar texto único verticalmente
            c.drawCentredString(width/2, centro_vertical_caixa, curso_titulo)
        
        # ============ Informações Oficiais em layout moderno ============
        y_info = y_curso_box - 2.3*cm
        
        # Traduzir data
        meses_pt = {
            'January': 'janeiro', 'February': 'fevereiro', 'March': 'março',
            'April': 'abril', 'May': 'maio', 'June': 'junho',
            'July': 'julho', 'August': 'agosto', 'September': 'setembro',
            'October': 'outubro', 'November': 'novembro', 'December': 'dezembro'
        }
        
        data_pt = data_emissao.strftime("%d de %B de %Y")
        for en, pt in meses_pt.items():
            data_pt = data_pt.replace(en, pt)
        
        # Duas colunas de informações
        col_left = width/4
        col_right = 3*width/4
        
        c.setFont("Helvetica", 9)
        c.setFillColor(cor_cinza_escuro)
        c.drawCentredString(col_left, y_info, "Emitido em")
        c.drawCentredString(col_left, y_info - 0.4*cm, data_pt)
        
        c.drawCentredString(col_right, y_info, "Nº do Certificado")
        c.drawCentredString(col_right, y_info - 0.4*cm, numero_certificado)
        
        # ============ Link de Validação Moderno ============
        y_validacao = y_info - 1.2*cm
        
        # Caixa com fundo colorido para validação
        c.setFillColor(HexColor('#E8F5E9'))
        c.rect(2*cm, y_validacao - 0.65*cm, width - 4*cm, 0.75*cm, fill=1, stroke=0)
        
        # Borda sutil
        c.setLineWidth(0.5)
        c.setStrokeColor(cor_verde_claro)
        c.rect(2*cm, y_validacao - 0.65*cm, width - 4*cm, 0.75*cm, fill=0, stroke=1)
        
        # Texto de validação
        c.setFont("Helvetica", 8)
        c.setFillColor(cor_cinza_escuro)
        c.drawCentredString(width/2, y_validacao - 0.1*cm, "Validar este certificado:")
        
        # URL com número do certificado
        c.setFont("Helvetica-Bold", 9)
        c.setFillColor(cor_verde_escuro)
        url_validacao = f"campusrural.com.br/validar-certificado?numero={numero_certificado}"
        c.drawCentredString(width/2, y_validacao - 0.38*cm, url_validacao)
        
        # ============ Assinaturas Modernas ============
        y_linha_sig = 2.8*cm
        
        # Fundo para área de assinaturas (mais sutil)
        c.setFillColor(HexColor('#FAFAFA'))
        c.rect(1.5*cm, y_linha_sig - 0.85*cm, width - 3*cm, 1*cm, fill=1, stroke=0)
        
        # Assinatura Esquerda
        x_esq = 3.5*cm
        c.setLineWidth(1.5)
        c.setStrokeColor(cor_verde_escuro)
        c.line(x_esq, y_linha_sig, x_esq + 3*cm, y_linha_sig)
        
        c.setFont("Helvetica-Bold", 9)
        c.setFillColor(cor_cinza_escuro)
        c.drawCentredString(x_esq + 1.5*cm, y_linha_sig - 0.55*cm, "Diretor de Cursos")
        
        # Assinatura Direita
        x_dir = width - 6.5*cm
        c.setLineWidth(1.5)
        c.setStrokeColor(cor_verde_escuro)
        c.line(x_dir, y_linha_sig, x_dir + 3*cm, y_linha_sig)
        
        c.setFont("Helvetica-Bold", 9)
        c.drawCentredString(x_dir + 1.5*cm, y_linha_sig - 0.55*cm, "Responsável")
        
        # ============ Rodapé Moderno ============
        c.setFont("Helvetica", 9)
        c.setFillColor(cor_verde_escuro)
        c.drawCentredString(width/2, 0.7*cm, "Campus Rural - Plataforma de Educação Digital")
        
        # Linha decorativa no rodapé
        c.setLineWidth(1)
        c.setStrokeColor(cor_ouro)
        c.line(2*cm, 1*cm, width - 2*cm, 1*cm)
        
        # Salvar PDF em memória
        c.save()
        
        # Voltar ao início do buffer
        pdf_buffer.seek(0)
        
        return pdf_buffer
        
    except Exception as e:
        print(f"Erro ao gerar certificado: {e}")
        return None


def criar_certificado_usuario(usuario, curso, inscricao):
    """
    Registra um certificado para um usuário que completou um curso.
    O PDF é gerado dinamicamente quando solicitado.
    
    Args:
        usuario: Objeto User
        curso: Objeto Curso
        inscricao: Objeto Inscricao
    
    Returns:
        Certificado: Objeto certificado criado ou None se falhar
    """
    from app import db
    from app.models import Certificado
    import uuid
    from datetime import datetime
    
    try:
        # Verificar se já existe certificado
        cert_existente = Certificado.query.filter_by(
            usuario_id=usuario.id,
            curso_id=curso.id
        ).first()
        
        if cert_existente:
            return None  # Certificado já existe
        
        # Gerar número único do certificado
        numero_certificado = f"CERT-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:8].upper()}"
        
        # Salvar no banco de dados (sem arquivo_path - PDF gerado dinamicamente)
        certificado = Certificado(
            usuario_id=usuario.id,
            curso_id=curso.id,
            inscricao_id=inscricao.id,
            numero_certificado=numero_certificado,
            data_emissao=datetime.now()
        )
        db.session.add(certificado)
        db.session.commit()
        
        return certificado
        
    except Exception as e:
        print(f"Erro ao criar certificado no banco de dados: {e}")
        return None
