const express = require("express");
const router = express.Router();
const user = require("../controllers/user.controller");

router.get("/users", user.getAllUsers);
router.post("/login", user.login);
router.post("/users", user.createUser);
router.post("/forgot-password", user.forgotPassword);
router.post("/reset-password/:token", user.resetPassword);
router.put("/users/:id", user.updateUser);
router.delete("/users/:id", user.deleteUser);

module.exports = router;
