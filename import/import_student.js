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
      
   
        await workbook.xlsx.readFile('./uploads/students.xlsx'); 
        
        const worksheet = workbook.getWorksheet(1) || workbook.worksheets[0];
        if (!worksheet) {
            console.log('Ошибка: Лист не найден');
            return;
        }

        for (let i = 2; i <= worksheet.rowCount; i++) {
            const row = worksheet.getRow(i);
            
            const id_student = row.getCell(1).value; 
            const id_user = row.getCell(2).value;
            const fio = row.getCell(3).value ? row.getCell(3).value.toString().trim() : null;
            
            const id_group = row.getCell(4).value ? row.getCell(4).value.toString().trim() : null;

            if (!fio) continue; 

            console.log(`  [${id_student}] ${fio} ${id_group}`);
            
            await pool.query(
                'INSERT INTO students (id_student,id_user, fio,  id_group) VALUES ($1, $2, $3, $4)',
                [id_student, id_user, fio,  id_group]
            );
        }

    
    } catch (err) {
        console.error('ОШИБКА:', err.message);
    } finally {
        await pool.end();
      
    }
}

// ВАЖНО: Мы должны вызвать функцию, иначе ничего не произойдет!
importStudents();