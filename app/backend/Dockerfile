# Stage 1: Build dependencies
FROM python:3.11-slim AS builder

WORKDIR /app

# Installer les dépendances système de build
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copier uniquement les fichiers de dépendances
COPY requirements.txt .

# Installer les dépendances Python dans un virtualenv
RUN python -m venv /opt/venv && \
    /opt/venv/bin/pip install --no-cache-dir --upgrade pip && \
    /opt/venv/bin/pip install --no-cache-dir -r requirements.txt

# Stage 2: Production image
FROM python:3.11-slim

WORKDIR /app

# Copier le virtualenv depuis le stage builder
COPY --from=builder /opt/venv /opt/venv

# Définir le PATH pour utiliser le virtualenv
ENV PATH="/opt/venv/bin:$PATH"

# Copier le code de l'application
COPY . .

# Créer le répertoire pour la base de données
RUN mkdir -p /app/data && \
    useradd -m -u 1000 appuser && \
    chown -R appuser:appuser /app

# Utiliser un utilisateur non-root
USER appuser

# Exposer le port
EXPOSE 8000

# Commande pour démarrer l'application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

