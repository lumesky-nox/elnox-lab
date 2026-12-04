import { app } from 'electron'

import { probeElnoxNativeWindow } from './elnox-native-window'
import { type ElnoxDesktopBuild, probeElnoxDesktop } from './elnox-startup'

declare const __ELNOX_DESKTOP_BUILD__: ElnoxDesktopBuild

const withBackend = process.argv.includes('--elnox-native-window-backend-probe')

const chatMode = process.argv.includes('--elnox-native-chat-window') ? 'open'
  : process.argv.includes('--elnox-native-chat-probe=first') ? 'first'
    : process.argv.includes('--elnox-native-chat-probe=resume') ? 'resume' : undefined

if (process.argv.includes('--elnox-probe-launch-config')) {
  app.exit(probeElnoxDesktop(__ELNOX_DESKTOP_BUILD__, 'launch-config'))
} else if (chatMode || withBackend || process.argv.includes('--elnox-native-window-probe')) {
  void probeElnoxNativeWindow(__ELNOX_DESKTOP_BUILD__, withBackend || Boolean(chatMode), chatMode)
} else {
  app.exit(probeElnoxDesktop(__ELNOX_DESKTOP_BUILD__, process.argv.includes('--elnox-probe-session-backend')
    ? 'backend'
    : 'admission'))
}
