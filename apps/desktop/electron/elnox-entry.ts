import { app } from 'electron'

import { probeElnoxNativeWindow } from './elnox-native-window'
import { type ElnoxDesktopBuild, probeElnoxDesktop } from './elnox-startup'

declare const __ELNOX_DESKTOP_BUILD__: ElnoxDesktopBuild

const withBackend = process.argv.includes('--elnox-native-window-backend-probe')

if (withBackend || process.argv.includes('--elnox-native-window-probe')) {
  void probeElnoxNativeWindow(__ELNOX_DESKTOP_BUILD__, withBackend)
} else {
  app.exit(probeElnoxDesktop(__ELNOX_DESKTOP_BUILD__, process.argv.includes('--elnox-probe-session-backend')))
}
