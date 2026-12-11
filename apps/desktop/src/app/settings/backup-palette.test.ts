import { describe, expect, it } from 'vitest'

import { en } from '@/i18n/en'

import { backupPaletteEntries } from './backup-palette'

describe('Backup & Transfer entry points', () => {
  it('lists exactly one ⌘K row per task', () => {
    expect(backupPaletteEntries(en).map(entry => [entry.id, entry.label])).toEqual([
      ['backup-agent', 'Back up this agent']
    ])
  })


})
