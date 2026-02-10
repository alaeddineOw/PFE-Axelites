const User = require("../models/User");
const bcrypt = require("bcryptjs");
const jwt = require("jsonwebtoken");
const crypto = require("crypto");
const mailer = require("../config/mail");

/* ================== GET ALL USERS ================== */
exports.getAllUsers = async (req, res) => {
  try {
    const users = await User.findAll({
      attributes: { exclude: ["password", "resetToken", "resetTokenExpire"] }
    });
    res.json(users);
  } catch (e) {
    res.status(400).json({ error: e.message });
  }
};

/* ================== AJOUT UTILISATEUR ================== */
exports.createUser = async (req, res) => {
  try {
    const hashed = await bcrypt.hash(req.body.password, 10);
    const user = await User.create({
      nom: req.body.nom || req.body.firstname,
      email: req.body.email,
      password: hashed,
      role: req.body.role || "MAGASINIER"
    });
    res.status(201).json(user);
  } catch (e) {
    res.status(400).json({ error: e.message });
  }
};

/* ================== LOGIN ================== */
exports.login = async (req, res) => {
  const user = await User.findOne({ where: { email: req.body.email } });
  if (!user) return res.status(404).json({ message: "Utilisateur introuvable" });

  const match = await bcrypt.compare(req.body.password, user.password);
  if (!match) return res.status(401).json({ message: "Mot de passe incorrect" });

  const token = jwt.sign(
    { id: user.id, role: user.role },
    process.env.JWT_SECRET,
    { expiresIn: "1d" }
  );

  res.json({ 
    token, 
    user: {
      id: user.id,
      firstname: user.nom,
      email: user.email,
      role: user.role
    }
  });
};

/* ================== MOT DE PASSE OUBLIÉ ================== */
exports.forgotPassword = async (req, res) => {
  const user = await User.findOne({ where: { email: req.body.email } });
  if (!user) return res.status(404).json({ message: "Email introuvable" });

  const token = crypto.randomBytes(32).toString("hex");
  user.resetToken = token;
  user.resetTokenExpire = new Date(Date.now() + 15 * 60 * 1000);
  await user.save();

  const link = `http://localhost:5173/reset-password/${token}`;

  await mailer.sendMail({
    to: user.email,
    subject: "Réinitialisation mot de passe - PharmaPulse",
    html: `<p>Cliquez ici : <a href="${link}">Réinitialiser</a></p>`
  });

  res.json({ message: "Email envoyé" });
};

/* ================== RESET PASSWORD ================== */
exports.resetPassword = async (req, res) => {
  const user = await User.findOne({
    where: {
      resetToken: req.params.token,
      resetTokenExpire: { [require("sequelize").Op.gt]: new Date() }
    }
  });

  if (!user) return res.status(400).json({ message: "Token invalide" });

  user.password = await bcrypt.hash(req.body.password, 10);
  user.resetToken = null;
  user.resetTokenExpire = null;
  await user.save();

  res.json({ message: "Mot de passe modifié" });
};

/* ================== MODIFIER ================== */
exports.updateUser = async (req, res) => {
  try {
    await User.update(req.body, { where: { id: req.params.id } });
    res.json({ message: "Utilisateur modifié" });
  } catch (e) {
    res.status(400).json({ error: e.message });
  }
};

/* ================== SUPPRIMER ================== */
exports.deleteUser = async (req, res) => {
  try {
    await User.destroy({ where: { id: req.params.id } });
    res.json({ message: "Utilisateur supprimé" });
  } catch (e) {
    res.status(400).json({ error: e.message });
  }
};
