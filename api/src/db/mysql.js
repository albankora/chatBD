import mysql from 'mysql2/promise'

const pool = mysql.createPool({
  host:            process.env.DB_HOST,
  user:            process.env.DB_USER,
  password:        process.env.DB_PASS,
  database:        process.env.DB_NAME,
  connectionLimit: 5,
})

export default {
  async query(sql) {
    const conn = await pool.getConnection()
    try {
      await conn.query('SET SESSION TRANSACTION READ ONLY')
      const [rows, fields] = await conn.query(sql)
      return { columns: fields.map(f => f.name), rows }
    } finally {
      conn.release()
    }
  },
}
