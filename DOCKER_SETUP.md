# 🐳 Docker Configuration - PharmaPulse

## 📋 Optionnel - Pour Déploiement Facilité

Ce fichier permet de containeriser l'application avec Docker.

---

## 🚀 Installation Rapide avec Docker

### Prérequis
- Docker Desktop (téléchargez depuis docker.com)
- Docker Compose

### Démarrer l'Application

```bash
# Dans le dossier racine (PFE/)
docker-compose up -d

# L'application sera accessible sur:
# - Frontend: http://localhost:5173
# - Backend: http://localhost:3000
# - Database: localhost:3306
```

---

## 📁 Fichiers Docker à Créer

### 1. Backend Dockerfile

**Créer:** `backendpharmapulse/Dockerfile`

```dockerfile
FROM node:18-alpine

WORKDIR /app

COPY package*.json ./
RUN npm install

COPY . .

EXPOSE 3000

CMD ["npm", "start"]
```

### 2. Frontend Dockerfile

**Créer:** `pharmapulsedemo/Dockerfile`

```dockerfile
FROM node:18-alpine as builder

WORKDIR /app

COPY package*.json ./
RUN npm install

COPY . .

RUN npm run build

FROM nginx:alpine

COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
```

### 3. Docker Compose File

**Créer:** `docker-compose.yml` (à la racine du projet)

```yaml
version: '3.8'

services:
  # MySQL Database
  mysql:
    image: mysql:8.0
    container_name: pharmapulse-mysql
    environment:
      MYSQL_ROOT_PASSWORD: root_password
      MYSQL_DATABASE: pharmapulse
      MYSQL_USER: pharma_user
      MYSQL_PASSWORD: pharma_password
    ports:
      - "3306:3306"
    volumes:
      - mysql_data:/var/lib/mysql
    networks:
      - pharmapulse-network
    healthcheck:
      test: ["CMD", "mysqladmin", "ping", "-h", "localhost"]
      timeout: 20s
      retries: 10

  # Backend API
  backend:
    build: ./backendpharmapulse
    container_name: pharmapulse-backend
    environment:
      DB_HOST: mysql
      DB_USER: pharma_user
      DB_PASSWORD: pharma_password
      DB_NAME: pharmapulse
      JWT_SECRET: your_jwt_secret_key
      PORT: 3000
      NODE_ENV: production
    ports:
      - "3000:3000"
    depends_on:
      mysql:
        condition: service_healthy
    networks:
      - pharmapulse-network
    restart: unless-stopped

  # Frontend
  frontend:
    build: ./pharmapulsedemo
    container_name: pharmapulse-frontend
    ports:
      - "80:80"
    depends_on:
      - backend
    networks:
      - pharmapulse-network
    restart: unless-stopped

networks:
  pharmapulse-network:
    driver: bridge

volumes:
  mysql_data:
```

### 4. Nginx Configuration (pour le Frontend)

**Créer:** `pharmapulsedemo/nginx.conf`

```nginx
server {
    listen 80;
    server_name localhost;

    root /usr/share/nginx/html;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api/ {
        proxy_pass http://backend:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
```

---

## 🎯 Commandes Docker Utiles

```bash
# Démarrer les conteneurs
docker-compose up -d

# Arrêter les conteneurs
docker-compose down

# Voir les logs
docker-compose logs -f backend
docker-compose logs -f frontend

# Accéder au shell MySQL
docker exec -it pharmapulse-mysql mysql -u pharma_user -p pharmapulse

# Redémarrer un service
docker-compose restart backend

# Reconstruire les images
docker-compose build --no-cache

# Nettoyer les ressources inutilisées
docker system prune -a
```

---

## 🔧 Variables d'Environnement

### Backend (.env)
```env
DB_HOST=mysql
DB_USER=pharma_user
DB_PASSWORD=pharma_password
DB_NAME=pharmapulse
JWT_SECRET=your_secure_jwt_key_here
PORT=3000
NODE_ENV=production
DOLIBARR_URL=http://dolibarr.example.com/api
DOLIBARR_API_KEY=your_api_key
MAIL_HOST=smtp.gmail.com
MAIL_PORT=587
MAIL_USER=your_email@gmail.com
MAIL_PASSWORD=your_password
```

---

## 📊 Architecture Docker

```
┌─────────────────────────────────────────┐
│         Docker Compose Network          │
├─────────────────────────────────────────┤
│                                         │
│ ┌──────────────┐    ┌──────────────┐  │
│ │   Frontend   │    │   Backend    │  │
│ │   (Nginx)    │───▶│  (Node.js)   │  │
│ │   Port: 80   │    │  Port: 3000  │  │
│ └──────────────┘    └──────┬───────┘  │
│                            │          │
│                      ┌─────▼──────┐   │
│                      │   MySQL    │   │
│                      │ Port: 3306 │   │
│                      └────────────┘   │
│                                       │
└─────────────────────────────────────────┘
         │
         ▼
    Internet/Browser
```

---

## 🔒 Sécurité en Production

### Considérations Importantes

