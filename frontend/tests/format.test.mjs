import test from 'node:test'
import assert from 'node:assert/strict'
import { words, display } from '../src/utils/format.ts'

test('Ticket IDs have no grouping separators', () => assert.equal(display('ticket_id', 11200), '11200'))
test('Metrics retain units', () => {
  assert.equal(display('avg_cpu_pct', '82.3'), '82.3%')
  assert.equal(display('response_min', 15), '15 min')
  assert.equal(display('latency_ms', 23), '23 ms')
})
test('Missing values remain distinct from zero', () => {
  assert.equal(display('memory_pct', null), '—')
  assert.equal(display('memory_pct', 0), '0.0%')
})
test('Time labels use IST', () => assert.match(display('observed_at', '2026-12-23T03:00:00Z'), /8:30.*IST/i))
test('Headings preserve technical abbreviations', () => {
  assert.equal(words('SLA_ANALYSIS'), 'SLA Analysis')
  assert.equal(words('avg_cpu_pct'), 'Avg CPU')
})
