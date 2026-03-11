require('dotenv').config();
const express = require('express');
const { Pool } = require('pg');
const path = require('path');

const app = express();
const PORT = 5000;

// 1. Настройка подключения к Neon PostgreSQL
const pool = new Pool({
  connectionString: process.env.DATABASE_URL,
  ssl: { rejectUnauthorized: false }
});

// Middleware
app.use(express.static(path.join(__dirname, 'public')));
app.use(express.json());

// --- МАРШРУТЫ ДЛЯ ЖУРНАЛА ---

// 1. Получить список всех групп (для выпадающего списка)
app.get('/api/groups', async (req, res) => {
    try {
        const result = await pool.query('SELECT * FROM groups ORDER BY name');
        res.json(result.rows);
    } catch (err) {
        res.status(500).json({ error: 'Ошибка при получении групп: ' + err.message });
    }
});

// 2. Создать новый урок (Колонка: Дата, Номер пары, ДЗ, Примечание)
app.post('/api/lessons', async (req, res) => {
    const { id_teacher_assignments, lesson_date, lesson_number, homework, description } = req.body;
    try {
        const query = `
            INSERT INTO lessons (id_teacher_assignments, lesson_date, lesson_number, homework, description)
            VALUES ($1, $2, $3, $4, $5) 
            RETURNING *`;
        // Если дата не передана (null), база сама подставит CURRENT_DATE благодаря DEFAULT
        const result = await pool.query(query, [id_teacher_assignments, lesson_date, lesson_number, homework, description]);
        res.status(201).json(result.rows[0]);
    } catch (err) {
        res.status(500).json({ error: 'Не удалось создать урок: ' + err.message });
    }
});

// 3. Выставить/изменить оценку или "нб" в клетке
app.post('/api/grades', async (req, res) => {
    const { id_student, id_lesson, grade } = req.body;
    try {
        // Логика: если оценка для этого студента на этот урок уже есть - обновляем, если нет - создаем
        const query = `
            INSERT INTO grades (id_student, id_lesson, grade)
            VALUES ($1, $2, $3)
            ON CONFLICT (id_student, id_lesson) 
            DO UPDATE SET grade = EXCLUDED.grade
            RETURNING *`;
        const result = await pool.query(query, [id_student, id_lesson, grade]);
        res.json(result.rows[0]);
    } catch (err) {
        res.status(500).json({ error: 'Ошибка при сохранении оценки: ' + err.message });
    }
});

// 4. Счетчик часов (Выводит например "10 / 72")
app.get('/api/stats/:assignmentId', async (req, res) => {
    const { assignmentId } = req.params;
    try {
        // Считаем количество уроков
        const lessonCountRes = await pool.query(
            'SELECT COUNT(*) FROM lessons WHERE id_teacher_assignments = $1', 
            [assignmentId]
        );
        // Получаем общий план часов из нагрузки
        const totalHoursRes = await pool.query(
            'SELECT total_hours FROM teacher_assignments WHERE id_teacher_assignments = $1',
            [assignmentId]
        );
        
        const count = parseInt(lessonCountRes.rows[0].count);
        const total = totalHoursRes.rows[0] ? totalHoursRes.rows[0].total_hours : 72;
        const currentHours = count * 2; // 1 пара = 2 часа
        
        res.json({
            current: currentHours,
            total: total,
            display: `${currentHours} / ${total}`
        });
    } catch (err) {
        res.status(500).json({ error: err.message });
    }
});

// 5. Тестовый маршрут проверки связи с БД
app.get('/test-db', async (req, res) => {
    try {
        const result = await pool.query('SELECT NOW()');
        res.send(`Связь с базой установлена! Время в базе: ${result.rows[0].now}`);
    } catch (err) {
        res.status(500).send('Ошибка подключения: ' + err.message);
    }
});

app.listen(PORT, () => {
    console.log(`Сервер летит на порту ${PORT}`);
    console.log(`Проверить базу: http://localhost:${PORT}/test-db`);
});