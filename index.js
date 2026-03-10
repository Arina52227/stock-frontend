const express = require('express');
const app = express();
const PORT = 5000;

app.get('/', (req, res) => {
    res.send('<h1>Привет! Это сервер электронного журнала.</h1><p>Он работает!</p>');
});

app.listen(PORT, () => {
    console.log(`Сервер запущен! Перейди по адресу: http://localhost:${PORT}`);
});