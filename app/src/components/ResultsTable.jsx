import { useState } from 'react'

const PAGE_SIZE = 20

export default function ResultsTable({ columns, rows }) {
  const [sort, setSort] = useState({ col: null, dir: 'asc' })
  const [page, setPage] = useState(0)

  const sorted = [...rows].sort((a, b) => {
    if (!sort.col) return 0
    const va = a[sort.col], vb = b[sort.col]
    return sort.dir === 'asc'
      ? String(va).localeCompare(String(vb), undefined, { numeric: true })
      : String(vb).localeCompare(String(va), undefined, { numeric: true })
  })

  const pages     = Math.ceil(rows.length / PAGE_SIZE)
  const page_rows = sorted.slice(page * PAGE_SIZE, (page + 1) * PAGE_SIZE)

  function toggleSort(col) {
    setSort(s => s.col === col
      ? { col, dir: s.dir === 'asc' ? 'desc' : 'asc' }
      : { col, dir: 'asc' })
    setPage(0)
  }

  return (
    <div className="results-table-wrap">
      <table className="results-table">
        <thead>
          <tr>
            {columns.map(col => (
              <th key={col} onClick={() => toggleSort(col)}>
                {col} {sort.col === col ? (sort.dir === 'asc' ? '↑' : '↓') : ''}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {page_rows.map((row, i) => (
            <tr key={i}>
              {columns.map(col => <td key={col}>{String(row[col] ?? '')}</td>)}
            </tr>
          ))}
        </tbody>
      </table>
      {pages > 1 && (
        <div className="pagination">
          <button disabled={page === 0} onClick={() => setPage(p => p - 1)}>←</button>
          <span>{page + 1} / {pages}</span>
          <button disabled={page === pages - 1} onClick={() => setPage(p => p + 1)}>→</button>
        </div>
      )}
      <p className="row-count">{rows.length} rows</p>
    </div>
  )
}
