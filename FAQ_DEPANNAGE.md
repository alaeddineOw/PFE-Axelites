# 🆘 Dépannage - FAQ et Solutions

## 🔴 Erreurs Courantes et Solutions

### 1. **Erreur: Port 3000 déjà utilisé**

```
Error: listen EADDRINUSE: address already in use :::3000
```

**Solution:**
```bash
# Trouver le processus utilisant le port
lsof -i :3000  # macOS/Linux
netstat -ano | findstr :3000  # Windows

# Tuer le processus
kill -9 <PID>  # macOS/Linux
taskkill /PID <PID> /F  # Windows

# Ou utiliser un autre port dans .env
PORT=3001
```

---

### 2. **Erreur: Impossible de se connecter à MySQL**

```
SequelizeConnectionRefusedError: connect ECONNREFUSED 127.0.0.1:3306
```

**Solution:**
```bash
# Vérifier que MySQL est démarré
# Windows
mysql --version
net start MySQL80  # ou votre version

# macOS
brew services start mysql

# Linux
sudo systemctl start mysql

# Vérifier les identifiants dans .env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=yourpassword
```

---

### 3. **Erreur: CORS Error dans le navigateur**

```
Access to XMLHttpRequest blocked by CORS policy
```

**Solution:**
Vérifiez `backendpharmapulse/app.js`:
```javascript
const cors = require('cors');
app.use(cors({
  origin: 'http://localhost:5173',
  credentials: true
}));
```

---

### 4. **Erreur: JWT Token Invalid ou Expired**

```
Error: Invalid token or Token expired
```

**Solution:**
```bash
# Token expire après 24h
# Reconnectez-vous pour en obtenir un nouveau

# Ou modifiez le JWT_SECRET dans .env:
JWT_SECRET=new_super_secret_key

# Redémarrez le backend
npm start
```

---

### 5. **Erreur: Email ne s'envoie pas**

```
Error sending email: connect ECONNREFUSED
```

**Solution 1 - Gmail:**
```
MAIL_HOST=smtp.gmail.com
MAIL_PORT=587
MAIL_USER=votre_email@gmail.com
MAIL_PASSWORD=votre_mot_de_passe_app  // Pas le mot de passe Gmail!
```

**Solution 2 - Activer "Accès moins sécurisé":**
1. Allez sur myaccount.google.com/security
2. Activez "Accès aux applis moins sécurisées"

**Solution 3 - Utiliser une autre adresse:**
```
MAIL_HOST=smtp.outlook.com
MAIL_PORT=587
MAIL_USER=votre_email@outlook.com
```

---

### 6. **Erreur: Dolibarr API Key Invalid**

```
Error: DOLAPIKEY invalid or missing
```

**Solution:**
1. Allez dans Dolibarr → Paramètres → Utilisateur
2. Créez une nouvelle clé API
3. Mettez à jour `.env`:
```
DOLIBARR_URL=http://localhost/dolibarr/api/index.php
DOLIBARR_API_KEY=votre_cle_api_valide
```

---

### 7. **Erreur: npm: command not found**

```
command not found: npm
```

**Solution:**
```bash
# Installer Node.js depuis https://nodejs.org
# Windows: Téléchargez l'installateur
# macOS: brew install node
# Linux: sudo apt install nodejs npm

# Vérifier l'installation
node --version
npm --version
```

---

### 8. **Erreur: Vue Router 404**

```
The requested URL was not found on this server
```

**Solution:**
Vérifiez `src/router/index.js`:
```javascript
const router = createRouter({
  history: createWebHistory(),
  routes: [
    // Toutes vos routes définies ici
  ]
})
```

---

### 9. **Page blanche après connexion**

**Causes possibles:**
1. JWT Token non sauvegardé
2. Route non configurée
3. Erreur dans les composants

**Solution:**
```javascript
// Vérifiez localStorage
console.log(localStorage.getItem('token'))

// Vérifiez la console du navigateur (F12)
// Vérifiez que MainLayout.vue est importé
```

---

### 10. **Erreur: req.params undefined**

```
TypeError: Cannot read property 'id' of undefined
```

**Solution:**
```javascript
// Assurez-vous que la route capture l'ID
router.put('/products/:id', controller.updateProduct)

// Et utilisez-le correctement
const { id } = req.params
```

---

## ⚠️ Avertissements Courants

### Les données Dolibarr ne s'affichent pas

**Vérification:**
```bash
# Tester l'API Dolibarr directement
curl -H "DOLAPIKEY: votre_clé" http://localhost/dolibarr/api/index.php/products

# Vérifier les logs backend
# Regarder dans la console du serveur Node
```

**Solution:**
- Vérifiez la connexion Dolibarr
- Vérifiez la clé API
- Vérifiez les permissions utilisateur
- Vérifiez le URL de base Dolibarr

