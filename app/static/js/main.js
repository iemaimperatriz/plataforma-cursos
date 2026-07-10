// ===================================
// CAMPUS RURAL - JAVASCRIPT
// ===================================

document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

function initializeApp() {
    // Remover alertas automaticamente após 5 segundos
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.opacity = '0';
            setTimeout(() => {
                alert.style.display = 'none';
            }, 300);
        }, 5000);
    });
}

// Fechar alerta manualmente
function closeAlert(element) {
    element.parentElement.style.display = 'none';
}

// Validação de formulário
function validarFormulario(formId) {
    const form = document.getElementById(formId);
    if (!form) return false;
    
    const inputs = form.querySelectorAll('input[required], textarea[required]');
    let valido = true;
    
    inputs.forEach(input => {
        if (!input.value.trim()) {
            input.classList.add('erro');
            valido = false;
        } else {
            input.classList.remove('erro');
        }
    });
    
    return valido;
}

// Confirmar ação
function confirmarAcao(mensagem) {
    return confirm(mensagem || 'Tem certeza desta ação?');
}

// Máscara para inputs
function aplicarMascara(input, padrao) {
    input.addEventListener('input', function() {
        let valor = this.value.replace(/\D/g, '');
        let resultado = '';
        let posicaoPadrao = 0;
        
        for (let i = 0; i < valor.length && posicaoPadrao < padrao.length; i++) {
            if (padrao[posicaoPadrao] === '#') {
                resultado += valor[i];
                posicaoPadrao++;
            } else {
                resultado += padrao[posicaoPadrao];
                posicaoPadrao++;
                if (padrao[posicaoPadrao] !== '#') {
                    posicaoPadrao++;
                }
            }
        }
        
        this.value = resultado;
    });
}

// Mostrar/ocultar senha
function toggleSenha(inputId) {
    const input = document.getElementById(inputId);
    if (!input) return;
    
    if (input.type === 'password') {
        input.type = 'text';
    } else {
        input.type = 'password';
    }
}

// Busca em tempo real
function buscarCursos(termo) {
    if (termo.length < 2) {
        document.querySelectorAll('.curso-card').forEach(card => {
            card.style.display = 'block';
        });
        return;
    }
    
    const termo_lower = termo.toLowerCase();
    document.querySelectorAll('.curso-card').forEach(card => {
        const titulo = card.querySelector('.curso-titulo')?.textContent.toLowerCase();
        const descricao = card.querySelector('.curso-descricao')?.textContent.toLowerCase();
        
        if (titulo.includes(termo_lower) || descricao.includes(termo_lower)) {
            card.style.display = 'block';
        } else {
            card.style.display = 'none';
        }
    });
}

// Filtrar cursos por categoria
function filtrarPorCategoria(categoria) {
    document.querySelectorAll('.curso-card').forEach(card => {
        if (categoria === 'todos') {
            card.style.display = 'block';
        } else {
            const badge = card.querySelector('.badge');
            if (badge && badge.textContent.toLowerCase() === categoria.toLowerCase()) {
                card.style.display = 'block';
            } else {
                card.style.display = 'none';
            }
        }
    });
}

// Contar cursos visíveis
function contarCursosVisiveis() {
    const cursos = document.querySelectorAll('.curso-card[style="display: block"], .curso-card:not([style*="display: none"])');
    return cursos.length;
}

// Scroll suave
function scrollParaElemento(elementoId) {
    const elemento = document.getElementById(elementoId);
    if (elemento) {
        elemento.scrollIntoView({ behavior: 'smooth' });
    }
}

// Copiar para clipboard
function copiarParaClipboard(texto) {
    navigator.clipboard.writeText(texto).then(() => {
        alert('Copiado para clipboard!');
    }).catch(err => {
        console.error('Erro ao copiar:', err);
    });
}

// Formatar moeda
function formatarMoeda(valor) {
    return new Intl.NumberFormat('pt-BR', {
        style: 'currency',
        currency: 'BRL'
    }).format(valor);
}

// Formatar data
function formatarData(data) {
    if (typeof data === 'string') {
        data = new Date(data);
    }
    
    return new Intl.DateTimeFormat('pt-BR', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    }).format(data);
}

// Validar email
function validarEmail(email) {
    const regex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return regex.test(email);
}

// Calcular tempo de leitura
function calcularTempoLeitura(texto) {
    const palavras = texto.split(/\s+/).length;
    const minutos = Math.ceil(palavras / 200); // 200 palavras por minuto
    return minutos;
}

// Lazy loading de imagens
if ('IntersectionObserver' in window) {
    const imageObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const img = entry.target;
                img.src = img.dataset.src;
                img.classList.add('loaded');
                observer.unobserve(img);
            }
        });
    });
    
    document.querySelectorAll('img[data-src]').forEach(img => {
        imageObserver.observe(img);
    });
}

// Smooth scrollbar para sidebar de aulas
function inicializarSmoothScroll() {
    const elementos = document.querySelectorAll('a[href^="#"]');
    elementos.forEach(elemento => {
        elemento.addEventListener('click', function(e) {
            e.preventDefault();
            const alvo = document.querySelector(this.getAttribute('href'));
            if (alvo) {
                alvo.scrollIntoView({
                    behavior: 'smooth'
                });
            }
        });
    });
}

inicializarSmoothScroll();

// Modo escuro (opcional)
function toggleModoEscuro() {
    document.body.classList.toggle('modo-escuro');
    localStorage.setItem('modoEscuro', document.body.classList.contains('modo-escuro'));
}

// Verificar se modo escuro foi ativado previamente
window.addEventListener('load', function() {
    if (localStorage.getItem('modoEscuro') === 'true') {
        document.body.classList.add('modo-escuro');
    }
});
