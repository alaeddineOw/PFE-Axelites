const dolibarrAPI = require("../services/dolibaarService");
const Stock = require("../models/Stock");

// Récupérer les stocks (BD locale + Dolibarr)
exports.getStocks = async (req, res) => {
  try {
    // Essayer Dolibarr d'abord
    try {
      const stockRes = await dolibarrAPI.get("/stocks?limit=100");
      const stocks = stockRes.data || [];
      
      // Mapper les stocks Dolibarr
      const mappedStocks = stocks.map(s => ({
        id: s.id,
        productName: s.product_label || s.product_id,
        quantity: s.qty || s.quantity || 0,
        price: s.price || 0,
        warehouseId: s.warehouse_id || 'Principal',
        minQuantity: s.seuil || 10
      }));
      
      res.json(mappedStocks);
    } catch (dolibarrError) {
      // Si Dolibarr échoue, utiliser la BD locale
      const localStocks = await Stock.findAll();
      res.json(localStocks);
    }
  } catch (error) {
    console.error(error.message);
    res.status(500).json({ message: "Erreur récupération stocks" });
  }
};

// Stocks par entrepôt
exports.getStocksParEntrepot = async (req, res) => {
  try {
    const entrepotFiltre = req.query.entrepot;

    try {
      // Récupérer les entrepôts
      const entrepotsRes = await dolibarrAPI.get("/warehouses");
      const entrepots = entrepotsRes.data;

      // Récupérer les produits
      const produitsRes = await dolibarrAPI.get("/products?limit=100");
      const produits = produitsRes.data;

      let resultat = [];

      for (let produit of produits) {
        const stockRes = await dolibarrAPI.get(
          `/stockmovements?product_id=${produit.id}`
        );

        for (let mouvement of (stockRes.data || [])) {
          const entrepot = entrepots.find(
            e => e.id == mouvement.warehouse_id
          );

          if (!entrepot) continue;

          if (entrepotFiltre && entrepot.label !== entrepotFiltre) {
            continue;
          }

          resultat.push({
            produit: produit.label,
            entrepot: entrepot.label,
            quantite: mouvement.qty
          });
        }
      }

      res.json(resultat);
    } catch (dolibarrError) {
      const stocks = await Stock.findAll();
      res.json(stocks);
    }

  } catch (error) {
    console.error(error.message);
    res.status(500).json({ message: "Erreur récupération stocks" });
  }
};

// Créer un stock
exports.createStock = async (req, res) => {
  try {
    const stock = await Stock.create(req.body);
    res.status(201).json(stock);
  } catch (error) {
    res.status(400).json({ error: error.message });
  }
};

// Modifier un stock
exports.updateStock = async (req, res) => {
  try {
    await Stock.update(req.body, { where: { id: req.params.id } });
    const stock = await Stock.findByPk(req.params.id);
    res.json(stock);
  } catch (error) {
    res.status(400).json({ error: error.message });
  }
};

// Supprimer un stock
exports.deleteStock = async (req, res) => {
  try {
    await Stock.destroy({ where: { id: req.params.id } });
    res.json({ message: "Stock supprimé" });
  } catch (error) {
    res.status(400).json({ error: error.message });
  }
};
