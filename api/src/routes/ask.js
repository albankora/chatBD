import { Router } from 'express'
import { inferSQL }    from '../services/llm.js'
import { executeQuery } from '../services/executor.js'
import { getSchemaCtx } from '../services/schema.js'

const router = Router()

router.post('/', async (req, res, next) => {
  try {
    const { question } = req.body
    if (!question) return res.status(400).json({ error: 'question is required' })

    const schemaCtx = await getSchemaCtx()
    const { sql, confidence } = await inferSQL(question, schemaCtx)

    // Safety gate — belt-and-suspenders after LLM validator
    if (/\b(INSERT|UPDATE|DELETE|DROP|TRUNCATE|ALTER)\b/i.test(sql)) {
      return res.status(400).json({ error: 'Unsafe SQL blocked' })
    }

    const { columns, rows } = await executeQuery(sql)
    res.json({ question, sql, confidence, columns, rows })
  } catch (err) {
    next(err)
  }
})

export default router
