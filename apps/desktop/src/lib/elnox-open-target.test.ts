import { describe, expect, it } from 'vitest'

import {
  normalizeElnoxOpenString,
  pathFromElnoxDeepLink,
  pathFromOpenDeepLink,
  resolveElnoxOpenPath
} from './elnox-open-target'

describe('normalizeElnoxOpenString', () => {
  it('accepts hash-router paths and strips a leading hash', () => {
    expect(normalizeElnoxOpenString('/index-network/intent/1')).toBe('/index-network/intent/1')
    expect(normalizeElnoxOpenString('#/index-network/intent/1')).toBe('/index-network/intent/1')
  })

  it('maps plugin-scoped elnox:// deep links to the same path', () => {
    expect(normalizeElnoxOpenString('elnox://index-network/intent/1')).toBe('/index-network/intent/1')
    expect(normalizeElnoxOpenString('elnox://index-network/intent/1?focus=true')).toBe(
      '/index-network/intent/1?focus=true'
    )
  })

  it('maps elnox://open/… deep links by stripping the open host', () => {
    expect(normalizeElnoxOpenString('elnox://open/index-network/intent/1')).toBe('/index-network/intent/1')
    expect(normalizeElnoxOpenString('elnox://open/settings/plugins')).toBe('/settings/plugins')
  })

  it('rejects reserved elnox kinds and unsafe paths', () => {
    expect(normalizeElnoxOpenString('elnox://blueprint/morning-brief')).toBeNull()
    expect(normalizeElnoxOpenString('elnox://plugin/install')).toBeNull()
    expect(normalizeElnoxOpenString('https://example.com/x')).toBeNull()
    expect(normalizeElnoxOpenString('/../etc/passwd')).toBeNull()
    expect(normalizeElnoxOpenString('index-network')).toBeNull()
  })
})

describe('resolveElnoxOpenPath', () => {
  it('merges structured path + params', () => {
    expect(resolveElnoxOpenPath({ path: '/index-network/intent/1', params: { focus: 'true' } })).toBe(
      '/index-network/intent/1?focus=true'
    )
  })

  it('resolves href the same as a bare string', () => {
    expect(resolveElnoxOpenPath({ href: 'elnox://index-network/intent/1' })).toBe('/index-network/intent/1')
  })
})

describe('pathFromElnoxDeepLink', () => {
  it('builds the navigate path from a plugin-scoped deep-link payload', () => {
    expect(pathFromElnoxDeepLink('index-network', 'intent/1')).toBe('/index-network/intent/1')
  })

  it('builds the navigate path from elnox://open/… payloads', () => {
    expect(pathFromOpenDeepLink('index-network/intent/1')).toBe('/index-network/intent/1')
    expect(pathFromElnoxDeepLink('open', 'agent/42')).toBe('/agent/42')
  })

  it('ignores reserved kinds', () => {
    expect(pathFromElnoxDeepLink('blueprint', 'morning-brief')).toBeNull()
    expect(pathFromElnoxDeepLink('plugin', 'install')).toBeNull()
  })
})
