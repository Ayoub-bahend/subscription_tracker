# Stage 1: Build
FROM node:18-alpine AS build

WORKDIR /app

# Copier uniquement les fichiers de dépendances pour optimiser le cache Docker
COPY package*.json ./

# Installer les dépendances
RUN npm ci --only=production=false && \
    npm cache clean --force

# Copier le code source
COPY . .

# Build l'application
ARG VITE_API_URL=
ENV VITE_API_URL=$VITE_API_URL
RUN npm run build

# Stage 2: Production avec serveur nginx
FROM nginx:alpine

# Installer les outils de sécurité
RUN apk add --no-cache tini && \
    rm -rf /var/cache/apk/*

# Copier les fichiers buildés depuis le stage précédent
COPY --from=build /app/dist /usr/share/nginx/html

# Copier la configuration nginx personnalisée
COPY nginx.conf /etc/nginx/conf.d/default.conf

# --- CORRECTION CRITIQUE ICI ---
# 1. On crée les dossiers de cache nécessaires à Nginx
# 2. On crée le fichier PID vide
# 3. On donne la propriété de tout ça à l'utilisateur "nginx"
RUN mkdir -p /var/cache/nginx/client_temp && \
    mkdir -p /var/cache/nginx/proxy_temp && \
    mkdir -p /var/cache/nginx/fastcgi_temp && \
    mkdir -p /var/cache/nginx/uwsgi_temp && \
    mkdir -p /var/cache/nginx/scgi_temp && \
    chown -R nginx:nginx /var/cache/nginx && \
    chown -R nginx:nginx /var/log/nginx && \
    chown -R nginx:nginx /etc/nginx/conf.d && \
    touch /var/run/nginx.pid && \
    chown -R nginx:nginx /var/run/nginx.pid && \
    chown -R nginx:nginx /usr/share/nginx/html && \
    chmod -R 755 /usr/share/nginx/html

# Utiliser l'utilisateur sécurisé (non-root)
USER nginx

# Utiliser tini comme entrypoint
ENTRYPOINT ["/sbin/tini", "--"]

EXPOSE 8080

CMD ["nginx", "-g", "daemon off;"]