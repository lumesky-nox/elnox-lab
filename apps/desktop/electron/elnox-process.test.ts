import { describe, expect, it } from 'vitest'

import { commandLineIsElnoxRuntime } from './elnox-process'

// HX003: process identity comes from a whole argv TOKEN, never an argv substring.
describe('commandLineIsElnoxRuntime (HX003 token matching)', () => {
  it('matches a real elnox gateway command line', () => {
    expect(commandLineIsElnoxRuntime('elnox\0gateway\0run')).toBe(true)
    expect(commandLineIsElnoxRuntime('elnox gateway run')).toBe(true)
    expect(commandLineIsElnoxRuntime('elnox --profile work gateway run')).toBe(true)
  })

  it('matches a elnox launched by an interpreter (basename of a path token)', () => {
    expect(commandLineIsElnoxRuntime('/venv/bin/python\0/venv/bin/elnox\0gateway\0run')).toBe(true)
    expect(commandLineIsElnoxRuntime('C:\\elnox\\elnox.exe gateway run')).toBe(true)
  })

  // The bug this replaces: a bare `.includes('elnox')` matched any of these.
  it('does NOT match an unrelated process whose path merely contains "elnox"', () => {
    expect(commandLineIsElnoxRuntime('vim /home/user/elnox-notes.txt')).toBe(false)
    expect(commandLineIsElnoxRuntime('/opt/elnoxbrew/bin/tool --run')).toBe(false)
    expect(commandLineIsElnoxRuntime('node /srv/elnox-dashboard/server.js')).toBe(false)
    expect(commandLineIsElnoxRuntime('cat ~/.elnox/config.yaml')).toBe(false)
  })

  // G2 (#150283): the real unmanaged-gateway launch is `python -m elnox_cli.main … gateway
  // run`, which the executable-basename-only matcher REJECTED — so findRunningGatewayProfiles
  // missed a live gateway at first launch / profile repair. Mirror the canonical Python matcher
  // (gateway.status.looks_like_gateway_command_line): recognize the module entry point, by argv
  // TOKENS not a substring, carrying the gateway subcommand.
  it('matches a module-launched gateway (python -m elnox_cli.main … gateway run)', () => {
    expect(commandLineIsElnoxRuntime('python\0-m\0elnox_cli.main\0-p\0x\0gateway\0run')).toBe(true)
    expect(commandLineIsElnoxRuntime('python -m elnox_cli.main -p x gateway run')).toBe(true)
    expect(commandLineIsElnoxRuntime('/venv/bin/python /venv/lib/elnox_cli/main.py gateway run')).toBe(true)
    expect(commandLineIsElnoxRuntime('python -m elnox_cli.main --profile work gateway run')).toBe(true)
  })

  it('does NOT match a module entry without the gateway subcommand, nor an unrelated elnox-tool path', () => {
    // A elnox_cli.main invocation that is not a gateway (e.g. `chat`) is not a running gateway.
    expect(commandLineIsElnoxRuntime('python -m elnox_cli.main chat')).toBe(false)
    // HX003: no substring; an unrelated tool whose path contains "elnox" is never a runtime.
    expect(commandLineIsElnoxRuntime('/opt/elnox-tool/foo gateway run')).toBe(false)
    // `-p gateway` is a profile value, not a subcommand.
    expect(commandLineIsElnoxRuntime('python -m elnox_cli.main -p gateway chat')).toBe(false)
  })
})
