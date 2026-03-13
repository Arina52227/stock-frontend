require('dotenv').config();
const ExcelJS = require('exceljs');
const { Pool } = require('pg');

const pool = new Pool({
    connectionString: process.env.DATABASE_URL,
    ssl: { rejectUnauthorized: false }
});

async function importGroups() {
    console.log('--- Старт импорта ГРУПП ---');
    try {
        const workbook = new ExcelJS.Workbook();
        await workbook.xlsx.readFile('./uploads/groups.xlsx'); 
        
        const worksheet = workbook.getWorksheet(1) || workbook.worksheets[0];
        
        console.log(`Читаю лист: ${worksheet.name}, строк: ${worksheet.rowCount}`);

        for (let i = 2; i <= worksheet.rowCount; i++) {
            const row = worksheet.getRow(i);
            
            // Считываем ID (текст) и название
            const id_group = row.getCell(1).value ? row.getCell(1).value.toString().trim() : null;
           

            if (!id_group) continue;

            console.log(`🔹 Добавляю группу: ${id_group} `);
            
            await pool.query(
                'INSERT INTO groups (id_group) VALUES ($1) ON CONFLICT (id_group) DO NOTHING',
                [id_group]
            );
        }

        console.log('--- Группы успешно загружены! ---');
    } catch (err) {
        console.error('❌ ОШИБКА:', err.message);
    } finally {
        await pool.end();
    }
}

importGroups();