```dockerfile
# 1. Utiliser des secrets pour les variables sensibles
# 2. Ne pas exposer les ports inutilement
# 3. Utiliser HTTPS avec reverse proxy
# 4. Mettre à jour les images régulièrement
# 5. Configurer les limites de ressources
# 6. Utiliser un registry privé pour les images
```

### Production docker-compose.yml

```yaml
services:
  backend:
    build: ./backendpharmapulse
    environment:
      # Utilisez des secrets Docker, pas de variables
      DB_PASSWORD_FILE: /run/secrets/db_password
      JWT_SECRET_FILE: /run/secrets/jwt_secret
    secrets:
      - db_password
      - jwt_secret
    deploy:
      resources:
        limits:
          cpus: '1'
          memory: 512M
        reservations:
          cpus: '0.5'
          memory: 256M

secrets:
  db_password:
    file: ./secrets/db_password.txt
  jwt_secret:
    file: ./secrets/jwt_secret.txt
```

---

## 📈 Monitoring et Logs

### Vérifier l'État des Conteneurs

```bash
# Voir tous les conteneurs
docker ps -a

# Voir les statistiques d'utilisation
docker stats

# Voir les volumes
docker volume ls
```

### Logs

```bash
# Backend logs
docker logs -f pharmapulse-backend

# Frontend logs
docker logs -f pharmapulse-frontend

# MySQL logs
docker logs -f pharmapulse-mysql

# Tous les logs
docker-compose logs -f
```

---

## 🚀 Déploiement Production

### Hébergement Recommandé
- **AWS ECS** - Elastic Container Service
- **Google Cloud Run** - Serverless containers
- **Azure Container Instances** - Microsoft
- **DigitalOcean App Platform** - Simple et rapide
- **Heroku** - PaaS facile
- **VPS personnel** - Full control

### Exemple: Déploiement DigitalOcean

```bash
# 1. Créez une droplet avec Docker préinstallé
# 2. Clone le repo
git clone https://github.com/votre-repo/pharmapulse.git
cd pharmapulse

# 3. Créez les secrets
mkdir -p secrets
echo "your_secure_password" > secrets/db_password.txt
echo "your_jwt_secret" > secrets/jwt_secret.txt

# 4. Démarrez avec docker-compose
docker-compose -f docker-compose.prod.yml up -d

# 5. Configurez reverse proxy (Nginx)
# 6. Activez HTTPS avec Let's Encrypt
```

---

## 🔄 Continuous Integration/Deployment

### GitHub Actions Example

**Créer:** `.github/workflows/deploy.yml`

```yaml
name: Deploy to DigitalOcean

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    
    steps:
      - uses: actions/checkout@v2
      
      - name: Deploy via SSH
        uses: appleboy/ssh-action@master
        with:
          host: ${{ secrets.DEPLOY_HOST }}
          username: ${{ secrets.DEPLOY_USER }}
          key: ${{ secrets.DEPLOY_KEY }}
          script: |
            cd /app/pharmapulse
            git pull
            docker-compose build
            docker-compose up -d
```

---

## ⚙️ Troubleshooting Docker

### Conteneur ne démarre pas

```bash
# Voir les logs d'erreur
docker logs <container_name>

# Vérifier les ressources
docker stats

# Redémarrer le daemon Docker
sudo systemctl restart docker
```

### Problèmes de connexion

```bash
# Vérifier le réseau
docker network ls
docker network inspect pharmapulse-network

# Tester la connexion
docker exec <container> ping <host>
```

### Base de données non accessible

```bash
# Vérifier l'état de MySQL
docker exec pharmapulse-mysql mysqladmin ping

# Logs MySQL
docker logs pharmapulse-mysql

# Recréer le volume
docker volume rm pharmapulse_mysql_data
docker-compose up -d mysql
```

---

## 📦 Distribution de l'Image

### Push vers Docker Hub

```bash
# Se connecter
docker login

# Tagger l'image
docker tag pharmapulse-backend:latest votrenom/pharmapulse-backend:latest

# Push
docker push votrenom/pharmapulse-backend:latest

# Pull et utiliser
docker pull votrenom/pharmapulse-backend:latest
```

---

## 🎓 Ressources Docker

- [Docker Documentation](https://docs.docker.com)
- [Docker Compose](https://docs.docker.com/compose)
- [Docker Hub](https://hub.docker.com)
- [Best Practices](https://docs.docker.com/develop/dev-best-practices/)

---

## ✅ Checklist Docker

- [ ] Dockerfile backend créé
- [ ] Dockerfile frontend créé
- [ ] docker-compose.yml configuré
- [ ] nginx.conf créé
- [ ] Variables d'environnement définies
- [ ] Images construites avec succès
- [ ] Conteneurs démarrent sans erreur
- [ ] Application accessible sur http://localhost
- [ ] Base de données initialisée
- [ ] Logs vérifiés
- [ ] Secrets configurés pour production

---

**Optional - Pour faciliter le déploiement en production**

Dernière mise à jour: 29 janvier 2026
