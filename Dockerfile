FROM python:3.10-slim

# Definir diretório de trabalho principal
WORKDIR /app_root

# Instalar dependências básicas do sistema necessárias para algumas builds de python
RUN apt-get update && apt-get install -y --no-install-recommends gcc && rm -rf /var/lib/apt/lists/*

# Copiar os requerimentos e instalar
COPY app/requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copiar a aplicação toda para a raiz do container
COPY app/ /app_root/app/

# Criar pasta genérica onde os arquivos montados ficarão
RUN mkdir -p /app_root/data

# Evitar python criando arquivos compilados e buffers
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Rodar o agente principal
CMD ["python", "app/agente_tiktok.py"]
