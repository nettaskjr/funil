# Guia de Manutenção e Gestão do Agente TikTok (Docker)

Este documento reúne a caixa de ferramentas essenciais para a operação, monitoração e troubleshooting do container que orquestra o agente de inteligência artificial.

> **Importante:** Todos os comandos devem ser executados pelo terminal, estando exatamente na mesma pasta raiz onde reside o arquivo `docker-compose.yml` (neste caso, `funil/`).

---

## 🚀 1. Inicialização e Atualização do Código
O seu script na pasta `app` ou a inteligência artificial evoluiu? Sempre que você alterar o código-fonte em Python (`agente_tiktok.py`) ou adicionar bibliotecas no `requirements.txt`, você precisará forçar o Docker a "reempacotar" as engrenagens.

```bash
# Constrói (build) a nova versão e sobe em segundo plano silencioso (-d)
docker compose up -d --build
```
*Se você atualizou apenas a lista de produtos (`lista_produtos.json`), você NÃO precisa do `--build`. Apenas dê um restart (seção 3).*

---

## 🔎 2. Monitoramento de Logs (Auditoria da IA)
Quer saber como estão ocorrendo as chamadas da API do Gemini ou onde o robô travou?

```bash
# Acompanha o fluxo do texto do agente em TEMPO REAL (Cancele exibição com CTRL + C)
docker compose logs -f

# Espia rapidamente apenas as últimas 50 linhas gravadas
docker compose logs --tail 50
```

---

## 🔄 3. Dia a Dia: Controle Simples
Como nós escrevemos um código Python que executa os roteiros **no momento que o script liga**, usar o comando de Restart é um truque para forçar a IA a gerar textos e produtos novos agora mesmo em vez de esperar dar `07:00` da manhã.

```bash
# Reinicia o container abortando e religando a aplicação (Força geração teste na hora)
docker compose restart

# Coloca o agente para dormir. A automação das 07h00 será ignorada.
docker compose stop

# Acorda o agente novamente.
docker compose start
```

---

## 🧹 4. Desligamento Profundo (Faxina Completa)
Se você vai parar o projeto completamente ou quer zerar o cache do container caso ocorra lentidão extrema. *(Não se preocupe: os roteiros salvos na pasta `/data/` do seu PC nunca são apagados num down!)*

```bash
# Derruba a aplicação e remove o container virtual de forma segura (Recomendado)
docker compose down

# Apaga o container E destrói a imagem local do Python para liberar HD.
docker compose down --rmi local
```

---

## 🩺 5. Troubleshooting (Operações de Analista)
Precisou ver de perto o ambiente onde a inteligência roda isoladamente? Sem problemas:

```bash
# Executa um console interativo dentro do container rodando no seu Linux
docker compose exec tiktok-agent /bin/bash
```

***
### Checklist de Erros Frequentes
- **Aviso `Permission Denied` conectando ao Docker?** Coloque `sudo` no começo dos comandos (`sudo docker compose logs -f`) ou adicione seu usuário local ao grupo administrador de docker.
- **Quota da Google API acabou?** Dê um `docker compose stop`. Crie uma nova chave na plataforma do Google AI, bote no `.env`, e use `docker compose up -d`.
