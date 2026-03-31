# PharmaPulse - Système de Gestion ERP Pharma

## 📋 Description

PharmaPulse est une application complète de gestion de pharmacie intégrant:
- **Backend Node.js** avec Express et Sequelize
- **Frontend Vue.js 3** avec un design moderne et professionnel
- **Intégration Dolibarr ERP** pour la synchronisation des données
- **Dashboard complet** avec statistiques et visualisations
- **Système d'authentification** avec JWT, email et réinitialisation de mot de passe

---

## 🚀 Installation et Configuration

### Backend (Node.js)

#### 1. Configuration de la base de données

Créez un fichier `.env` dans `backendpharmapulse/`:

```
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=votre_mot_de_passe
DB_NAME=pharmapulse
DB_DIALECT=mysql

JWT_SECRET=votre_clé_secrète_jwt
PORT=3000

# Configuration Email (Nodemailer)
MAIL_HOST=smtp.gmail.com
MAIL_PORT=587
MAIL_USER=votre_email@gmail.com
MAIL_PASSWORD=votre_mot_de_passe_app

# Dolibarr
DOLIBARR_URL=http://localhost/dolibarr/api/index.php
DOLIBARR_API_KEY=votre_clé_api_dolibarr
```

#### 2. Installation des dépendances

```bash
cd backendpharmapulse
npm install
```

#### 3. Démarrage du serveur

```bash
npm start
# ou
node server.js
```

Le serveur démarre sur `http://localhost:3000`

---

### Frontend (Vue.js)

#### 1. Installation des dépendances

```bash
cd pharmapulsedemo
npm install
```

#### 2. Démarrage du serveur de développement

```bash
npm run dev
```

L'application s'ouvrira sur `http://localhost:5173`

#### 3. Construction pour la production

```bash
npm run build
```

---

## 🎯 Fonctionnalités Principales

### 1. **Authentification**
- ✅ Login avec email/mot de passe
- ✅ Oubli de mot de passe avec lien par email
- ✅ Réinitialisation de mot de passe sécurisée
- ✅ JWT Token avec expiration

### 2. **Dashboard**
- 📊 Statistiques en temps réel
- 📈 Graphiques des tendances
- 📦 Suivi du stock
- 🚨 Alertes stock critique
- 💰 Valeur totale du stock

### 3. **Gestion des Produits**
- ➕ Créer/Modifier/Supprimer des produits
- 🔍 Recherche et filtrage
- 📋 Vue tableau complète
- 💾 Synchronisation Dolibarr

### 4. **Gestion des Stocks**
- 📦 Visualisation des stocks par entrepôt
- ⚠️ Alertes stock faible/critique
- 📊 Historique des mouvements
- 💾 Export CSV

### 5. **Gestion des Utilisateurs**
- 👥 CRUD utilisateurs complet
- 🔐 Rôles et permissions (Admin, Manager, User)
- 📊 Statut actif/inactif
- 📅 Historique création

### 6. **Rapports et Analyses**
- 📈 Chiffre d'affaires
- 📊 Mouvements de stock
- 💹 Produits les plus vendus
- 📥 Export données en CSV

---

## 📁 Structure du Projet

```
PFE/
├── backendpharmapulse/
│   ├── config/          # Configuration DB, Mail, Dolibarr
│   ├── controllers/     # Logique métier
│   ├── models/          # Modèles Sequelize
│   ├── routes/          # Endpoints API
│   ├── services/        # Services Dolibarr
│   ├── app.js
│   ├── server.js
│   └── package.json
│
└── pharmapulsedemo/
    ├── src/
    │   ├── components/  # Composants Vue
    │   ├── layout/      # Layout principal
    │   ├── views/       # Pages Vue
    │   ├── router/      # Configuration routing
    │   ├── services/    # Service API
    │   ├── App.vue
    │   ├── main.js
    │   └── style.css    # Tailwind CSS
    ├── index.html
    ├── vite.config.js
    └── package.json
```

---

## 🔌 API Endpoints

### Authentication
- `POST /api/login` - Connexion
- `POST /api/users` - Créer utilisateur
- `POST /api/forgot-password` - Oubli mot de passe
- `POST /api/reset-password/:token` - Réinitialiser mot de passe

### Users
- `GET /api/users` - Lister tous les utilisateurs
- `PUT /api/users/:id` - Modifier utilisateur
- `DELETE /api/users/:id` - Supprimer utilisateur

### Products
- `GET /api/produits` - Lister produits
- `POST /api/produits` - Créer produit
- `PUT /api/produits/:id` - Modifier produit
- `DELETE /api/produits/:id` - Supprimer produit

### Stock
- `GET /api/stocks` - Lister stocks
- `GET /api/stocks/par-entrepot` - Stocks par entrepôt
- `POST /api/stocks` - Créer stock
- `PUT /api/stocks/:id` - Modifier stock
- `DELETE /api/stocks/:id` - Supprimer stock

---

## 🎨 Design et Technologies

### Frontend
- **Vue.js 3** - Framework progressive
- **Vue Router 4** - Routage SPA
- **Axios** - Client HTTP
- **Tailwind CSS** - Framework CSS utilitaire
- **Responsive Design** - Mobile-friendly

### Backend
- **Node.js** - Runtime JavaScript
- **Express.js** - Framework web
- **Sequelize** - ORM SQL
- **MySQL** - Base de données relationnelle
- **Nodemailer** - Gestion emails
- **JWT** - Authentification sécurisée
- **Bcryptjs** - Hachage mot de passe

---

## 🔒 Sécurité

✅ Mots de passe hachés avec bcryptjs (10 salts)
✅ JWT tokens avec expiration (1 jour)
✅ Validation des emails
✅ Protection CORS configurée
✅ Tokens de réinitialisation avec expiration (15 min)

---

## 📧 Configuration Email

L'application utilise **Nodemailer** pour l'email. Configuration pour Gmail:

1. Activez "Accès aux applications moins sécurisées" ou générez un mot de passe d'application
2. Configurez `.env` avec vos identifiants

---

## 🐛 Troubleshooting

### Port déjà utilisé
```bash
# Changez le port dans .env ou server.js
```

### Erreur de connexion à MySQL
```bash
# Vérifiez que MySQL est démarré et les identifiants sont corrects
```

### CORS error
```bash
# Vérifiez que le backend autorise les requêtes depuis le frontend
# Voir app.js - middleware CORS
```

### Token invalide
```bash
# Le token a peut-être expiré, reconnecter-vous
```

---

## 📞 Support et Contact

Pour toute question ou problème, veuillez consulter:
- La documentation Dolibarr: https://wiki.dolibarr.org
- Vue.js: https://vuejs.org
- Express: https://expressjs.com

---

## 📄 Licence

Ce projet est développé à titre éducatif - Projet de fin d'études (PFE)

---

**Version**: 1.0.0
**Dernière mise à jour**: 29 janvier 2026
