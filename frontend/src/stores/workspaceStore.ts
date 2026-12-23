import { create } from 'zustand'
import { isAxiosError } from 'axios'
import api, { generateWorkspace } from '../services/api'
import type { DeviceType, Intent, Urgency, WorkspaceResponse } from '../types/workspace'

type Device = DeviceType | 'auto'
type Vote = 'LIKE' | 'DISLIKE'
interface State {
  current: WorkspaceResponse | null
  pending: string
  draft: string
  device: Device
  urgency: Urgency
  days: number
  dataset: string
  threshold: number
  period: 'day' | 'month'
  revision: number
  busy: boolean
  error: string
  message: string
  open: (text: string, choice?: Intent, reflow?: boolean) => Promise<void>
  reflow: () => Promise<void>
  feedback: (target?: { id: string; title: string; kind: Vote }) => Promise<void>
}

export function reportDataset(text: string) {
  if (/sla|compliance|service level/i.test(text)) return 'sla'
  if (/security|alert|login/i.test(text)) return 'security'
  if (/asset|inventory|license|hardware/i.test(text)) return 'assets'
  if (/ticket|desk|support/i.test(text)) return 'tickets'
  if (/server|host|infrastructure|cpu/i.test(text)) return 'infrastructure'
  return 'incidents'
}

export function screenType(): DeviceType {
  return window.innerWidth <= 640 ? 'mobile' : window.innerWidth <= 1024 ? 'tablet' : 'desktop'
}

function errorMessage(error: unknown) {
  if (isAxiosError(error) && typeof error.response?.data?.detail === 'string') {
    return error.response.data.detail
  }
  return 'Unable to connect to MorphIQ. Check the backend and database, then try again.'
}

let sequence = 0

export const useWorkspace = create<State>((set, get) => ({
  current: null, pending: '', draft: '', device: 'auto', urgency: 'normal',
  days: 0, dataset: "incidents", threshold: 70, period: 'day', revision: 0,
  busy: false, error: '', message: '',
  async open(input, choice, reflow = false) {
    const text = input.trim()
    const token = ++sequence
    if (text.length < 3 || text.length > 500) {
      set({ pending: '', error: 'Enter an objective of 3 to 500 characters.', message: '', busy: false })
      return
    }
    const { device, urgency } = get()
    set({ busy: true, error: '', ...(!reflow && { draft: text, pending: '', message: '' }) })
    try {
      const result = await generateWorkspace({
        text, confirmed_intent: choice, urgency, device_type: device === 'auto' ? screenType() : device,
      })
      if (token !== sequence) return
      if (result.status === 'clarification_required') {
        set({ pending: text })
      } else {
        set({ current: result, ...(!reflow && {
          pending: '', dataset: reportDataset(text), period: /\b(month|monthly|months)\b/i.test(text) ? 'month' : 'day',
          days: /\btoday\b/i.test(text) ? 1 : /\blast 7 days\b/i.test(text) ? 7 :
            /\blast 30 days\b/i.test(text) ? 30 : /\blast 90 days\b/i.test(text) ? 90 : 0,
        }) })
        if (!reflow) window.scrollTo(0, 0)
      }
    } catch (e) {
      if (token === sequence) set({ error: errorMessage(e) })
    } finally {
      if (token === sequence) set({ busy: false })
    }
  },
  async reflow() {
    const { current, open } = get()
    if (current) await open(current.prediction.input,
      current.selection_source === 'manual' ? current.resolved_intent : undefined, true)
  },
  async feedback(target) {
    const { current, busy, reflow } = get()
    if (!current?.history_id || busy) return
    set({ busy: true, message: '', error: '' })
    try {
      if (target) {
        const { data } = await api.post('/feedback/submit', {
          intent_history_id: current.history_id, component_id: target.id, feedback_type: target.kind,
        })
        set({ message: target.title + ' · Preference saved (' + data.updated_weight + ' points).' })
      } else {
        await api.post('/feedback/reset', {})
        set({ message: 'Component preferences reset.' })
      }
      await reflow()
    } catch (e) {
      set({ error: errorMessage(e), busy: false })
    }
  },
}))
