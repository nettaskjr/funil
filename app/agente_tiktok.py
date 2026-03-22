import os
import time
import json
import logging
import datetime
from pathlib import Path
import google.generativeai as genai
import schedule
import re
import requests
from bs4 import BeautifulSoup

# Configurando Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('TikTokAgent')

# Variáveis de Ambiente Globais
GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY')
AFFILIATE_TAG = os.environ.get('AMAZON_AFFILIATE_TAG', 'nettask-20')
EXECUTION_TIME = os.environ.get('EXECUTION_TIME', '07:00')

if not GEMINI_API_KEY:
    logger.error("A chave GEMINI_API_KEY nao foi encontrada no ambiente. Certifique-se de configurar o arquivo .env.")
    exit(1)

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-2.5-flash')

# 1. Preparar os Prompts Base
def get_prompt_for_nicho(nicho, produto_nome, preco):
    """
    Retorna o prompt otimizado para o Gemini focado em vídeos curtos e virais no TikTok.
    """
    base_guidelines = "Use linguagem informal, frases curtas, seja empático. O vídeo deve ter menos de 30 segundos de duração falada. Adicione de 3 a 5 hashtags virais no final."
    
    texto_preco = f" (Custa excepcionalmente {preco})." if preco and preco != "Consultar Preço no Site" else "."
    
    if nicho == "beleza":
        return f"Você é um roteirista de vídeos virais de TikTok para o nicho de beleza. Produto: '{produto_nome}'{texto_preco} Crie um roteiro de até 120 palavras no estilo lista ou 'antes/depois'. Comece com um HOOK muito forte (ex: 'Parem tudo que vocês estão fazendo'). Destrinche 2 a 3 benefícios incríveis. Finalize com um Call to Action pedindo para a pessoa clicar no link da Amazon. {base_guidelines}"
    elif nicho == "saude":
        return f"Gere um roteiro quente e rápido (até 100 palavras) focado no nicho de saúde/bem-estar para o produto '{produto_nome}'{texto_preco} Foque em 3 motivos práticos de porque isso salva o dia a dia da pessoa. Fale de alívio rápido ou melhoria de rotina. Finalize pedindo para ver o link do produto na Amazon. {base_guidelines}"
    elif nicho == "achadinhos":
        return f"Gere um roteiro rápido (15-20 segundos de leitura) para um achadinho imperdível focado em economia e curadoria. Produto: '{produto_nome}'{texto_preco} Traga humor, gatilho de urgência ('vai esgotar rápido') e mostre que vale muito a pena pelo preço. CTA final direto para o link da bio/Amazon. {base_guidelines}"
    else:
        return f"Crie um roteiro curto para promover '{produto_nome}'{texto_preco} Fazer CTA no final. {base_guidelines}"

# 2. Web Scraping Automático Amazon
def extrair_dados_amazon(link_curto):
    """
    Acessa o link curto, localiza a página do produto e extrai ASIN, Título e Preço.
    """
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept-Language': 'pt-BR,pt;q=0.9',
    }
    try:
        logger.info(f"Efetuando Web Scraping da Amazon no link: {link_curto}...")
        response = requests.get(link_curto, headers=headers, timeout=12)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # 1. ASIN via Regex
        url_final = response.url
        asin_match = re.search(r'/(dp|product)/([A-Z0-9]{10})', url_final)
        asin_scrap = asin_match.group(2) if asin_match else ""
        
        # 2. Título do Produto (Fallback antiblock)
        title_elem = soup.find(id='productTitle')
        nome_scrap = ""
        if title_elem:
            nome_scrap = title_elem.text.strip()
        else:
            # Pulo do gato: Extrair o nome pelo Slug da URL resolvida
            import urllib.parse
            parsed = urllib.parse.urlparse(url_final)
            parts = parsed.path.split('/')
            if len(parts) > 1 and parts[1] not in ['dp', 'product', 'd']:
                slug = urllib.parse.unquote(parts[1])
                nome_scrap = slug.replace('-', ' ').title()
        
        # 3. Preço Atualizado
        preco_elem = soup.select_one('span.a-price span.a-offscreen')
        if not preco_elem:
           preco_elem = soup.select_one('span.a-color-price')
        preco_scrap = preco_elem.text.strip() if preco_elem else "Consultar Preço no Site"

        
        return nome_scrap, preco_scrap, asin_scrap
    except Exception as e:
        logger.error(f"Erro ao vasculhar a Amazon: {e}")
        return "", "", ""

