import { db } from '../db/index.js'

export async function executeQuery(sql) {
  return db.query(sql)
}
