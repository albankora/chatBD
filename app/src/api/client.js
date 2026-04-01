const BASE = import.meta.env.VITE_API_URL || 'http://localhost:3001'

export async function ask(question) {
  const res = await fetch(`${BASE}/api/ask`, {
    method:  'POST',
    headers: { 'Content-Type': 'application/json' },
    body:    JSON.stringify({ question }),
  })
  if (!res.ok) {
    const { error } = await res.json()
    throw new Error(error)
  }
  return res.json() // { question, sql, confidence, columns, rows }
}

export async function getSchema() {
  const res = await fetch(`${BASE}/api/schema`)
  return res.json()
}

export async function getHealth() {
  const res = await fetch(`${BASE}/api/health`)
  return res.json()
}