# 3. IA Engine
def gerar_roteiro(nicho, produto_nome, preco):
    prompt = get_prompt_for_nicho(nicho, produto_nome, preco)
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        logger.error(f"Erro ao falar com Gemini (Texto) para o nicho {nicho}: {e}")
        return None

def gerar_sugestao_imagem(nicho, produto_nome, pasta_destino, asin):
    """
    Gera apenas o texto do prompt de imagem para o usuário copiar (Fallback seguro).
    A geração nativa do Google Imagen 3 foi desativada pois a API retornava restrição/404.
    """
    try:
        logger.info(f"   Criando sugestão de tela/thumbnail para: {produto_nome[:20]}...")
        prompt_imagem = f"Gere o PROMPT perfeito (em ingles) para um gerador de imagens IA (como Midjourney/DALL-E) criar uma thumbnail hiper-realista chamativa para o produto: '{produto_nome}'. O nicho e {nicho}. Apenas descreva a imagem em 1-2 frases curtas."
        response = model.generate_content(prompt_imagem)
        return response.text
    except Exception as e:
        logger.error(f"Erro ao gerar prompt de imagem para {nicho}: {e}")
        return "Nenhum prompt de imagem criado."

# 3. Download de Imagens Reais (Buscador DuckDuckGo)
def baixar_imagem_produto(nome_produto, pasta_destino, nicho, asin):
    """
    Busca anonimamente no DuckDuckGo a melhor imagem crua do produto e salva localmente.
    """
    try:
        from ddgs import DDGS
        logger.info(f"   Procurando imagem real da web via DuckDuckGo: {nome_produto[:15]}...")
        with DDGS() as ddgs:
            query = f"{nome_produto} beleza produto" if nicho == 'beleza' else f"{nome_produto} produto"
            # Extrair os links das primeira foto que vier
            resultados = list(ddgs.images(query, max_results=1))
            
            if resultados:
                url_imagem = resultados[0]['image']
                
                req_headers = {'User-Agent': 'Mozilla/5.0'}
                img_data = requests.get(url_imagem, timeout=15, headers=req_headers).content
                
                # Prevenir extensões malucas das URLs
                extensao = url_imagem.split('.')[-1].split('?')[0].lower()
                if extensao not in ['jpg', 'jpeg', 'png', 'webp']:
                    extensao = 'jpg'
                
                caminho_imagem = pasta_destino / f"{nicho}_foto_real_{asin}.{extensao}"
                with open(caminho_imagem, "wb") as arq:
                    arq.write(img_data)
                
                logger.info(f"   [SUCESSO] Foto baixada e salva como: {caminho_imagem.name}")
                return caminho_imagem.name
            return None
    except Exception as e:
        logger.error(f"   Não foi possível baixar foto do DuckDuckGo: {e}")
        return None

