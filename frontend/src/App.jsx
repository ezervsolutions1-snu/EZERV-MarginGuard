import { useState } from 'react'
import { api } from './api.js'
import Upload from './components/Upload.jsx'
import Results from './components/Results.jsx'

const SLIDERS = [['support', 'Minimum support', 0.001, 0.2, 0.001],
  ['confidence', 'Minimum confidence', 0, 1, 0.05], ['lift', 'Minimum lift', 0, 5, 0.1]]

export default function App() {
  const [file, setFile] = useState(null)
  const [info, setInfo] = useState(null)
  const [data, setData] = useState(null)
  const [busy, setBusy] = useState('')
  const [error, setError] = useState('')
  const [params, setParams] = useState({ support: 0.005, confidence: 0.3, lift: 1 })

  async function task(label, fn) {
    setBusy(label); setError('')
    try { await fn() } catch (e) { setError(e.message) }
    setBusy('')
  }
  const onFile = f => {
    if (!f || busy) return
    setFile(f); setInfo(null); setData(null)
    const body = new FormData(); body.append('file', f)
    task('uploading', async () => setInfo(await api('/api/upload', { method: 'POST', body })))
  }
  const onRun = () => {
    setData(null)
    task('analysing', async () => setData(await api('/api/analyze', { method: 'POST',
      headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ id: info.id, ...params }) })))
  }

  return (
    <main>
      <header><strong>EZERV MarginGuard</strong><h1>Market Basket Analysis</h1>
        <p>Discover product associations and generate actionable retail recommendations.</p></header>
      <section className="sliders">{SLIDERS.map(([key, label, min, max, step]) =>
        <label key={key}>{label}: {params[key]}
          <input type="range" {...{ min, max, step }} value={params[key]} disabled={!!busy}
            onChange={e => { setParams({ ...params, [key]: +e.target.value }); setData(null) }} />
        </label>)}</section>
      <Upload {...{ file, info, busy, onFile, onRun }} />
      {error && <p className="warn" role="alert">{error}</p>}
      {data && <Results data={data} id={info.id} />}
    </main>
  )
}
