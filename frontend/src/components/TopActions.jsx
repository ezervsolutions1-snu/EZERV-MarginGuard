import Download from './Download.jsx'

export default function TopActions({ rows, id }) {
  return (
    <section>
      <h2>Top merchandising actions</h2>
      {rows.length < 5 && <p className="muted">Only {rows.length} distinct product groups qualified at these thresholds.</p>}
      <ol>{rows.map(r =>
        <li key={r.action}>
          <strong>{r.action}</strong>
          <div className="muted">Bought together in {(r.support * 100).toFixed(1)}% of baskets, confidence {(r.confidence * 100).toFixed(0)}%, lift {r.lift.toFixed(2)}</div>
        </li>)}</ol>
      <Download kind="top-actions" id={id}>Download actions</Download>{' · '}
      <Download kind="baskets" id={id}>Download clean basket dataset</Download>
    </section>
  )
}