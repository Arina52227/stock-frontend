const express = require('express');
const path = require('path'); // Этот модуль помогает правильно находить папки в системе
const app = express();
const PORT = 5000;

// 1. Говорим серверу: "Все картинки, стили и HTML-файлы бери из папки public"
app.use(express.static(path.join(__dirname, 'public')));

// 2. Настройка, чтобы сервер мог читать данные, которые пользователи вводят в формы
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

// 3. Главная страница: когда пользователь заходит на сайт, отдаем ему файл index.html
app.get('/', (req, res) => {
    res.sendFile(path.join(__dirname, 'public', 'index.html'));
});

// 4. Запуск сервера
app.listen(PORT, () => {
    console.log(`---`);
    console.log(`СЕРВЕР ДИПЛОМА ЗАПУЩЕН`);
    console.log(`Адрес: http://localhost:${PORT}`);
    console.log(`---`);
});