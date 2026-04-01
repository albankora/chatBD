import SQLBlock from './SQLBlock.jsx'
import ResultsTable from './ResultsTable.jsx'

export default function MessageBubble({ message }) {
  const { role, text, sql, confidence, columns, rows } = message

  return (
    <div className={`bubble bubble--${role}`}>
      {text && <p className="bubble-text">{text}</p>}
      {sql && <SQLBlock sql={sql} confidence={confidence} />}
      {columns && rows && rows.length > 0 && (
        <ResultsTable columns={columns} rows={rows} />
      )}
      {columns && rows && rows.length === 0 && (
        <p className="no-results">No rows returned.</p>
      )}
    </div>
  )
}
