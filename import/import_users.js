require('dotenv').config();
const ExcelJS = require('exceljs');
const { Pool } = require('pg');

const pool = new Pool({
    connectionString: process.env.DATABASE_URL,
    ssl: { rejectUnauthorized: false }
});

async function importUsers() {
    

    try {
        const workbook = new ExcelJS.Workbook();
        await workbook.xlsx.readFile('./uploads/users.xlsx');

        const worksheet = workbook.getWorksheet(1) || workbook.worksheets[0];

 
        for (let i = 2; i <= worksheet.rowCount; i++) {
            const row = worksheet.getRow(i);

            const id_user = row.getCell(1).value
                ? Number(row.getCell(1).value)
                : null;

            const login = row.getCell(2).value
                ? row.getCell(2).value.toString().trim()
                : null;

            const password = row.getCell(3).value
                ? row.getCell(3).value.toString().trim()
                : null;

            const role = row.getCell(4).value
                ? row.getCell(4).value.toString().trim().toLowerCase()
                : null;

            if (!id_user || !login || !password || !role) {
                console.log(` ${i}: не заполнены обязательные поля`);
                continue;
            }

            const allowedRoles = ['student', 'teacher', 'admin'];
            if (!allowedRoles.includes(role)) {
                console.log(` ${i}: неверная роль "${role}"`);
                continue;
            }

            console.log(` id=${id_user}, login=${login}, role=${role}`);

            await pool.query(
                `
                INSERT INTO users (id_user, login, password, role)
                VALUES ($1, $2, $3, $4)
                ON CONFLICT (id_user) DO NOTHING
                `,
                [id_user, login, password, role]
            );
        }

        await pool.query(`
            SELECT setval(
                pg_get_serial_sequence('users', 'id_user'),
                (SELECT COALESCE(MAX(id_user), 1) FROM users)
            );
        `);

  
    } catch (err) {
        console.error('ОШИБКА:', err.message);
    } finally {
        await pool.end();
    }
}

importUsers();