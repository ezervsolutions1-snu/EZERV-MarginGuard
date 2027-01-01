import { useState } from 'react'
const SIZE = 10

export default function Table({ rows, columns = Object.keys(rows[0] || {}) }) {
  const [sort, setSort] = useState(null)
  const [page, setPage] = useState(0)
  if (!rows.length) return <p>Nothing found. Try lowering the thresholds.</p>
  const sorted = sort ? [...rows].sort((a, b) =>
    (a[sort.key] > b[sort.key] ? 1 : a[sort.key] < b[sort.key] ? -1 : 0) * sort.dir) : rows
  const pages = Math.ceil(rows.length / SIZE)
  const p = Math.min(page, pages - 1)
  return (
    <div className="scroll">
      <table>
        <thead><tr>{columns.map(c =>
          <th key={c} onClick={() => { setSort({ key: c, dir: sort?.key === c ? -sort.dir : -1 }); setPage(0) }}>
            {c}{sort?.key === c ? (sort.dir > 0 ? ' ▲' : ' ▼') : ''}</th>)}</tr></thead>
        <tbody>{sorted.slice(p * SIZE, (p + 1) * SIZE).map((r, i) =>
          <tr key={i}>{columns.map(c => <td key={c}>{r[c]}</td>)}</tr>)}</tbody>
      </table>
      {pages > 1 && <p>
        <button disabled={!p} onClick={() => setPage(p - 1)}>Previous</button> Page {p + 1} of {pages}{' '}
        <button disabled={p === pages - 1} onClick={() => setPage(p + 1)}>Next</button>
      </p>}
    </div>
  )
}
