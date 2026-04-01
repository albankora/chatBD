import { db } from '../db/index.js'

let cache = null

async function fetchColumns() {
  const { rows } = await db.query(`
    SELECT table_name, column_name, data_type
    FROM information_schema.columns
    WHERE table_schema = 'public'
    ORDER BY table_name, ordinal_position
  `)
  const tables = {}
  for (const row of rows) {
    const t = row.table_name || row.TABLE_NAME
    const c = row.column_name || row.COLUMN_NAME
    const d = row.data_type   || row.DATA_TYPE
    tables[t] = tables[t] || []
    tables[t].push(`${c}:${d}`)
  }
  return tables
}

async function fetchRelations() {
  // Works for both Postgres and MySQL via information_schema
  const isMysql = (process.env.DB_TYPE || 'postgres') === 'mysql'

  const sql = isMysql
    ? `SELECT kcu.TABLE_NAME as from_table, kcu.COLUMN_NAME as from_col,
              kcu.REFERENCED_TABLE_NAME as to_table, kcu.REFERENCED_COLUMN_NAME as to_col
       FROM information_schema.KEY_COLUMN_USAGE kcu
       JOIN information_schema.TABLE_CONSTRAINTS tc
         ON kcu.CONSTRAINT_NAME = tc.CONSTRAINT_NAME AND kcu.TABLE_SCHEMA = tc.TABLE_SCHEMA
       WHERE tc.CONSTRAINT_TYPE = 'FOREIGN KEY' AND kcu.TABLE_SCHEMA = DATABASE()`
    : `SELECT kcu.table_name as from_table, kcu.column_name as from_col,
              ccu.table_name as to_table, ccu.column_name as to_col
       FROM information_schema.table_constraints tc
       JOIN information_schema.key_column_usage kcu
         ON tc.constraint_name = kcu.constraint_name AND tc.table_schema = kcu.table_schema
       JOIN information_schema.constraint_column_usage ccu
         ON ccu.constraint_name = tc.constraint_name AND ccu.table_schema = tc.table_schema
       WHERE tc.constraint_type = 'FOREIGN KEY' AND tc.table_schema = 'public'`

  const { rows } = await db.query(sql)
  return rows.map(r => ({
    from: r.from_table || r.FROM_TABLE,
    fromCol: r.from_col || r.FROM_COL,
    to: r.to_table || r.TO_TABLE,
    toCol: r.to_col || r.TO_COL,
  }))
}

export async function getSchemaCtx() {
  if (cache) return cache

  const [tables, relations] = await Promise.all([fetchColumns(), fetchRelations()])

  // "users(id:int, name:text) orders(id:int, user_id:int)"
  const tableStr = Object.entries(tables)
    .map(([t, cols]) => `${t}(${cols.join(', ')})`)
    .join(' ')

  // "orders.user_id->users.id products.category_id->categories.id"
  const relStr = relations
    .map(r => `${r.from}.${r.fromCol}->${r.to}.${r.toCol}`)
    .join(' ')

  cache = relStr ? `${tableStr} | relations: ${relStr}` : tableStr

  return cache
}

export function clearSchemaCache() {
  cache = null
}
