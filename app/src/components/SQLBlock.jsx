export default function SQLBlock({ sql, confidence }) {
  return (
    <div className="sql-block">
      <pre><code>{sql}</code></pre>
      {confidence != null && (
        <span className="confidence">confidence: {(confidence * 100).toFixed(1)}%</span>
      )}
    </div>
  )
}
