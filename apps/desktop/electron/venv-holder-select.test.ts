import assert from 'node:assert/strict'

import { test } from 'vitest'

import { hasWindowsPathPrefix, isExternalVenvHolder, isElnoxOwnedVenvDaemon } from './venv-holder-select'

const SCRIPTS = 'C:\\elnox\\venv\\Scripts'

test('matches the hindsight daemon shim (exe under venv Scripts + hindsight cmdline)', () => {
  assert.equal(
    isElnoxOwnedVenvDaemon(
      'C:\\elnox\\venv\\Scripts\\pythonw.exe',
      'C:\\elnox\\venv\\Scripts\\pythonw.exe -m hindsight_api.main --daemon --idle-timeout 300 --port 9177',
      SCRIPTS
    ),
    true
  )
})

test('Windows path prefix match is ordinal case-insensitive', () => {
  assert.equal(
    isElnoxOwnedVenvDaemon(
      'c:\\elnox\\venv\\scripts\\python.exe',
      'python.exe -m hindsight_api.main --daemon',
      'C:\\elnox\\venv\\Scripts'
    ),
    true
  )
})

test('excludes external venv holders that are not the hindsight daemon', () => {
  // a user terminal running the elnox CLI from the venv — must NOT be killed
  assert.equal(isElnoxOwnedVenvDaemon('C:\\elnox\\venv\\Scripts\\elnox.exe', 'elnox chat -q "hi"', SCRIPTS), false)
  // an unrelated python script using the venv interpreter
  assert.equal(
    isElnoxOwnedVenvDaemon('C:\\elnox\\venv\\Scripts\\python.exe', 'python C:\\tools\\import.py', SCRIPTS),
    false
  )
})

test('excludes exes outside the venv even when the cmdline mentions hindsight', () => {
  assert.equal(
    isElnoxOwnedVenvDaemon('C:\\Other\\pythonw.exe', 'pythonw -m hindsight_api.main --daemon', SCRIPTS),
    false
  )
})

test('prefix boundary: sibling dirs (ScriptsX) do not match', () => {
  assert.equal(hasWindowsPathPrefix('C:\\elnox\\venv\\ScriptsX\\python.exe', SCRIPTS), false)
  assert.equal(hasWindowsPathPrefix('C:\\elnox\\venv\\Scripts\\python.exe', SCRIPTS), true)
})

test('null/undefined fields never match', () => {
  assert.equal(isElnoxOwnedVenvDaemon(null, 'x', SCRIPTS), false)
  assert.equal(isElnoxOwnedVenvDaemon('C:\\elnox\\venv\\Scripts\\pythonw.exe', null, SCRIPTS), false)
  assert.equal(isElnoxOwnedVenvDaemon(undefined, undefined, SCRIPTS), false)
})

// --- isExternalVenvHolder (#62311) ------------------------------------------

test('matches the autostart gateway shim (elnox.exe under venv Scripts)', () => {
  assert.equal(
    isExternalVenvHolder(
      'C:\\elnox\\venv\\Scripts\\elnox.exe',
      '"C:\\elnox\\venv\\Scripts\\elnox.exe" gateway run --external-supervisor',
      SCRIPTS
    ),
    true
  )
})

test('matches the dashboard scheduled task (python -m elnox_cli / -m elnox)', () => {
  assert.equal(
    isExternalVenvHolder(
      'C:\\elnox\\venv\\Scripts\\python.exe',
      '"C:\\elnox\\venv\\Scripts\\python.exe" -m elnox_cli.main dashboard',
      SCRIPTS
    ),
    true
  )
  assert.equal(
    isExternalVenvHolder('C:\\elnox\\venv\\Scripts\\pythonw.exe', 'pythonw.exe -m elnox serve', SCRIPTS),
    true
  )
})

test('never matches an unrelated process that merely borrows the venv interpreter', () => {
  // a user's own script running on the venv python — NOT elnox, must NOT be killed
  assert.equal(
    isExternalVenvHolder('C:\\elnox\\venv\\Scripts\\python.exe', 'python C:\\tools\\import.py', SCRIPTS),
    false
  )
  // hindsight daemon is selected by isElnoxOwnedVenvDaemon, not here
  assert.equal(
    isExternalVenvHolder('C:\\elnox\\venv\\Scripts\\pythonw.exe', 'pythonw -m hindsight_api.main --daemon', SCRIPTS),
    false
  )
})

test('never matches a process outside the venv, even with elnox in the cmdline', () => {
  // an editor / shell whose command line mentions the install root (#62445 regression guard)
  assert.equal(
    isExternalVenvHolder('C:\\Windows\\System32\\cmd.exe', 'cmd /c cd C:\\elnox\\venv\\Scripts && dir', SCRIPTS),
    false
  )
  assert.equal(isExternalVenvHolder('C:\\Other\\elnox.exe', 'elnox gateway run', SCRIPTS), false)
})

test('sibling-dir and boundary safety for the external selector', () => {
  assert.equal(isExternalVenvHolder('C:\\elnox\\venv\\ScriptsX\\elnox.exe', 'elnox gateway run', SCRIPTS), false)
  assert.equal(isExternalVenvHolder(null, 'elnox gateway run', SCRIPTS), false)
  assert.equal(isExternalVenvHolder('C:\\elnox\\venv\\Scripts\\elnox.exe', null, SCRIPTS), false)
})
