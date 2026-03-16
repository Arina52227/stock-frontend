require('dotenv').config();
const ExcelJS = require('exceljs');
const { Pool } = require('pg');

const pool = new Pool({
    connectionString: process.env.DATABASE_URL,
    ssl: { rejectUnauthorized: false }
});

async function importTeachers() {
  

    try {
        const workbook = new ExcelJS.Workbook();
        await workbook.xlsx.readFile('./uploads/teachers.xlsx');

        const worksheet = workbook.getWorksheet(1) || workbook.worksheets[0];

       

        for (let i = 2; i <= worksheet.rowCount; i++) {
            const row = worksheet.getRow(i);

            const id_teacher = row.getCell(1).value
                ? Number(row.getCell(1).value)
                : null;

            const id_user = row.getCell(2).value
                ? Number(row.getCell(2).value)
                : null;

            const surname = row.getCell(3).value
                ? row.getCell(3).value.toString().trim()
                : null;

            const name = row.getCell(4).value
                ? row.getCell(4).value.toString().trim()
                : null;

            const patronymic = row.getCell(5).value
                ? row.getCell(5).value.toString().trim()
                : null;

            if (!id_teacher || !id_user || !surname || !name || !patronymic) {
                console.log(` ${i}: не заполнены обязательные поля`);
                continue;
            }

            const userCheck = await pool.query(
                'SELECT id_user, role FROM users WHERE id_user = $1',
                [id_user]
            );

            if (userCheck.rowCount === 0) {
                console.log(`${i}: user с id_user=${id_user} не найден`);
                continue;
            }

            if (userCheck.rows[0].role !== 'teacher') {
                console.log(` ${i}: user с id_user=${id_user} имеет роль "${userCheck.rows[0].role}", а нужна "teacher"`);
                continue;
            }

            console.log(`id_teacher=${id_teacher}, id_user=${id_user}, ${surname} ${name} ${patronymic}`);

            await pool.query(
                `
                INSERT INTO teachers (id_teacher, id_user, surname, name, patronymic)
                VALUES ($1, $2, $3, $4, $5)
                ON CONFLICT (id_teacher) DO NOTHING
                `,
                [id_teacher, id_user, surname, name, patronymic]
            );
        }

        await pool.query(`
            SELECT setval(
                pg_get_serial_sequence('teachers', 'id_teacher'),
                (SELECT COALESCE(MAX(id_teacher), 1) FROM teachers)
            );
        `);

   
    } catch (err) {
        console.error('ОШИБКА:', err.message);
    } finally {
        await pool.end();
    }
}

importTeachers();