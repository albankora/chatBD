import { useState } from 'react'

export default function InputBar({ onSend, disabled }) {
  const [value, setValue] = useState('')

  function handleSubmit(e) {
    e.preventDefault()
    const q = value.trim()
    if (!q || disabled) return
    onSend(q)
    setValue('')
  }

  return (
    <form className="input-bar" onSubmit={handleSubmit}>
      <input
        type="text"
        className="input-bar__field"
        placeholder="Ask a question about your data…"
        value={value}
        onChange={e => setValue(e.target.value)}
        disabled={disabled}
        aria-label="Question input"
      />
      <button
        type="submit"
        className="input-bar__btn"
        disabled={disabled || !value.trim()}
        aria-label="Send"
      >
        Send
      </button>
    </form>
  )
}
