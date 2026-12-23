import { useEffect, useState } from 'react'
import { ThumbsDown, ThumbsUp } from 'lucide-react'
import { DataTable, Export } from '../components/DataTable'
import { Metrics, Ranking, Trend } from '../components/Visuals'
import { getAnalytics } from '../services/api'
import { useWorkspace } from '../stores/workspaceStore'
import type { UIComponent } from '../types/workspace'
import type { DataRow } from '../utils/format'

type Result = DataRow | DataRow[]
const requests = new Map<string, Promise<Result>>()

function CardData({ item, query }: { item: UIComponent; query: string }) {
  const [result, setResult] = useState<Result | 'failed'>()
  const threshold = useWorkspace(s => s.threshold)
  const source = item.data_source
  useEffect(() => {
    let active = true
    // Several cards can share one request, including the table and its CSV export.
    const key = source + query
    let request = requests.get(key)
    if (!request) {
      request = getAnalytics<Result>(source, JSON.parse(query)).finally(() => requests.delete(key))
      requests.set(key, request)
    }
    request.then(data => { if (active) setResult(data) },
      () => { if (active) setResult('failed') })
    return () => { active = false }
  }, [source, query])

  if (!result) return <p role="status" className="placeholder">Loading data…</p>
  if (result === 'failed') return <p role="alert" className="placeholder">Couldn’t load this data. Check the API and refresh.</p>
  if (!Array.isArray(result)) return <Metrics data={result} threshold={threshold} />
  if (!result.length) return <p className="placeholder">No matching records. Try a wider date range or a lower alert threshold.</p>
  switch (item.type) {
    case 'line_chart': return <Trend rows={result} title={item.title} />
    case 'bar_chart': return <Ranking rows={result} alternate={['services', 'resources', 'locations', 'causes', 'queues'].includes(source)} />
    case 'report': return <Export />
    default: return <DataTable rows={result} title={item.title} />
  }
}

export function ComponentRenderer({ item }: { item: UIComponent }) {
  const { busy, feedback, threshold, period, days, dataset, revision } = useWorkspace()
  const params: Record<string, string | number> = {}
  if (days) params.days = days
  if (['high_risk', 'alert_metrics'].includes(item.data_source)) params.threshold = threshold
  if (item.type === 'line_chart') params.period = period
  if (item.data_source === 'report') params.dataset = dataset
  const query = JSON.stringify(params)
  return <section tabIndex={-1} id={item.id} className={'panel data-card ' + item.priority + (item.column_span === 6 ? ' half' : '')}>
    <header className="row">
      <h3>{item.title}</h3>
      <div className="row votes">
        <span>{item.score}% relevance</span>
        {item.preference_weight !== 0 && <b>{item.preference_weight > 0 ? '+' : ''}{item.preference_weight}</b>}
        {(['LIKE', 'DISLIKE'] as const).map(kind => {
          const up = kind === 'LIKE'
          const caption = (up ? 'Prioritize ' : 'Deprioritize ') + item.title
          return <button key={kind} title={caption} aria-label={caption}
            disabled={busy || (up ? item.preference_weight >= 20 : item.preference_weight <= -20)}
            onClick={() => feedback({ id: item.id, title: item.title, kind })}>
            {up ? <ThumbsUp /> : <ThumbsDown />}
          </button>
        })}
      </div>
    </header>
    {item.type === 'table' && !['report', 'coverage', 'inventory', 'host_health', 'team_performance'].includes(item.data_source)
      && <p className="caption">Showing up to 100 matches. Use Reports for the full dataset.</p>}
    <CardData item={item} key={query + ':' + revision} query={query} />
  </section>
}
