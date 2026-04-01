import { LLM_URL } from '../config.js'

export async function inferSQL(question, schemaContext) {
  const res = await fetch(`${LLM_URL}/infer`, {
    method:  'POST',
    headers: { 'Content-Type': 'application/json' },
    body:    JSON.stringify({ question, schema_context: schemaContext }),
  })
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    throw new Error(body.error || `LLM error ${res.status}`)
  }
  return res.json() // { sql, confidence }
}
