FROM node:20-alpine

WORKDIR /app

# Copie des fichiers de dépendances
COPY package*.json ./

# Installation des dépendances
RUN npm install

# Copie du code source
COPY . .

# Expose le port
EXPOSE 3456

# Commande de démarrage
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
