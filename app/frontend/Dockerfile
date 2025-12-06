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

# Build l'application (utiliser le proxy nginx qui route vers /subscriptions et /dashboard)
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

# Créer un utilisateur non-root
RUN chown -R nginx:nginx /usr/share/nginx/html && \
    chmod -R 755 /usr/share/nginx/html

# Utiliser tini comme entrypoint
ENTRYPOINT ["/sbin/tini", "--"]

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]

