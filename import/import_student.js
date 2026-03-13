require('dotenv').config();
const ExcelJS = require('exceljs');
const { Pool } = require('pg');

const pool = new Pool({
    connectionString: process.env.DATABASE_URL,
    ssl: { rejectUnauthorized: false }
});

async function importStudents() {

    try {
        const workbook = new ExcelJS.Workbook();
      
        // Убедись, что путь правильный! Если файл лежит в корне, убери "uploads/"
        await workbook.xlsx.readFile('./uploads/students.xlsx'); 
        
        const worksheet = workbook.getWorksheet(1) || workbook.worksheets[0];
        if (!worksheet) {
            console.log('Ошибка: Лист не найден');
            return;
        }

        console.log(`Лист найден: ${worksheet.name}. Строк в файле: ${worksheet.rowCount}`);

        for (let i = 2; i <= worksheet.rowCount; i++) {
            const row = worksheet.getRow(i);
            
            // Считываем данные согласно твоему порядку в Excel
            const id_student = row.getCell(1).value; // Теперь ID на первом месте
            const fio = row.getCell(2).value ? row.getCell(2).value.toString().trim() : null;
            const login = row.getCell(3).value ? row.getCell(3).value.toString().trim() : null;
            const password = row.getCell(4).value ? row.getCell(4).value.toString().trim() : null;
            const id_group = row.getCell(5).value ? row.getCell(5).value.toString().trim() : null;

            if (!fio) continue; // Пропускаем пустые строки

            console.log(` Загружаю: [${id_student}] ${fio} -> Группа: ${id_group}`);
            
            await pool.query(
                'INSERT INTO students (id_student, fio, login, password, id_group) VALUES ($1, $2, $3, $4, $5)',
                [id_student, fio, login, password, id_group]
            );
        }

        console.log('--- Импорт завершен ---');
    } catch (err) {
        console.error('ПРОИЗОШЛА ОШИБКА:', err.message);
    } finally {
        await pool.end();
        console.log('--- Подключение закрыто ---');
    }
}

// ВАЖНО: Мы должны вызвать функцию, иначе ничего не произойдет!
importStudents();