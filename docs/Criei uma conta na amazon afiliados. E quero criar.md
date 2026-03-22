<img src="https://r2cdn.perplexity.ai/pplx-full-logo-primary-dark%402x.png" style="height:64px;margin-right:32px"/>

# Criei uma conta na amazon afiliados. E quero criar um agente de IA que gere todos os dias 3 videos/imagens virais para alimentar contas no Tiktok.

Inicialmente pensei em 3 contas:

1) Beleza
2) Saúde e cuidados pessoais
3) Achadinhos.

Você é um analista de TI com pouco conhecimento em funil de vendas e redes sociais, mas conhece bastante de processos de TI.

Sugira um checklist completo para criação deste agente que irá gerar os videos/imagens todos os dias, inicialmente na parte da manhã.

Sugira o melhor custo beneficio para este inicio de projeto estou com pouca grana, neste momento nao se preocupe com escalada do servidor...

Possuo Tecnologias já adiquiridas que podemos usar para minimizar os custos

a) Gemini Pro
b) Perplexity Pro
c) Abacus.ai com Route LLM
d) Always Free da OCI

Você consegue montar esse agente com custo bem baixo usando o que já tem (Gemini Pro, Perplexity Pro, Abacus Route LLM e OCI Always Free), desde que foque em gerar 3 conteúdos curtos por manhã e deixe a etapa de upload no TikTok ainda meio manual/semi‑automática.[^1]

## 1. Desenhar o fluxo diário (visão geral)

Defina um fluxo simples, enxuto e repetível:

- Horário de disparo: 1 agendamento diário de manhã (ex: 7h) para gerar 3 conteúdos (Beleza, Saúde, Achadinhos).
- Saída alvo: 3 arquivos por dia, em pasta datada, por exemplo: `YYYY-MM-DD/beleza_01.mp4`, `saude_01.png`, `achadinhos_01.mp4`.
- Estilo de cada conta:
    - Beleza: antes/depois, dica rápida de skincare, top 3 produtos.[^2]
    - Saúde/cuidados: “3 benefícios de usar X”, “cuidados diários com Y”.[^2]
    - Achadinhos: “olha esse achadinho por menos de R\$X na Amazon”.[^2]
- Meta: 15–30s, formato 9:16, tudo já com call to action para link Amazon (padrão `https://www.amazon.com.br/dp/ASIN/?tag=nettask-20`).[^3]

Um exemplo simples: às 7h roda um script que escolhe 3 produtos, pede ao Gemini um roteiro e uma imagem/video por produto e exporta para uma pasta “para postar hoje”.[^4][^1]

## 2. Checklist de requisitos funcionais

Antes de pensar em infra, feche exatamente o que o agente precisa fazer:

- Entrada de dados de produto:
    - Como o bot descobre o produto do dia?
        - Manual: você coloca 3 ASINs por dia em um arquivo/planilha.
        - Semi‑automático: script que pega “mais vendidos” da categoria na Amazon (scraping leve ou planilha mantida por você).
- Geração de roteiro para TikTok:
    - 1 prompt base por nicho (Beleza, Saúde, Achadinhos) com variações de hook, benefícios, urgência, CTA com Amazon.[^4][^2]
    - Estilo de linguagem definido (tom informal, frases curtas, bullet points).
- Geração de imagem/vídeo:
    - Definir se começo só com:
        - Imagem + texto (para usar em CapCut/Canva/Kdenlive) ou
        - Vídeo simples com cenas geradas via IA (Gemini Pro multimodal ou outra solução).[^1][^4]
- Saída:
    - Template de legenda com hashtag e link Amazon.
    - Arquivo de texto/JSON com o roteiro + path dos arquivos gerados.
- Logs:
    - Cada execução registra num JSON/CSV: data, nicho, produto, status (ok/erro), tokens aproximados gastos.[^2]


## 3. Checklist de arquitetura (baixo custo)

Use o que você já domina e o que é gratuito:

