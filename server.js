const app = require("./app");

const PORT = process.env.PORT || 3000;

app.listen(PORT, () => {
    console.log(`Backend Pharmapulse est lancé sur le port ${PORT}`);
});
