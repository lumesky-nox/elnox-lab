import { describe, expect, it } from 'vitest'

import { isElnoxCloudUrl } from './elnox-cloud'

describe('isElnoxCloudUrl', () => {
  it('recognises production and staging agent hosts, nothing else', () => {
    expect(isElnoxCloudUrl('https://ares-3009.agents.nousresearch.com')).toBe(true)
    expect(isElnoxCloudUrl('https://ares--app.agents.staging-nousresearch.com/')).toBe(true)
    expect(isElnoxCloudUrl('https://agents.nousresearch.com.evil.example')).toBe(false)
    expect(isElnoxCloudUrl('https://my-box.tailnet.ts.net')).toBe(false)
    expect(isElnoxCloudUrl('not a url')).toBe(false)
    expect(isElnoxCloudUrl(undefined)).toBe(false)
  })
})