- Orquestração:
    - Opção 1 (mais simples): cron + script Python/Bash em uma VM Always Free na OCI (ou na sua própria máquina, se vai deixar ligada de manhã).
    - Opção 2: n8n self‑hosted na OCI Always Free orquestrando os passos (trigger → chamada Gemini → salvar arquivos).[^2]
- Camada de IA:
    - Roteiros de vídeo: Gemini 2.5 Flash ou Flash‑Lite para texto (bem barato e rápido).[^1]
    - Opcional: Abacus Route LLM se quiser comparar modelos ou ter fallback, mas tende a ser extra complexidade no começo.[^5][^6][^7]
    - Use Perplexity Pro mais para pesquisa de “tendências” ou ideias de produtos, não para geração diária (já que você já paga Pro e tem limite de queries, mas não precisa bater na API todo dia só para texto simples).[^8][^9]
- Armazenamento:
    - Bucket S3 compatível da OCI Always Free para guardar roteiros, imagens e vídeos; pastas por dia e por nicho.
- Ambiente de edição (manual no início):
    - Você abre Kdenlive/CapCut/Canva de manhã, puxa os assets gerados, monta 3 vídeos em 20–30 minutos e posta.

No começo vale mais a pena um fluxo semi‑automático (IA gera roteiro e arte, você finaliza e posta) do que tentar automatizar o upload e arriscar bloquear conta no TikTok.

## 4. Checklist técnico detalhado (passo a passo)

### 4.1. Preparar o ambiente na OCI (Always Free)

- Criar uma VM pequena (shape gratuito) com:
    - Docker instalado (se quiser rodar n8n ou um app).
    - Python 3.x instalado para scripts.
- Configurar:
    - Variáveis de ambiente com chaves da Gemini API, Abacus Route LLM e, se usar, alguma API da Amazon (ou ao menos uma planilha de produtos).[^10][^1]
    - Acesso ao Object Storage (CLI ou SDK).
- Agendamento:
    - Crontab: tarefa diária às 7h para rodar `python agente_tiktok.py`.


### 4.2. Definir base de produtos e nichos

- Criar um CSV/JSON com colunas:
    - `nicho` (beleza, saude, achadinhos)
    - `asin`
    - `nome_produto`
    - `preco_referencia` (opcional)
- Estratégia inicial barata:
    - Você mesmo atualiza essa planilha 1x por semana com 21 produtos (7 dias x 3 nichos).
    - O script escolhe 1 por nicho para o dia, baseado na data (índice).


### 4.3. Prompts prontos (para não gastar tokens à toa)

Para cada nicho, crie um template de prompt estável, ex.:

- Beleza:
    - “Você é um roteirista de vídeos virais de TikTok para nicho de beleza. Gere um roteiro de até 120 palavras, estilo lista, com hook forte na primeira frase, explicando porque [NOME_PRODUTO] é incrível para [problema de pele]. Use linguagem simples, frases curtas, peça para a pessoa clicar no link da Amazon no final. Público: mulheres de 20–40 anos no Brasil.”
- Saúde/cuidados pessoais:
    - “Gere um roteiro curto (até 100 palavras) em 3 motivos para usar [NOME_PRODUTO] no dia a dia. Fale de benefícios práticos, rotina, antes/depois. Inclua um call to action no final pedindo para conferir o produto na Amazon.”
- Achadinhos:
    - “Crie um roteiro de TikTok de 15–20 segundos para um ‘achadinho da Amazon’ chamado [NOME_PRODUTO] custando cerca de [PRECO]. Traga humor leve, algo como ‘você precisa ver isso’ e finalize com uma chamada para clicar no link.”

Esses prompts serão enviados para o Gemini Flash/Flash‑Lite para minimizar custo por 1M tokens.[^1]

### 4.4. Script de automação (exemplo prático)

No agente (`agente_tiktok.py`), você precisa:

- Carregar a planilha de produtos.
- Para cada nicho do dia:
    - Selecionar produto.
    - Montar prompt.
    - Chamar Gemini API (modelo Flash/Flash‑Lite) para gerar roteiro.[^1]
    - Chamar Gemini multimodal para gerar uma imagem base (thumbnail) ou frames com o produto em um contexto.[^1]
    - Salvar:
        - `YYYY-MM-DD/nicho_roteiro.txt`
        - `YYYY-MM-DD/nicho_imagem_01.png`
