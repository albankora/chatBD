import MessageList from './MessageList.jsx'
import InputBar    from './InputBar.jsx'
import StatusBar   from './StatusBar.jsx'
import { useChat } from '../hooks/useChat.js'

export default function ChatShell() {
  const { messages, loading, error, send } = useChat()

  return (
    <div className="chat-shell">
      <header className="chat-header">
        <h1 className="chat-title">SQL Chat</h1>
        <StatusBar />
      </header>
      <main className="chat-main">
        <MessageList messages={messages} loading={loading} />
      </main>
      {error && <p className="chat-error">{error}</p>}
      <footer className="chat-footer">
        <InputBar onSend={send} disabled={loading} />
      </footer>
    </div>
  )
}
