# Passo a Passo: Montando Vídeos Curtos no Kdenlive

A grande mágica do TikTok é a **dinamicidade**. Imagens 100% estáticas (sem movimento) são passadas para cima em 1 segundo. Por isso, a edição no Kdenlive será focada em preencher a tela e aplicar "Vida" na foto enquanto a locução rola.

---

## Passo 1: Preparar a Tela do Celular (1080x1920)
Quando você abre o Kdenlive, ele sempre vem no formato de YouTube (Widescreen 16:9). Se você não mudar isso, seu vídeo vai ficar com bordas grossas pretas no celular.
1. Vá no menu superior: `Projeto` > `Configurações do Projeto` (Project Settings).
2. Procure por pastas chamadas **"Custom"** (Personalizado) ou **"Vertical"**.
3. Se houver **"Vertical HD 30fps"**, escolha-o. Se não, crie um perfil personalizado digitando a resolução **1080 x 1920** (1080 width, 1920 height).

---

## Passo 2: Alinhando os Materiais
1. No canto esquerdo, dentro do **Project Bin** (Lixeira de Projeto/Clipes), clique no botão de "+ Adicionar". Traga a Foto do produto (`.jpg`) e o seu Áudio Narrado que você criou.
2. Arraste a **Foto** para a trilha superior de Vídeo (ex: `V1`).
3. Arraste o **Áudio** para a trilha inferior de Áudio (ex: `A1`).
4. Clique na lateral direita fotinha do produto na linha do tempo, segure e **estique** ela até onde o áudio termina (ex: 20 segundos de áudio = 20 segundos de foto esticada na tela).

---

## Passo 3: O Pulo do Gato (O Efeito Transformar / Ken Burns)
Aqui damos vida à foto tirando as bordas pretas dela!
1. Vá na aba e janela de **Efeitos** (Effects). Pesquise na barrinha por "Transform" ou "Transformar".
2. **Arraste esse efeito sobre a Imagem** que está na timeline.
3. Se a sua foto for um quadrado e estiver com tela preta em cima e embaixo, vá nas propriedades do Efeito (Effects/Properties), encontre a barra **"Size" (Tamanho / Zoom)** e aumente de 100% para, digamos, 200%, ou só até sumirem as barras laterais.
4. **Criando Movimento Lento:** Essa ferramenta possui uma barra temporal pequena que cria animações chamada *Keyframes* (Quadros-chave). 
   - No início do vídeo (primeiro keyframe), deixe a foto no meio.
   - Pule para o último segundo de vídeo, aperte "Mais um Keyframe" ali no menu do efeito. Em seguida, aumente a foto sutilmente e movimente ela alguns centímetros para cima na tela.
   - *Resultado:* Quando você der Play, a imagem vai ser "puxada" devagarinho durante o áudio (Efeito Zoom)!

---

## Passo 4: Dando Toque Final
1. Se você colocou a música viral dentro do próprio Kdenlive (ao invés de pôr nativo no app do TikTok), deixe a trilha da música viral em **2% ou 3% de volume** usando o efeito "Volume (Keyframmable)". O Áudio do produto deve gritar.
2. **Legendas:** Se você tem pacote de transcrição ativado no Kdenlive, vá em `Project > Subtitles > Speech Recognition`, que vai puxar as legendas. Mas honestamente, a forma genial é exportar o vídeo e botar a legenda de graça em 1 clique importando no App CapCut ou no próprio TikTok.

---

## Passo 5: Fim de Jogo! Exportação!
1. Vá no botão vermelho grande **RENDER** (Renderizar) na janela superior do painel ou `Ctrl + Enter`.
2. Em **Format**, marque MP4 (H264).
3. Selecione o caminho do Output e clique em **Render to File**. 

O vídeo renderiza super rápido pois tem apenas uns 20 secundos de peso e está pronto para dezenas de visualizações e cliques Amazon com seus arquivos `.txt`!
