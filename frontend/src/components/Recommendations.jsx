import { useState } from 'react'
const SIZE = 8

export default function Recommendations({ rows }) {
  const [filter, setFilter] = useState('All')
  const [page, setPage] = useState(0)
  if (!rows.length) return <p>No rules found. Try lowering the thresholds.</p>
  const shown = rows.filter(r => filter === 'All' || r.category === filter)
  const pages = Math.ceil(shown.length / SIZE)
  return <>
    <nav className="chips">{['All', ...new Set(rows.map(r => r.category))].map(c =>
      <button key={c} className={c === filter ? 'on' : ''} onClick={() => { setFilter(c); setPage(0) }}>
        {c} ({c === 'All' ? rows.length : rows.filter(r => r.category === c).length})</button>)}</nav>
    {shown.slice(page * SIZE, (page + 1) * SIZE).map(r =>
      <article key={r.antecedents + '|' + r.consequents}>
        <h3>{r.antecedents} → {r.consequents}</h3>
        <p>{r.action}</p>
        <p className="muted">{r.explanation}</p>
        <p className="muted">Support {(r.support * 100).toFixed(1)}%, confidence {(r.confidence * 100).toFixed(0)}%, lift {r.lift.toFixed(2)}</p>
      </article>)}
    {pages > 1 && <p>
      <button disabled={!page} onClick={() => setPage(page - 1)}>Previous</button> Page {page + 1} of {pages}{' '}
      <button disabled={page === pages - 1} onClick={() => setPage(page + 1)}>Next</button></p>}
  </>
}
