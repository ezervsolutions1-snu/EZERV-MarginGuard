import Table from './Table.jsx'

export default function Upload({ file, info, busy, onFile, onRun }) {
  const drop = e => { e.preventDefault(); onFile(e.dataTransfer.files[0]) }
  return (
    <section>
      <label className="drop" onDrop={drop} onDragOver={e => e.preventDefault()}>
        Drop a CSV here or browse
        <input type="file" accept=".csv" onChange={e => onFile(e.target.files[0])} />
      </label>
      {file && <p>{file.name}, {(file.size / 1024).toFixed(1)} KB: {busy || (info ? `${info.rows} rows ready` : 'not loaded')}</p>}
      {info && <>
        <details>
          <summary>Preview data</summary>
          <Table rows={info.preview} columns={info.columns} />
        </details>
        <button onClick={onRun} disabled={!!busy}>Run analysis</button>
      </>}
    </section>
  )
}
