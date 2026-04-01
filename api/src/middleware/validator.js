const BLOCKED = /\b(INSERT|UPDATE|DELETE|DROP|TRUNCATE|ALTER|CREATE|GRANT|REVOKE)\b/i

export function validateSQL(req, res, next) {
  const { sql } = req.body
  if (!sql || BLOCKED.test(sql)) {
    return res.status(400).json({ error: 'Only SELECT queries are permitted' })
  }
  next()
}
