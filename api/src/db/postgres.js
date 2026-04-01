import pg from 'pg'

const pool = new pg.Pool({
  connectionString: process.env.DATABASE_URL,
  max: 5,
})

export default {
  async query(sql, params = []) {
    const client = await pool.connect()
    try {
      await client.query('SET default_transaction_read_only = on')
      const result = await client.query(sql, params)
      return { columns: result.fields.map(f => f.name), rows: result.rows }
    } finally {
      client.release()
    }
  },
}
