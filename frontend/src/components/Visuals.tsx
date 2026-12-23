import { useId } from 'react'
import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { display, words, type DataRow } from '../utils/format'

export function Metrics({ data, threshold }: { data: DataRow; threshold: number }) {
  return <div className="kpis">
    {Object.entries(data).map(([key, value]) => <div key={key}>
      <p>{words(key)}{key === 'high_risk' && ' ≥ ' + threshold}</p>
      <strong className={'k-' + key}>{display(key, value)}</strong>
    </div>)}
  </div>
}

const axis = new Intl.NumberFormat('en-IN', { notation: 'compact', maximumFractionDigits: 1 })
const label = (date: string) => new Date(date + (date.length === 7 ? '-01' : '') + 'T00:00:00Z')
  .toLocaleDateString('en-GB', { month: 'short', ...(date.length === 7 ? { year: '2-digit' } : { day: 'numeric' }), timeZone: 'UTC' })

export function Trend({ rows, title }: { rows: DataRow[]; title: string }) {
  const gradient = useId()
  const unit = title.includes('%') ? '%' : ''
  return <div className="plot">
    <ResponsiveContainer width="100%" height="100%" minWidth={0} initialDimension={{width: 360, height: 220}}>
      <AreaChart data={rows.map(row => ({ ...row, value: Number(row.value) }))} margin={{ top: 12, right: 22, left: 0 }}>
        <defs><linearGradient id={gradient} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#898eff" stopOpacity={0.34} />
          <stop offset="1" stopColor="#898eff" stopOpacity={0.01} />
        </linearGradient></defs>
        <CartesianGrid vertical={false} stroke="#32404d" strokeDasharray="3 4" />
        <XAxis dataKey="label" tick={{fill: "#a4b0bc"}} tickFormatter={label} minTickGap={24} tickMargin={8} tickLine={false} />
        <YAxis tick={{fill: "#a4b0bc"}} tickFormatter={value => axis.format(value) + unit} tickLine={false} axisLine={false} width={52} />
        <Tooltip contentStyle={{ background: '#10161d', border: '1px solid #465469', borderRadius: 8 }}
          formatter={value => [String(value) + unit, title.replace(' (%)', '')]} />
        <Area type="linear" dataKey="value" dot={rows.length < 10} strokeWidth={2}
          stroke="#a6aaff" fill={'url(#' + gradient + ')'} isAnimationActive={false} />
      </AreaChart>
    </ResponsiveContainer>
  </div>
}

export function Ranking({ rows, alternate }: { rows: DataRow[]; alternate: boolean }) {
  const max = Math.max(1, ...rows.map(r => Number(r.value)))
  return <ol className={'ranking' + (alternate ? ' alternate' : '')}>
    {rows.map(row => <li key={String(row.label)}>
      <span>{row.label}</span>
      <div><i style={{ width: (100 * Number(row.value) / max) + '%' }} /></div>
      <b>{display('value', Number(row.value))}</b>
    </li>)}
  </ol>
}
