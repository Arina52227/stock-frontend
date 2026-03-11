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

// 2. Middleware для понимания JSON (должен быть в начале)
app.use(express.json());

// --- МАРШРУТЫ API (Должны быть ДО express.static) ---

// 1. Получить ВСЕ оценки для таблицы (Исправленный запрос!)
app.get('/api/all-grades', async (req, res) => {
    try {
        const query = `
            SELECT 
                s.fio AS student, 
                l.lesson_date AS date, 
                g.grade 
            FROM grades g
            JOIN students s ON g.id_student = s.id_student
            JOIN lessons l ON g.id_lesson = l.id_lesson
            ORDER BY l.lesson_date DESC
        `;
        const result = await pool.query(query);
        res.json(result.rows);
    } catch (err) {
        console.error(err);
        res.status(500).json({ error: 'Ошибка при получении оценок: ' + err.message });
    }
});

// 2. Получить список всех групп
app.get('/api/groups', async (req, res) => {
    try {
        const result = await pool.query('SELECT * FROM groups ORDER BY name');
        res.json(result.rows);
    } catch (err) {
        res.status(500).json({ error: 'Ошибка при получении групп: ' + err.message });
    }
});

// 3. Создать новый урок
app.post('/api/lessons', async (req, res) => {
    const { id_teacher_assignments, lesson_date, lesson_number, homework, description } = req.body;
    try {
        const query = `
            INSERT INTO lessons (id_teacher_assignments, lesson_date, lesson_number, homework, description)
            VALUES ($1, $2, $3, $4, $5) 
            RETURNING *`;
        const result = await pool.query(query, [id_teacher_assignments, lesson_date, lesson_number, homework, description]);
        res.status(201).json(result.rows[0]);
    } catch (err) {
        res.status(500).json({ error: 'Не удалось создать урок: ' + err.message });
    }
});

// 4. Выставить/изменить оценку
app.post('/api/grades', async (req, res) => {
    const { id_student, id_lesson, grade } = req.body;
    try {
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

// 5. Статистика (счетчик часов)
app.get('/api/stats/:assignmentId', async (req, res) => {
    const { assignmentId } = req.params;
    try {
        const lessonCountRes = await pool.query('SELECT COUNT(*) FROM lessons WHERE id_teacher_assignments = $1', [assignmentId]);
        const totalHoursRes = await pool.query('SELECT total_hours FROM teacher_assignments WHERE id_teacher_assignments = $1', [assignmentId]);
        
        const count = parseInt(lessonCountRes.rows[0].count);
        const total = totalHoursRes.rows[0] ? totalHoursRes.rows[0].total_hours : 0;
        res.json({ current: count * 2, total: total, display: `${count * 2} / ${total}` });
    } catch (err) {
        res.status(500).json({ error: err.message });
    }
});

// 6. Подключение статических файлов (HTML)
app.use(express.static(path.join(__dirname, 'public')));

// 7. Тестовый маршрут
app.get('/test-db', async (req, res) => {
    try {
        const result = await pool.query('SELECT NOW()');
        res.send(`Связь с базой установлена! Время в базе: ${result.rows[0].now}`);
    } catch (err) {
        res.status(500).send('Ошибка подключения: ' + err.message);
    }
});

app.listen(PORT, () => {
    console.log(`🚀 Сервер летит на порту ${PORT}`);
});