---

### Les styles ne s'appliquent pas

**Vérification:**
1. Vérifiez que Tailwind CSS est importé dans `main.js`
2. Vérifiez que `style.css` contient `@tailwind`
3. Rechargez la page (Ctrl+F5)

**Solution:**
```javascript
// Dans src/main.js
import './style.css'

// Dans src/style.css
@tailwind base;
@tailwind components;
@tailwind utilities;
```

---

### Les images/icônes ne s'affichent pas

**Solution:**
```bash
# Les icônes SVG sont inline dans les composants
# Assurez-vous que les chemins sont corrects

# Pour les images, ajoutez-les dans public/
# ou importez-les dans src/assets/
```

---

## 💾 Problèmes de Base de Données

### Les tables ne sont pas créées

**Solution:**
```javascript
// Redémarrez le serveur pour créer les tables
npm start

// Ou forcez la synchronisation dans database.js:
sequelize.sync({ force: true })  // ⚠️ Supprime les données!
```

### Les données persistent pas

**Cause:** Mode `force: true` redémarre les tables

**Solution:**
```javascript
// Utilisez force: false en production
sequelize.sync({ force: false })
```

---

## 🔍 Debugging Tips

### Activer les logs détaillés

```javascript
// Dans backend/app.js
process.env.NODE_ENV = 'development'

// Ou ajouter un logger
const logger = require('winston')
```

### Inspecter le localStorage

```javascript
// Dans console du navigateur
console.log(localStorage)
console.log(localStorage.getItem('token'))
```

### Vérifier les requêtes réseau

```
Appuyez sur F12 → Onglet Network
Regardez les status codes HTTP
Cherchez les erreurs 401, 403, 500
```

---

## 🚀 Performance

### L'application est lente

**Vérifications:**
1. Ouvrez DevTools (F12)
2. Allez dans Performance/Lighthouse
3. Cherchez les bottlenecks

**Solutions:**
- Lazy load les images
- Minifiez le CSS/JS
- Optimisez les requêtes API
- Utilisez un CDN pour les assets statiques

---

## 🔐 Problèmes de Sécurité

### Mot de passe stocké en clair

**Solution:** C'est déjà résolu avec bcryptjs!
```javascript
const hashedPassword = await bcrypt.hash(password, 10)
```

### JWT Token exposé

**Bonnes pratiques:**
- Stockez uniquement dans localStorage
- Envoyez dans header: `Authorization: Bearer token`
- Utilisez HTTPS en production
- Régénérez tous les 24h

### CORS trop permissif

**Solution:** Restreignez l'origin
```javascript
app.use(cors({
  origin: 'https://votredomaine.com',  // Spécifique!
  credentials: true
}))
```

---

## 📞 Obtenir de l'Aide

### Ressources Officielles
- [Vue.js Docs](https://vuejs.org)
- [Express Docs](https://expressjs.com)
- [Sequelize Docs](https://sequelize.org)
- [Dolibarr API](https://wiki.dolibarr.org/index.php/API)

### Forums
- Stack Overflow (tag: vue.js, express)
- Vue Discord: https://discord.com/invite/HBherRA
- Dolibarr Forum: https://github.com/Dolibarr

### Logs Importants
```bash
# Frontend
# F12 → Console tab
# Cherchez les erreurs rouges

# Backend
# Console du serveur Node
# Ligne où ça s'arrête

# MySQL
# /var/log/mysql/error.log  (Linux)
# C:\ProgramData\MySQL\MySQL Server 8.0\Data  (Windows)
```

---

## ✅ Checklist de Déploiement

Avant de déployer:
- [ ] Tous les .env configurés
- [ ] CORS restreint au domaine réel
- [ ] HTTPS activé
- [ ] Backups des données
- [ ] Tests complets réussis
- [ ] Logs activés
- [ ] Rate limiting configuré
- [ ] Validations côté serveur
- [ ] HTTPS/SSL certificat valide
- [ ] Monitoring en place

---

## 🆘 Contacter le Support

Si vous avez des problèmes non résolus:

1. **Collectez les infos:**
   - Version Node.js: `node -v`
   - Erreur complète (copie/paste)
   - Logs du serveur
   - Version navigateur

2. **Créez un issue sur GitHub** avec:
   ```
   **Description du problème:**
   [Description]
   
   **Étapes pour reproduire:**
   1. ...
   2. ...
   
   **Environnement:**
   - OS: Windows/Mac/Linux
   - Node: v16.0.0
   - npm: 8.0.0
   
   **Logs d'erreur:**
   [Logs complète]
   ```

---

**Dernière mise à jour:** 29 janvier 2026
**Version:** 1.0.0

N'hésitez pas à chercher dans cette documentation ou sur les ressources officielles! 🚀
