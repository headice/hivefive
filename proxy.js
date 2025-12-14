const express = require('express');
const axios = require('axios');
const cors = require('cors');

const app = express();
const PORT = 9000;

// Включим CORS для всех запросов
app.use(cors());

// Прокси-эндпоинт для Hive API
app.get('/api/hive/:method', async (req, res) => {
  try {
    const response = await axios.get('https://api.hive.blog', {
      params: {
        jsonrpc: "2.0",
        method: req.params.method,
        params: JSON.parse(req.query.params || '[]'),
        id: 1
      }
    });
    res.json(response.data);
  } catch (error) {
    res.status(500).json({ 
      error: error.message,
      details: error.response?.data 
    });
  }
});

// Старт сервера
app.listen(PORT, () => {
  console.log(`Прокси-сервер запущен на http://localhost:${PORT}`);
});

// В proxy.js
app.get('/api/hive/blocks/:num', async (req, res) => {
  const response = await axios.get('https://api.hive.blog', {
    params: {
      jsonrpc: "2.0",
      method: "condenser_api.get_block",
      params: [parseInt(req.params.num)],
      id: 1
    }
  });
  res.json(response.data);
});