- Registrar log em `log_execucoes.csv`.

Se quiser, depois você cria um pequeno script que gera um vídeo simples (imagem + texto + música royalty free) usando `moviepy` em Python – isso mantém o custo zero, usando só CPU.

### 4.5. Camada de “inteligência de tendência” (opcional no início)

Quando tiver mais folga:

- Usar Perplexity Pro para, 1x por semana, pedir uma análise de tendências:
    - “Liste 10 produtos de beleza virais no TikTok Brasil esta semana, que estejam disponíveis na Amazon Brasil.”[^9][^8]
- Com essas ideias, você atualiza sua planilha de produtos.

Se quiser experimentar o Abacus Route LLM:

- Use a API OpenAI‑compatible do Route LLM como fallback quando o Gemini estiver fora ou lento, configurando um roteamento por custo/velocidade.[^5][^10]
- Como o plano básico do Abacus gira em torno de 10 USD/mês com 20k créditos, use só para testes ou para alguns roteiros mais elaborados; o grosso do volume diário deixa com Gemini Flash.[^6][^7][^5]


## 5. Checklist financeiro / custo‑benefício

Para começar com pouca grana, foque em:

- IA de texto + imagem:
    - Gemini 2.5 Flash / Flash‑Lite como principal (barato e com free tier parcial).[^11][^1]
- Orquestração:
    - VM + cron na OCI Always Free (sem custo fixo extra), ou até rodar local no seu desktop de manhã.
- Abacus Route LLM:
    - Só para usos pontuais; o plano básico é ~US\$10/mês com 20k créditos, então vale mais como “canivete suíço” de modelos, não como motor principal.[^7][^6][^5]
- Perplexity Pro:
    - Use para pesquisa estratégica (ideias de produtos, análise de tendências), 1–2 sessões por semana, em vez de colocar no loop diário para não queimar créditos à toa.[^8][^9]

Com esse desenho, seu custo variável principal por dia fica concentrado em tokens do Gemini (3 roteiros + 3 imagens), algo bem baixo por mês considerando os preços atuais por 1M tokens, principalmente em Flash‑Lite.[^1]

***

Você prefere começar com um fluxo que gera só roteiros + imagens (e você monta o vídeo manualmente), ou já quer que o agente também construa automaticamente um vídeo simples (ex: imagem + texto + música) em MP4?
<span style="display:none">[^12][^13][^14][^15][^16][^17][^18]</span>

<div align="center">⁂</div>

[^1]: https://www.tldl.io/resources/google-gemini-api-pricing

[^2]: https://www.perplexity.ai/search/e685cc97-c219-4c2f-b6e5-7ba7c8f46562

[^3]: https://www.perplexity.ai/search/c4c86502-559f-490e-beb2-1b8b92bee50f

[^4]: https://www.perplexity.ai/search/63602153-c1ab-4ee0-a30e-95e6b8cf0907

[^5]: https://routellm-apis.abacus.ai/routellm_apis_faq

[^6]: https://abacus.ai/help/chatllm-ai-super-assistant/faqs/billing

[^7]: https://www.eesel.ai/blog/abacus-ai-pricing

[^8]: https://www.finout.io/blog/perplexity-pricing-in-2026

[^9]: https://docs.perplexity.ai/docs/getting-started/pricing

[^10]: https://abacus.ai/help/developer-platform/route-llm/

[^11]: https://www.finout.io/blog/gemini-pricing-in-2026

[^12]: https://www.eesel.ai/blog/abacus-ai

[^13]: https://www.youtube.com/watch?v=ggxPep5Kl2k

[^14]: https://www.cloudidr.com/blog/llm-pricing-comparison-2026

[^15]: https://www.glbgpt.com/hub/perplexity-api-cost-2025/

[^16]: https://pricepertoken.com/pricing-page/provider/perplexity

[^17]: https://abacus.ai

[^18]: https://pricepertoken.com/pricing-page/model/google-gemini-3.1-pro-preview

