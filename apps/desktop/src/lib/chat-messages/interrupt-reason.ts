// Shared with agent/interrupt_control.py: the runtime wait-for-model sentinel is
// cancellation metadata (never assistant prose), and the unknown fallback is one
// stable line on every surface — no session id, no log path.
export const INTERRUPT_WAITING_FOR_MODEL_STEM = 'Operation interrupted: waiting for model response'
export const INTERRUPT_UNKNOWN_REASON =
  'Operation interrupted: the turn stopped before a reason was recorded.'

const BARE_INTERRUPT_FORMS = ['Operation interrupted.', 'Operation interrupted', 'Operation interrupted…']

/** True when interrupted text carries no reason: empty, the bare placeholder, or the wait sentinel. */
export function isReasonlessInterruptText(text: unknown): boolean {
  if (typeof text !== 'string') {
    return false
  }

  const stripped = text.trim()

  if (!stripped) {
    return true
  }

  return stripped.startsWith(INTERRUPT_WAITING_FOR_MODEL_STEM) || BARE_INTERRUPT_FORMS.includes(stripped)
}
