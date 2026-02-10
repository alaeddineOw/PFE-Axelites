const express = require("express");
const router = express.Router();
const produitController = require("../controllers/produitController");

router.get("/", produitController.getProduits);
router.post("/", produitController.createProduct);
router.put("/:id", produitController.updateProduct);
router.delete("/:id", produitController.deleteProduct);

module.exports = router;