# 📊 Guide d'Utilisation - PharmaPulse Dashboard

## 🎯 Vue d'ensemble

Bienvenue dans PharmaPulse! Ce guide vous aidera à naviguer et utiliser toutes les fonctionnalités du système.

---

## 🔐 1. Authentification

### Connexion
1. Accédez à `http://localhost:5173/login`
2. Entrez votre email et mot de passe
3. Cliquez sur "Se connecter"

### Mot de passe oublié
1. Sur la page de connexion, cliquez sur "Mot de passe oublié?"
2. Entrez votre email
3. Vérifiez votre boîte mail pour le lien de réinitialisation
4. Créez un nouveau mot de passe

---

## 📊 2. Dashboard

Le dashboard affiche une vue d'ensemble de votre pharmacie.

### Cartes de statistiques (Haut de page)
- **Total Produits** - Nombre de produits en stock
- **Stock Total** - Quantité totale de tous les produits
- **Produits Critiques** - Produits nécessitant un réapprovisionnement urgent
- **Valeur Stock** - Valeur totale du stock en DT

### Top 5 Produits par Stock
Visualisez les 5 produits avec le plus de stock avec barres de progression.

### Activité Récente
Consultez les dernières actions système (synchronisations, ajouts d'utilisateurs, etc.)

### État du Inventaire
Vue synthétique en 3 catégories:
- 🟢 **Stock Optimal** - Stock suffisant
- 🟡 **Stock Faible** - À renouveler bientôt
- 🔴 **Stock Critique** - Action immédiate requise

---

## 🏥 3. Gestion des Produits

### Lister les produits
1. Cliquez sur "Produits" dans le menu latéral
2. Visualisez tous les produits sous forme de tableau

### Rechercher un produit
1. Utilisez le champ "Rechercher un produit"
2. Tapez le nom ou le code du produit
3. Les résultats se filtrent en temps réel

### Filtrer par catégorie
1. Cliquez sur "Filtres"
2. Sélectionnez une catégorie
3. Cliquez "Appliquer"

### Ajouter un produit
1. Cliquez sur "Ajouter Produit"
2. Remplissez les champs:
   - Nom du produit
   - Code produit (unique)
   - Catégorie
   - Prix
   - Stock initial
3. Cliquez "Enregistrer"

### Modifier un produit
1. Cliquez "Éditer" sur la ligne du produit
2. Modifiez les informations
3. Cliquez "Enregistrer"

### Supprimer un produit
1. Cliquez "Supprimer" sur la ligne du produit
2. Confirmez la suppression

### Indicateurs de stock
- 🟢 **Vert** - Stock optimal (≥50 unités)
- 🟡 **Jaune** - Stock faible (10-49 unités)
- 🔴 **Rouge** - Stock critique (<10 unités)

---

## 📦 4. Gestion des Stocks

### Lister les stocks
1. Cliquez sur "Stocks" dans le menu latéral
2. Consultez l'état complet du stock par produit

### Statistiques rapides
En haut de la page:
- Total Articles - Nombre de produits
- Quantité Totale - Somme de tous les stocks
- Stock Faible - Produits à renouveler
- Critique - Produits en rupture

### Trier le tableau
Cliquez sur l'en-tête d'une colonne pour trier:
- Produit
- Entrepôt
- Quantité
- Stock Min
- Valeur
- Statut

### Ajouter un stock
1. Cliquez "Ajouter Stock"
2. Remplissez:
   - Nom du produit
   - Quantité
   - Quantité minimale
   - Prix unitaire
   - Entrepôt
3. Cliquez "Enregistrer"

### Modifier un stock
1. Cliquez "Modifier" sur une ligne
2. Mettez à jour les quantités
3. Cliquez "Enregistrer"

### Export CSV
1. Cliquez "Export"
2. Le fichier `stocks.csv` se télécharge
3. Ouvrez-le dans Excel ou Google Sheets

### Statuts du stock
- 🟢 **Optimal** - Stock ≥50 unités
- 🟡 **Faible** - 10-49 unités
- 🟠 **Critique** - 1-9 unités
- ⚫ **Rupture** - 0 unités

---

## 👥 5. Gestion des Utilisateurs

### Lister les utilisateurs
1. Cliquez sur "Utilisateurs" dans le menu latéral
2. Visualisez tous les utilisateurs

### Statistiques utilisateurs
- Total Utilisateurs - Nombre total de comptes
- Actifs - Utilisateurs actifs
- Inactifs - Utilisateurs désactivés

### Ajouter un utilisateur
1. Cliquez "Ajouter Utilisateur"
2. Remplissez:
   - Prénom et Nom
   - Email
   - Mot de passe
   - Rôle (Utilisateur/Manager/Admin)
3. Cochez "Utilisateur actif" pour l'activer
4. Cliquez "Enregistrer"

### Rôles disponibles
- 👤 **Utilisateur** - Accès en lecture seule
- 👔 **Manager** - Gestion stocks + stocks
- 👨‍💼 **Admin** - Accès complet

### Modifier un utilisateur
1. Cliquez "Éditer" sur la ligne
2. Modifiez les informations
3. Cliquez "Enregistrer"

### Désactiver un utilisateur
1. Cliquez "Éditer"
2. Décochez "Utilisateur actif"
3. Cliquez "Enregistrer"

### Supprimer un utilisateur
1. Cliquez "Supprimer"
2. Confirmez

---

## 📈 6. Rapports et Analyses

### Sélectionner une période
Choisissez parmi:
- Cette semaine
- Ce mois
- Ce trimestre
- Cette année

### Statistiques principales
- 💰 Chiffre d'affaires - Revenu total
- 📦 Mouvement Stock - Nombre de mouvements
- 💳 Transactions - Nombre total de transactions

### Graphiques
- **Évolution du Stock** - Répartition des statuts stock
- **Produits les Plus Vendus** - Top 5 produits

### Tableau des transactions
Visualisez toutes les transactions récentes:
- Date
- Type (Entrée/Sortie)
- Produit
- Quantité
- Montant
- Statut

### Exporter les rapports
1. Cliquez "Exporter"
2. Le fichier CSV se télécharge
3. Importez-le dans Excel ou Google Sheets

---

## ⚙️ 7. Paramètres et Actions

### Déconnexion
1. En bas de la sidebar, cliquez "Déconnexion"
2. Vous êtes redirigé vers la page de connexion

### Profil utilisateur
En haut à droite:
- Avatar avec initiales de votre nom
- Affichage du rôle
- Notifications (si disponibles)

---

## 🚨 8. Alertes et Notifications

### Alertes stock
- ⚠️ Stock faible - Moins de 10 unités
- 🔴 Rupture - 0 unités

### Recommandations
Le système vous avertit automatiquement de:
- Produits à renouveler
- Utilisateurs récemment ajoutés
- Synchronisations réussies/échouées

---

## 💡 9. Conseils et Bonnes Pratiques

### ✅ À faire
- ✔️ Synchronisez régulièrement avec Dolibarr
- ✔️ Vérifiez les stocks critiques quotidiennement
- ✔️ Archivez les rapports mensuellement
- ✔️ Maintenez les mots de passe à jour
- ✔️ Sauvegardez régulièrement les données

### ❌ À éviter
- ❌ Ne partagez pas vos identifiants
- ❌ N'oubliez pas de vous déconnecter
- ❌ Ne supprimez pas des produits actifs sans vérification
- ❌ N'ignorez pas les alertes stock
- ❌ Ne modifiez pas les données historiques

---

## 📞 10. Support et Dépannage

### Le tableau est vide?
1. Vérifiez votre connexion internet
2. Recharger la page (F5)
3. Vérifiez que le serveur backend fonctionne

### Les données ne se mettent pas à jour?
1. Attendez quelques secondes
2. Cliquez sur "Actualiser" ou rechargez la page
3. Vérifiez la connexion Dolibarr

### Je ne peux pas ajouter un produit?
1. Vérifiez votre rôle (Admin ou Manager requis)
2. Vérifiez que tous les champs obligatoires sont remplis
3. Vérifiez qu'un produit avec le même code n'existe pas

### Session expirée?
1. Vous serez redirigé vers la connexion
2. Reconnectez-vous
3. Votre session dure 24 heures

---

## 🎓 11. Formation Rapide

### Pour débuter en 5 minutes
1. ✅ Connectez-vous
2. ✅ Consultez le Dashboard
3. ✅ Explorez la liste des produits
4. ✅ Vérifiez les stocks critiques
5. ✅ Consultez un rapport

### Pour gérer complètement
- 📚 Lisez ce guide entièrement
- 🎯 Pratiquez chaque fonction
- 💪 Explorez les rapports avancés
- 🤝 Entraînez les autres utilisateurs

---

**Dernière mise à jour:** 29 janvier 2026
**Version:** 1.0.0

Pour toute question, contactez l'administrateur système.
