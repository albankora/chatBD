import { useState, useCallback } from 'react'
import { ask } from '../api/client'

export function useChat() {
  const [messages, setMessages] = useState([])
  const [loading, setLoading]   = useState(false)
  const [error, setError]       = useState(null)

  const send = useCallback(async (question) => {
    setError(null)
    setMessages(m => [...m, { role: 'user', text: question }])
    setLoading(true)
    try {
      const data = await ask(question)
      setMessages(m => [...m, { role: 'assistant', ...data }])
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }, [])

  return { messages, loading, error, send }
}
