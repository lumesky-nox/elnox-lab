import type { ErrorSurface } from '@/lib/error-surface'
import { $desktopMetricsGate, DESKTOP_BUTTON_ACTIONS, recordAction, recordFriction } from '@/store/desktop-metrics'

// Transcript virtualization and split panes can mount the same failed turn more than once.
const shown = new WeakSet<ErrorSurface>()

export function recordFreePlanLimitShown(surface: ErrorSurface): void {
  if ($desktopMetricsGate.get() === 'on' && !shown.has(surface)) {
    shown.add(surface)
    recordFriction('limit_card_shown', 'free_plan_limit')
  }
}

export function recordFreePlanPlansClick(): void {
  recordAction(DESKTOP_BUTTON_ACTIONS.viewPlans, 'click')
}
