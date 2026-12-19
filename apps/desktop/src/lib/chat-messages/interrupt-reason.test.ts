import { describe, expect, it } from 'vitest'

import {
  INTERRUPT_UNKNOWN_REASON,
  isReasonlessInterruptText
} from './interrupt-reason'

describe('interrupt reason text', () => {
  it('uses the shared unknown fallback sentence', () => {
    expect(INTERRUPT_UNKNOWN_REASON).toBe(
      'Operation interrupted: the turn stopped before a reason was recorded.'
    )
  })

  it('treats the wait sentinel and bare placeholders as reasonless', () => {
    expect(isReasonlessInterruptText('Operation interrupted: waiting for model response (1.2s elapsed).')).toBe(true)
    expect(isReasonlessInterruptText('Operation interrupted.')).toBe(true)
    expect(isReasonlessInterruptText('Operation interrupted')).toBe(true)
    expect(isReasonlessInterruptText('  ')).toBe(true)
    expect(isReasonlessInterruptText('')).toBe(true)
  })

  it('keeps reasoned interrupt lines and ordinary prose', () => {
    expect(isReasonlessInterruptText('Operation interrupted: system stop (gateway shutdown).')).toBe(false)
    expect(isReasonlessInterruptText('Operation interrupted: stopped by user.')).toBe(false)
    expect(isReasonlessInterruptText('Here is what I found before Stop.')).toBe(false)
    expect(isReasonlessInterruptText(null)).toBe(false)
  })
})
