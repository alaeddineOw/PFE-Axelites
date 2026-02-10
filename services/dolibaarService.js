const axios = require("axios");
const config = require("../config/dolibarr");

const dolibarrAPI = axios.create({
    baseURL: config.baseURL,
    headers: {
        "DOLAPIKEY": config.apiKey,
        "Content-Type": "application/json"
    }
});

module.exports = dolibarrAPI;