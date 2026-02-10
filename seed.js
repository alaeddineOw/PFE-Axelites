/**
 * Script pour créer les utilisateurs de test
 * À exécuter une seule fois: node seed.js
 */

require('dotenv').config();
const sequelize = require('./config/database');
const User = require('./models/User');
const bcrypt = require('bcryptjs');

async function seedDatabase() {
  try {
    // Synchroniser la DB
    await sequelize.sync();
    console.log('✅ Base de données synchronisée');

    // Vérifier si l'utilisateur existe déjà
    const existingUser = await User.findOne({ where: { email: 'test@test.com' } });
    
    if (existingUser) {
      console.log('ℹ️  Utilisateur test@test.com existe déjà');
      process.exit(0);
    }

    // Créer l'utilisateur de test
    const hashedPassword = await bcrypt.hash('password123', 10);
    
    const user = await User.create({
      nom: 'Utilisateur Test',
      email: 'test@test.com',
      password: hashedPassword,
      role: 'ADMIN'
    });

    console.log('✅ Utilisateur de test créé avec succès!');
    console.log('   Email: test@test.com');
    console.log('   Password: password123');
    console.log('   Role: ADMIN');

    // Créer d'autres utilisateurs de test (optionnel)
    const users = [
      { nom: 'Magasinier Test', email: 'magasinier@test.com', role: 'MAGASINIER' },
      { nom: 'Pharmacien Test', email: 'pharmacien@test.com', role: 'PHARMACIEN' }
    ];

    for (const userData of users) {
      const exists = await User.findOne({ where: { email: userData.email } });
      if (!exists) {
        const hashed = await bcrypt.hash('password123', 10);
        await User.create({
          nom: userData.nom,
          email: userData.email,
          password: hashed,
          role: userData.role
        });
        console.log(`✅ ${userData.email} créé`);
      }
    }

    console.log('\n✅ Seed complété!');
    process.exit(0);

  } catch (error) {
    console.error('❌ Erreur lors du seed:', error.message);
    process.exit(1);
  }
}

seedDatabase();