# 4. Função Principal de Execução Diária
def executar_agente():
    logger.info("=========================================")
    logger.info("🚀 Iniciando a rotina de Geração TikTok")
    logger.info("=========================================")
    
    BASE_DIR = Path(__file__).parent.parent
    hoje = datetime.date.today().strftime('%Y-%m-%d')
    output_dir = BASE_DIR / "data" / hoje
    
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
    except Exception as e:
        logger.error(f"Erro ao criar pasta {output_dir}: {e}")
        return

    produtos_file = Path(__file__).parent / 'lista_produtos.json'
    if not produtos_file.exists():
        logger.error(f"Erro fatal: Arquivo JSON de produtos não encontrado em {produtos_file}")
        return

    with open(produtos_file, 'r', encoding='utf-8') as f:
        try:
            produtos = json.load(f)
        except json.JSONDecodeError:
            logger.error("Erro ao decodificar lista_produtos.json - Verifique a sintaxe.")
            return
            
    for item in produtos:
        nicho = item.get('nicho', 'Outros')
        link_curto = item.get('link_curto', '')
        
        # Pegamos o que houver no json. Se faltar algo e existir link curto, a gente busca!
        nome = item.get('nome_produto', '')
        preco = item.get('preco_referencia', '')
        asin = item.get('asin', '')
        
        logger.info(f"-> Começando processamento de {nicho.upper()}...")
        
        # O Pulo do Gato: Scraping Condicional
        if link_curto and (not nome or not preco or not asin):
            n_scrap, p_scrap, a_scrap = extrair_dados_amazon(link_curto)
            # Se o campo estiver vazio, substitui pelo scrap
            nome = nome if nome else n_scrap
            preco = preco if preco else p_scrap
            asin = asin if asin else a_scrap
            
            # Fallbacks just in case
            if not nome: nome = "Produto Incrível da Amazon"
            
            logger.info(f"   Dados Atualizados! Nome: {nome[:30]}... | Preço: {preco if preco and preco != 'Consultar Preço no Site' else 'Desligado (Dinâmico)'}")
        
        # Chamadas para IA 
        roteiro = gerar_roteiro(nicho, nome, preco)
        sugestao_img = gerar_sugestao_imagem(nicho, nome, output_dir, asin)
        imagem_real = baixar_imagem_produto(nome, output_dir, nicho, asin)
        
        if roteiro:
            link_amazon = link_curto if link_curto else f"https://www.amazon.com.br/dp/{asin}/?tag={AFFILIATE_TAG}"
            # Montando conteúdo estruturado de saída
            conteudo_final = f"=== INFOS GERAIS ===\n" \
                             f"Nicho: {nicho.upper()}\n" \
                             f"Produto: {nome}\n" \
                             f"Preço Sugerido: {preco}\n" \
                             f"Link de Afiliado Amazon (Copiar e colar): {link_amazon}\n\n"
                             
            if imagem_real:
                conteudo_final += f"-> FOTO ORIGINAL DO PRODUTO: {imagem_real} (salva nesta pasta)\n\n"
                
            conteudo_final += f"=== ROTEIRO PARA VÍDEO ({min([len(roteiro.split()), 150])} palavras) ===\n" \
                              f"{roteiro}\n\n" \
                              f"=== SUGESTÃO DE THUMBNAIL IA ===\n" \
                              f"{sugestao_img}\n"
            
            nome_arquivo_saida = output_dir / f"{nicho}_roteiro_{asin}.txt"
            try:
                with open(nome_arquivo_saida, 'w', encoding='utf-8') as fw:
                    fw.write(conteudo_final)
                logger.info(f"   [OK] Roteiro salvo: {nome_arquivo_saida.name}")
            except Exception as e:
                logger.error(f"Erro ao gravar o arquivo de saida: {e}")
        else:
            logger.warning(f"   [FALHO] Não foi possível obter o roteiro para {nome}")
            
        # Pequena pausa para rate limiting do serviço IA gratuito
        logger.info("   Pausa de 3s para respeitar limites de requisições da Gemini API.")
        time.sleep(3)
        
    logger.info("=========================================")
    logger.info("🏁 Todas as gerações de hoje finalizaram!")
    logger.info(f"   Os materiais estao aguardando na pasta /data/{hoje}")
    logger.info("=========================================")

if __name__ == "__main__":
    logger.info(f"🧠 TikTok Agent inicializado!")
    logger.info(f"⏳ O script rodará automaticamente todos os dias às {EXECUTION_TIME} horas.")
    
    # Ao iniciar, o script já executa uma vez para fins de teste no primeiro Deploy
    logger.info("🔄 Rodando carga inicial de teste no deploy (agora):")
    executar_agente()
    
    # Agendamento diário com o Schedule do Python
    schedule.every().day.at(EXECUTION_TIME).do(executar_agente)
    
    # O contêiner ficará vivo em background batendo ponto a cada minuto para o schedule
    while True:
        schedule.run_pending()
        time.sleep(30)
