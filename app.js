const express = require("express");
const cors = require("cors");
require("dotenv").config();
const sequelize = require("./config/database");

const app = express();

// ✅ Configuration CORS détaillée
const corsOptions = {
  origin: ["http://localhost:5173", "http://localhost:5174", "http://127.0.0.1:5173", "http://127.0.0.1:5174"],
  credentials: true,
  methods: ["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
  allowedHeaders: ["Content-Type", "Authorization"]
};
app.use(cors(corsOptions));
app.use(express.json());

// Routes
const produitRoutes = require("./routes/produitRoutes");
app.use("/api/produits", produitRoutes);

const stockRoutes = require("./routes/stockRoutes");
app.use("/api/stocks", stockRoutes);

app.use("/api", require("./routes/user.routes"));

// Sync DB
sequelize.sync().then(() =>
  console.log("✅ Base de données synchronisée")
);

module.exports = app;