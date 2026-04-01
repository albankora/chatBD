import { useState, useEffect } from 'react'
import { getHealth } from '../api/client'

export default function StatusBar() {
  const [status, setStatus] = useState(null)

  useEffect(() => {
    getHealth()
      .then(setStatus)
      .catch(() => setStatus({ status: 'error', db: '?', llm: 'unreachable' }))
  }, [])

  if (!status) return <div className="status-bar">Connecting…</div>

  return (
    <div className="status-bar">
      <span className={`dot dot--${status.status === 'ok' ? 'ok' : 'err'}`} aria-hidden="true" />
      DB: {status.db} &nbsp;|&nbsp; LLM: {status.llm}
    </div>
  )
}
