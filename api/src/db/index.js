import postgresClient from './postgres.js'
import mysqlClient    from './mysql.js'

const DB_TYPE = process.env.DB_TYPE || 'postgres'
export const db = DB_TYPE === 'mysql' ? mysqlClient : postgresClient
