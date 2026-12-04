import { app } from 'electron'

import { type ElnoxDesktopBuild, probeElnoxDesktop } from './elnox-startup'

declare const __ELNOX_DESKTOP_BUILD__: ElnoxDesktopBuild

// The inherited main needs an owned desktop gateway before its stateful startup can run.
app.exit(probeElnoxDesktop(__ELNOX_DESKTOP_BUILD__, process.argv.includes('--elnox-probe-session-backend')))
