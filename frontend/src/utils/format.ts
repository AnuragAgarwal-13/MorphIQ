export type DataRow = Record<string, string | number | null>
const ist = new Intl.DateTimeFormat('en-IN', {
  day: '2-digit', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit',
  hour12: true, timeZone: 'Asia/Kolkata',
})
const titles: Record<string, string> = {
  active_incidents: 'Open incidents', critical_open: 'Critical open', hosts_online: 'Servers online',
  sla_met_pct: 'SLA compliance', mttr_min: 'Avg resolution', response_min: 'Avg response',
  avg_cpu_pct: 'Avg CPU', avg_ram_pct: 'Avg memory', avg_disk_pct: 'Avg disk',
  cpu_pct: 'CPU', memory_pct: 'Memory', disk_pct: 'Disk', latency_ms: 'Latency',
  resolution_min: 'Resolution', target_min: 'Target', open_tickets: 'Open tickets',
  due_in_30_days: 'Due in 30 days', ticket_id: 'Ticket ID', high_risk: 'Risk score',
  created_at: 'Opened', observed_at: 'Sampled', active_alerts: 'Active alerts',
  coverage_end: 'Coverage ends', owner_team: 'Owner team', in_progress: 'In progress',
}
export function words(text: string) {
  return titles[text] ?? text.replaceAll('_', ' ').toLowerCase().replace(/\b\w/g, c => c.toUpperCase())
    .replace(/\bSla\b/g, 'SLA').replace(/\bIt\b/g, 'IT')
}
export function display(field: string, value: DataRow[string]): string {
  if (value == null || value === '') return '—'
  if (field === 'id' || field.endsWith('_id')) return String(value)
  if (field.endsWith('_pct')) return Number(value).toFixed(1) + '%'
  if (field.endsWith('_min')) return Number(value).toLocaleString('en-IN') + ' min'
  if (field.endsWith('_ms')) return Number(value).toLocaleString('en-IN') + ' ms'
  if (field.endsWith('_at')) return ist.format(new Date(value)) + ' IST'
  return typeof value === 'number' ? value.toLocaleString('en-IN') : value
}
