import { constants, realpathSync, statSync } from 'node:fs'
import path from 'node:path'
import process from 'node:process'

import { admittedElnoxDisplay, type ElnoxDesktopBuild } from './elnox-startup'

declare const __ELNOX_DESKTOP_BUILD__: ElnoxDesktopBuild

const DISPLAY_ENV = new Set(['DISPLAY', 'HOME', 'LANG', 'LANGUAGE', 'PATH', 'TMPDIR', 'WAYLAND_DISPLAY', 'XAUTHORITY',
  'XDG_RUNTIME_DIR', 'XDG_SESSION_TYPE', 'DBUS_SESSION_BUS_ADDRESS'])

try {
  const [, , executable, mode = '--elnox-native-chat-window', ...extra] = process.argv

  if (!executable || !path.isAbsolute(executable) || extra.length || ![
    '--elnox-native-chat-window', '--elnox-native-chat-probe=first', '--elnox-native-chat-probe=resume'
  ].includes(mode)) {
    throw new Error('expected the absolute Electron executable and an owned desktop mode')
  }

  const electron = realpathSync(executable)
  const info = statSync(electron)

  if (!info.isFile() || !(info.mode & constants.S_IXUSR) || (info.mode & 0o022) !== 0) {
    throw new Error('the supplied Electron executable is unprotected or not executable')
  }

  const platform = admittedElnoxDisplay(__ELNOX_DESKTOP_BUILD__)
  const flags = platform ? [`--ozone-platform=${platform}`] : []

  const env = Object.fromEntries(Object.entries(process.env).filter(([key, value]) =>
    value !== undefined && (DISPLAY_ENV.has(key) || key.startsWith('LC_'))))

  // Ozone is selected before Electron evaluates JavaScript. Exec keeps the
  // launcher PID and normal shutdown/singleton behavior for the native process.
  process.execve(electron, [electron, ...flags, path.join(import.meta.dirname, 'electron-main.mjs'), mode], env)
} catch (error) {
  process.stderr.write(`elnox launcher refused: ${error instanceof Error ? error.message : String(error)}\n`)

  process.exitCode = 1
}
