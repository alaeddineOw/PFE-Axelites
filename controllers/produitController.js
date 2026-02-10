const dolibarrAPI = require("../services/dolibaarService");
const Product = require("../models/Product");

// Récupérer de Dolibarr ET de la BD locale
exports.getProduits = async (req, res) => {
    try {
        // Essayer de récupérer de Dolibarr d'abord
        try {
            const response = await dolibarrAPI.get("/products?limit=100");
            const dolibarrProducts = response.data || [];
            
            // Mapper les produits Dolibarr
            const mappedProducts = dolibarrProducts.map(p => ({
                id: p.id,
                name: p.label || p.ref,
                ref: p.ref,
                price: p.price || p.price_net || 0,
                stock: p.stock || 0,
                category: p.categ_id || 'Non défini',
                active: p.status === 1
            }));
            
            res.json(mappedProducts);
        } catch (dolibarrError) {
            // Si Dolibarr échoue, utiliser la BD locale
            const localProducts = await Product.findAll();
            res.json(localProducts);
        }
    } catch (error) {
        console.error(error.message);
        res.status(500).json({ message: "Erreur lors de la récupération des produits" });
    }
};

// Créer un produit localement
exports.createProduct = async (req, res) => {
    try {
        const product = await Product.create(req.body);
        res.status(201).json(product);
    } catch (error) {
        res.status(400).json({ error: error.message });
    }
};

// Modifier un produit
exports.updateProduct = async (req, res) => {
    try {
        await Product.update(req.body, { where: { id: req.params.id } });
        const product = await Product.findByPk(req.params.id);
        res.json(product);
    } catch (error) {
        res.status(400).json({ error: error.message });
    }
};

// Supprimer un produit
exports.deleteProduct = async (req, res) => {
    try {
        await Product.destroy({ where: { id: req.params.id } });
        res.json({ message: "Produit supprimé" });
    } catch (error) {
        res.status(400).json({ error: error.message });
    }
};