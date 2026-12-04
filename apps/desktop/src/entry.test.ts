import { screen } from '@testing-library/dom'
import { afterEach, expect, it, vi } from 'vitest'

const mountOwned = vi.hoisted(() => vi.fn())

vi.mock('./main', () => {
  throw new Error('App chunk unavailable')
})

vi.mock('./app/chat/elnox-chat-root', () => ({ mountElnoxChat: mountOwned }))

afterEach(() => {
  document.body.replaceChildren()
  vi.restoreAllMocks()
  vi.unstubAllGlobals()
  vi.resetModules()
})

it('catches a failed app import at the renderer entry and shows recovery', async () => {
  const root = document.createElement('div')
  root.id = 'root'
  document.body.append(root)
  vi.spyOn(console, 'error').mockImplementation(() => {})

  const reload = vi.fn()
  vi.stubGlobal('location', { reload })

  await import('./entry')

  const button = await screen.findByRole('button', { name: 'Reload' })
  expect(console.error).toHaveBeenCalledOnce()
  expect(reload).not.toHaveBeenCalled()
  button.click()
  expect(reload).toHaveBeenCalledOnce()
})

it('uses the restricted preload and skips the generic renderer boot', async () => {
  const preload = { request: vi.fn(), onEvent: vi.fn(), onClosed: vi.fn() }
  const log = vi.spyOn(console, 'error').mockImplementation(() => {})

  vi.stubGlobal('elnoxChat', preload)
  await import('./entry')
  await vi.waitFor(() => expect(mountOwned).toHaveBeenCalledExactlyOnceWith(preload))
  expect(log).not.toHaveBeenCalled()
})
