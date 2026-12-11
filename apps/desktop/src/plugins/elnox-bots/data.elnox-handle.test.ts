/**
 * @elnox belongs to the default bot only while its source has no real
 * (pre-reservation) `elnox` profile. With one, the roster shows exactly one
 * @elnox — the real profile — and the default answers to @default, so a
 * typed @elnox reaches the same profile the backend's message_agent does.
 */

import { describe, expect, it, vi } from 'vitest'

import { botHandle, botMentionTag, claimDefaultHandles, mergeMultiSourceRoster, resolveRosterMentions } from './data'
import { previewKind } from './row-helpers'
import type { RosterRow } from './types'

vi.mock('@elnox/plugin-sdk', async () => {
  const { atom } = await import('nanostores')

  return { atom, host: {}, queryClient: undefined, useQuery: vi.fn(), useValue: vi.fn() }
})

vi.mock('./shared', () => ({ getPluginCtx: () => null, ID: 'elnox-bots' }))

function roster(names: string[]): RosterRow[] {
  const local = { profiles: names.map(name => ({ name })) }

  // What Electron's buildAgentRoster reports for a single local source: bare-name handles.
  const union = {
    agents: names.map(profile => ({
      connectionId: 'local',
      connectionKind: 'local' as const,
      connectionLabel: 'This device',
      handle: profile,
      profile,
      targetProfile: profile
    })),
    primaryConnectionId: 'local'
  }

  return mergeMultiSourceRoster(local, union, 'local').profiles as RosterRow[]
}

describe('the @elnox handle', () => {
  it.each([
    [['default', 'researcher'], 'default'],
    [['default', 'elnox', 'researcher'], 'elnox']
  ])('roster %j shows one @elnox and a typed @elnox reaches %s', (names, owner) => {
    const rows = roster(names)
    const handles = rows.map(row => botHandle(row.name, row))

    expect(handles.filter(handle => handle === 'elnox')).toHaveLength(1)
    expect(rows.map(row => botMentionTag(row)).filter(tag => tag === 'elnox')).toHaveLength(1)
    expect(resolveRosterMentions('@elnox ping', rows, { name: 'researcher' }).map(row => row.name)).toEqual([owner])
  })

  it('names the default @default once a real elnox profile holds the handle', () => {
    const rows = roster(['default', 'elnox', 'researcher'])
    const byName = Object.fromEntries(rows.map(row => [row.name, botHandle(row.name, row)]))

    expect(byName).toEqual({ default: 'default', elnox: 'elnox', researcher: 'researcher' })
    expect(resolveRosterMentions('@default ping', rows, { name: 'researcher' }).map(row => row.name)).toEqual(['default'])
  })

  it('keeps each source separate: a remote elnox profile does not rename the local default', () => {
    const rows = claimDefaultHandles<Partial<RosterRow>>([
      { connectionId: 'local', name: 'default' },
      { connectionId: 'mini', name: 'default' },
      { connectionId: 'mini', name: 'elnox' }
    ])

    expect(rows.map(row => botHandle(String(row.name), row))).toEqual(['elnox', 'default', 'elnox'])
  })

  it("never lets a source's stale 'elnox' handle on its default answer @elnox", () => {
    // An older backend labels its default @elnox even beside a real elnox profile.
    const rows = claimDefaultHandles<RosterRow>([
      { connectionId: 'mini', handle: 'elnox', name: 'default', remoteSource: true },
      { connectionId: 'mini', handle: 'elnox', name: 'elnox', remoteSource: true },
      { connectionId: 'local', name: 'researcher' }
    ])

    expect(resolveRosterMentions('@elnox ping', rows, { name: 'researcher' }).map(row => row.name)).toEqual(['elnox'])
  })

  it('names a DM sender in a row preview by its roster handle', () => {
    const rows = claimDefaultHandles<RosterRow>(
      ['default', 'elnox', 'researcher'].map(name => ({ connectionId: 'local', name }))
    )

    const sender = (name: string, list: RosterRow[]) =>
      previewKind(`Message from 🤖 ${name} (@x): hi`, list, 'local').fromBot

    expect([sender('default', rows), sender('elnox', rows)]).toEqual(['default', 'elnox'])
    // No real elnox profile: the default is still @elnox (#89484).
    expect(sender('default', claimDefaultHandles<RosterRow>([{ connectionId: 'local', name: 'default' }]))).toBe(
      'elnox'
    )
  })
})
