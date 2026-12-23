import { useState } from 'react'
import api from '../services/api'
import { useWorkspace } from '../stores/workspaceStore'
import { ArrowLeft, ArrowRight, Download } from 'lucide-react'
import { display, words, type DataRow } from '../utils/format'

export function DataTable({ rows, title }: { rows: DataRow[]; title: string }) {
  const [page, setPage] = useState(0)
  const columns = Object.keys(rows[0]).filter(key => key !== 'resolution_min' || rows.some(row => row[key] != null))
  const first = page * 10
  const end = Math.min(first + 10, rows.length)
  return <>
    <div className="table-wrap" tabIndex={0} role="region" aria-label={title}>
      <table>
        <thead><tr>{columns.map(k => <th key={k}>{k === 'id' ? 'ID' : words(k)}</th>)}</tr></thead>
        <tbody>{rows.slice(first, end).map((row, i) => <tr key={i}>
          {columns.map(k => <td key={k}>
            <span className={['status', 'priority', 'severity', 'coverage', 'outcome'].includes(k) ? 'status ' + row[k] : ''}>{display(k, row[k])}</span>
          </td>)}
        </tr>)}</tbody>
      </table>
    </div>
    {rows.length > 10 && <footer>
      <span>{first + 1}–{end} of {rows.length} rows</span>
      <button aria-label="Previous page" disabled={!page} onClick={() => setPage(page - 1)}><ArrowLeft /></button>
      <button aria-label="Next page" disabled={end >= rows.length} onClick={() => setPage(page + 1)}><ArrowRight /></button>
    </footer>}
  </>
}


export function Export() {
  const { days, dataset } = useWorkspace()
  const filter = days && !['assets', 'infrastructure'].includes(dataset) ? '?days=' + days : ''
  const url = api.defaults.baseURL + '/analytics/reports/' + dataset + '/csv' + filter
  return <div className="row export">
    <div><strong>{words(dataset)} · All matching records</strong><p>UTF-8 CSV · Includes rows beyond the preview</p></div>
    <a href={url} download><Download />Download CSV</a>
  </div>
}
