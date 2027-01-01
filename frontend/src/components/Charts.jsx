export function Bars({ data, label, value }) {
  const max = Math.max(...data.map(d => d[value]), 0)
  return data.map((d, i) => (
    <div className="bar" key={i} title={`${d[label]}: ${d[value]}`}>
      <span>{d[label]}</span><i style={{ width: `${(d[value] / max) * 45}%` }} /><b>{d[value]}</b>
    </div>
  ))
}

export function Scatter({ rules }) {
  const max = Math.max(...rules.map(r => r.support))
  return (
    <svg viewBox="0 0 400 240" className="scatter" role="img" aria-label="Support against confidence">
      <path d="M40 10V200H390" fill="none" stroke="#999" />
      <text x="215" y="232">Support (0 to {max})</text>
      <text transform="translate(14 110) rotate(-90)">Confidence (0 to 1)</text>
      {rules.slice(0, 500).map((r, i) =>
        <circle key={i} cx={40 + (r.support / max) * 340} cy={200 - r.confidence * 185} r="3.5">
          <title>{`${r.antecedents} → ${r.consequents}: support ${r.support}, confidence ${r.confidence}`}</title>
        </circle>)}
    </svg>
  )
}
