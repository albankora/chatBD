import 'dotenv/config'
import express from 'express'
import { PORT } from './config.js'
import askRoute    from './routes/ask.js'
import schemaRoute from './routes/schema.js'
import healthRoute from './routes/health.js'
import { errorHandler } from './middleware/errorHandler.js'

const app = express()

app.use(express.json())

// CORS — allow the React dev server
app.use((req, res, next) => {
  res.setHeader('Access-Control-Allow-Origin', '*')
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type')
  res.setHeader('Access-Control-Allow-Methods', 'GET, POST, DELETE, OPTIONS')
  if (req.method === 'OPTIONS') return res.sendStatus(204)
  next()
})

app.use('/api/ask',    askRoute)
app.use('/api/schema', schemaRoute)
app.use('/api/health', healthRoute)

app.use(errorHandler)

app.listen(PORT, () => console.log(`API listening on :${PORT}  DB=${process.env.DB_TYPE || 'postgres'}`))
