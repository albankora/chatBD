import 'dotenv/config'

export const PORT     = process.env.PORT     || 3001
export const DB_TYPE  = process.env.DB_TYPE  || 'postgres'
export const LLM_URL  = process.env.LLM_URL  || 'http://localhost:5001'
