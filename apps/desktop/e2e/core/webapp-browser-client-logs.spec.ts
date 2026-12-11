/**
 * Real-build Webapp proof of redacted browser client-log capture and boot-failure recovery:
 *  - `console.warn`, `console.error`, `unhandledrejection`, and `[boot]` timings are
 *    captured into `window.elnoxDesktop.getRecentLogs()` with secrets, tokens, tickets,
 *    headers, and `/api/` query strings redacted before storage, while `revealLogs()`
 *    remains safely disabled (`ok: false`);
 *  - on a boot failure, BootFailureOverlay exposes "Show recent logs" and renders the
 *    redacted browser logs on separate lines.
 */

import * as fs from 'node:fs'
import * as path from 'node:path'

import { expect, test } from '@playwright/test'

import { composer, webappLaunchLink, withWebapp } from './harness'

test('Webapp captures redacted browser client logs while keeping revealLogs disabled', async () => {
  await withWebapp('browser-client-logs', async (sandbox, _provider, browser) => {

    const link = webappLaunchLink(sandbox)
    const context = await browser.newContext({ viewport: { width: 1280, height: 860 } })

    try {
      const page = await context.newPage()
      await page.goto(link)
      await expect(composer(page)).toBeVisible({ timeout: 60_000 })

      const secrets = {
        apiTicket: 'e2e_api_ticket_secret_9876543210',
        bearer: 'e2e_bearer_secret_9876543210',
        hdr: 'e2e_hdr_session_secret_9876543210',
        rej: 'e2e_rej_secret_9876543210',
        sk: 'sk-proj-e2eSecretKeyValue1234567890'
      }

      const bridgeSnapshot = await page.evaluate(async s => {
        console.warn(`ws warn Authorization: Bearer ${s.bearer} X-Elnox-Session-Token: ${s.hdr}`)
        console.error(`fetch failed GET /api/ws?ticket=${s.apiTicket}&profile=work key=${s.sk}`)

        const rejectionEvent = new Event('unhandledrejection')
        Object.defineProperty(rejectionEvent, 'reason', {
          value: new Error(`promise failed ws_ticket=${s.rej}`)
        })
        window.dispatchEvent(rejectionEvent)

        const desktop = (
          window as Window & {
            elnoxDesktop?: {
              getRecentLogs: () => Promise<{ lines: string[]; path: string }>
              revealLogs: () => Promise<{ error?: string; ok: boolean; path: string }>
            }
          }
        ).elnoxDesktop!
        const recent = await desktop.getRecentLogs()
        const reveal = await desktop.revealLogs()

        return { recent, reveal }
      }, secrets)

      expect(bridgeSnapshot.reveal.ok).toBe(false)
      expect(bridgeSnapshot.recent.path).toBe('')
      const localJoined = bridgeSnapshot.recent.lines.join('\n')
      expect(localJoined).toContain('[browser warn]')
      expect(localJoined).toContain('[browser error]')
      expect(localJoined).toContain('[browser rejection]')
      expect(localJoined).toContain('/api/ws?[REDACTED]')

      for (const secret of Object.values(secrets)) {
        expect(localJoined).not.toContain(secret)
      }
    } finally {
      await context.close()
    }
  })
})

test('Webapp boot failure overlay reveals redacted captured browser logs on separate lines', async () => {
  await withWebapp('browser-client-logs-bootfail', async (sandbox, _provider, browser) => {
    const link = webappLaunchLink(sandbox)
    const context = await browser.newContext({ viewport: { width: 1280, height: 860 } })

    try {
      const page = await context.newPage()

      await page.route('**/api/webapp/socket-ticket*', async route => {
        if (route.request().method() !== 'POST') {
          await route.continue()

          return
        }

        await route.fulfill({ body: 'Bad Gateway', contentType: 'text/plain', status: 502 })
      })

      await page.goto(link)
      const dialog = page.getByRole('dialog', { name: /Elnox couldn't start/i })
      await expect(dialog).toBeVisible({ timeout: 60_000 })

      const showLogsBtn = dialog.getByRole('button', { name: /show recent logs/i })
      await expect(showLogsBtn).toBeVisible()
      await showLogsBtn.click()

      const logText = await dialog.locator('[data-selectable-text="true"]').last().innerText()
      expect(logText).toContain('\n')
      expect(logText).toMatch(/\[boot\]|\[browser (?:warn|error)\]/)
      expect(logText).not.toMatch(/ticket=[A-Za-z0-9_-]{12,}/)
    } finally {
      await context.close()
    }
  })
})
