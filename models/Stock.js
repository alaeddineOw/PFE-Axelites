const { DataTypes } = require("sequelize");
const sequelize = require("../config/database");

const Stock = sequelize.define("Stock", {
  id: {
    type: DataTypes.INTEGER,
    autoIncrement: true,
    primaryKey: true
  },
  productName: DataTypes.STRING,
  quantity: {
    type: DataTypes.INTEGER,
    defaultValue: 0
  },
  minQuantity: {
    type: DataTypes.INTEGER,
    defaultValue: 10
  },
  price: {
    type: DataTypes.FLOAT,
    defaultValue: 0
  },
  warehouseId: DataTypes.STRING,
  lastUpdated: {
    type: DataTypes.DATE,
    defaultValue: DataTypes.NOW
  }
}, {
  timestamps: true
});

module.exports = Stock;
