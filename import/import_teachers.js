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
        // Путь к файлу (проверь, что он лежит в папке uploads)
        await workbook.xlsx.readFile('./uploads/teachers.xlsx'); 
        
        const worksheet = workbook.getWorksheet(1) || workbook.worksheets[0];
        console.log(`Лист: ${worksheet.name}, Строк: ${worksheet.rowCount}`);

        for (let i = 2; i <= worksheet.rowCount; i++) {
            const row = worksheet.getRow(i);
            
            // Считываем данные по колонкам со скриншота:
            const rawId = row.getCell(1).value;  // Колонка A (ID)
            const fio = row.getCell(2).text ? row.getCell(2).text.trim() : null; // Колонка B (ФИО)
            const login = row.getCell(3).text ? row.getCell(3).text.trim() : null; // Колонка C (Логин)
            const password = row.getCell(4).text ? row.getCell(4).text.trim() : null; // Колонка D (Пароль)

            const id_teacher = parseInt(rawId);

            // Проверка на пустые строки
            if (!fio || isNaN(id_teacher)) {
                continue; 
            }

            console.log(` ${i}: ID=${id_teacher}, ФИО=${fio}`);

            try {
                await pool.query(
                    `INSERT INTO teachers (id_teacher, fio, login, password) 
                     VALUES ($1, $2, $3, $4) 
                     ON CONFLICT (id_teacher) DO UPDATE SET fio = EXCLUDED.fio`,
                    [id_teacher, fio, login, password]
                );
                console.log(`   ${fio}`);
            } catch (err) {
                console.error(`   ❌ Ошибка в базе на строке ${i}: ${err.message}`);
            }
        }

       

    } catch (err) {
        console.error('--- ❌ КРИТИЧЕСКАЯ ОШИБКА ---');
        console.error(err.message);
    } finally {
        await pool.end();
        
    }
}

// Запуск
importTeachers();