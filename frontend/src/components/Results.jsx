import { useState } from 'react'
import Table from './Table.jsx'
import Recommendations from './Recommendations.jsx'
import TopActions from './TopActions.jsx'
import Download from './Download.jsx'
import { Bars, Scatter } from './Charts.jsx'

const TABS = { Recommendations: 'recommendations', Rules: 'association-rules',
  Itemsets: 'frequent-itemsets', Products: 'product-frequencies' }

export default function Results({ data, id }) {
  const [tab, setTab] = useState('Recommendations')
  const s = data.summary, sets = data['frequent-itemsets'], rules = data['association-rules']
  const kpis = [['Transactions', s.transactions], ['Unique products', s.unique_products],
    ['Average basket size', s.average_basket_size], ['Frequent itemsets', sets.length], ['Rules', rules.length]]
  return <>
    {data.warning && <p className="warn">{data.warning}</p>}
    <dl>{kpis.map(([k, v]) => <div key={k}><dt>{k}</dt><dd>{v.toLocaleString()}</dd></div>)}</dl>
    <details>
      <summary>Detected {s.transaction_columns.join(' + ')} as transaction and {s.product_columns.join(', ')} as product</summary>
      <p>{s.format}. {s.total_rows} rows, {s.product_entries} valid product entries, {s.excluded_records} excluded records,
        {' '}{s.duplicates_merged} duplicates merged. {s.notes}</p>
    </details>
    <TopActions rows={data['top-actions']} id={id} />
    <section>
      <nav className="tabs">{Object.keys(TABS).map(t =>
        <button key={t} className={t === tab ? 'on' : ''} aria-pressed={t === tab} onClick={() => setTab(t)}>{t}</button>)}
        <span style={{ marginLeft: 'auto' }}>
          <Download key={tab} kind={TABS[tab]} id={id}>Download CSV</Download>
        </span></nav>
      {tab === 'Recommendations' && <>
        <p className="muted">Ideas to test. Association does not show cause or guarantee revenue.</p>
        <Recommendations rows={data.recommendations} /></>}
      {tab === 'Rules' && <>
        <p className="muted">Support: share of baskets with both sides. Confidence: share of antecedent baskets that also hold
          the consequent. Lift: above 1 means they occur together more than chance predicts.</p>
        <Table rows={rules} />
        {rules.length > 0 && <>
          <h3>Top rules by lift</h3>
          <Bars data={rules.slice(0, 10).map(r => ({ rule: `${r.antecedents} → ${r.consequents}`, lift: r.lift }))} label="rule" value="lift" />
          <h3>Support and confidence</h3><Scatter rules={rules} />
        </>}</>}
      {tab === 'Itemsets' && <Table rows={sets} />}
      {tab === 'Products' && <><h3>Top 10 products</h3>
        <Bars data={data['product-frequencies'].slice(0, 10)} label="product" value="transactions" /></>}
    </section>
  </>
}