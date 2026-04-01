import { Router } from 'express'
import { getSchemaCtx, clearSchemaCache } from '../services/schema.js'

const router = Router()

router.get('/', async (req, res, next) => {
  try {
    const schema = await getSchemaCtx()
    res.json({ schema })
  } catch (err) {
    next(err)
  }
})

router.delete('/cache', (req, res) => {
  clearSchemaCache()
  res.json({ message: 'Schema cache cleared' })
})

export default router
