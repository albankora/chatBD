import { Router } from 'express'
import { LLM_URL, DB_TYPE } from '../config.js'

const router = Router()

router.get('/', async (req, res) => {
  let llmStatus = 'unknown'
  try {
    const r = await fetch(`${LLM_URL}/health`)
    const body = await r.json()
    llmStatus = body.status === 'ok' ? 'ok' : 'degraded'
  } catch {
    llmStatus = 'unreachable'
  }

  res.json({ status: 'ok', db: DB_TYPE, llm: llmStatus })
})

export default router
