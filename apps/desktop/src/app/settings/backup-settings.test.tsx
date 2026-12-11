import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter } from 'react-router'
import { afterEach, describe, expect, it, vi } from 'vitest'


import { BackupSettings } from './backup-settings'

const mocks = vi.hoisted(() => ({
  backup: vi.fn(),
  configFile: true,
  pending: false
}))

vi.mock('../hooks/use-host-support', () => ({
  useHostSupport: () => ({ configFile: mocks.configFile, pending: mocks.pending, realBrowserProfile: true })
}))

vi.mock('@/lib/elnox-cloud-agents', () => ({
  backup: mocks.backup
}))

afterEach(() => {
  cleanup()
  mocks.configFile = true
  mocks.pending = false
  mocks.backup.mockReset()
  window.document.documentElement.removeAttribute('data-elnox-desktop-host')
})

const renderPage = () =>
  render(
    <MemoryRouter initialEntries={['/settings?tab=backup']}>
      <BackupSettings />
    </MemoryRouter>
  )

async function startTransfer() {
  fireEvent.click(await screen.findByRole('button', { name: /Agent One/ }))
  fireEvent.click(screen.getByRole('checkbox'))
  fireEvent.click(screen.getByRole('button', { name: 'Replace Agent One' }))
}

describe('Back up this agent', () => {
  it('is off, with the reason, on an agent whose settings live in remote configuration', async () => {
    mocks.configFile = false
    renderPage()

    const button = screen.getByRole('button', { name: 'Back up' })
    expect(button).toHaveProperty('disabled', true)
    expect(screen.getByText(/remote configuration/)).toBeTruthy()
    fireEvent.click(button)
    expect(mocks.backup).not.toHaveBeenCalled()
  })

  it('waits for the machine to say what it supports before offering Back up', () => {
    mocks.pending = true
    renderPage()

    expect(screen.getByRole('button', { name: 'Back up' })).toHaveProperty('disabled', true)
  })

  it('stays available on a machine with a config file', () => {
    renderPage()

    expect(screen.getByRole('button', { name: 'Back up' })).toHaveProperty('disabled', false)
    expect(screen.queryByText(/remote configuration/)).toBeNull()
  })
})
