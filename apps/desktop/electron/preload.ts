import { contextBridge, ipcRenderer, webFrame, webUtils } from 'electron'

import { unwrapCloudSignInIpc } from '../../shared/src/cloud-signin-ipc'

import type { DesktopDefaultProfileChange, DesktopProfileRoute } from './desktop-profile'
import type { GatewayServiceBridge, GatewayServiceStatus } from './gateway-service-types'
import type { HudModifierApi, HudModifierStatus } from './hud-modifier-types'
import { customWindowControlsEnabled } from './window-controls'

// Which translucency the OS can back. Asked synchronously because the renderer
// needs it before its first paint, and answered by main because deciding it
// needs `os.release()` — a sandboxed preload may only require electron, events,
// timers and url, so importing node:os here throws before contextBridge runs
// and takes the ENTIRE bridge down with it (window.elnoxDesktop undefined =>
// "Desktop IPC bridge is unavailable"). No reply means no glass, which degrades
// to an ordinary opaque window rather than a page thinned over nothing.
const translucencySupport = ipcRenderer.sendSync('elnox:translucency:support')
const hudWindowing = ipcRenderer.sendSync('elnox:hud:windowing')
const hudNativeDrag = hudWindowing?.nativeDrag === true

const launchFlags: { localModels?: boolean; assumeFreshInstall?: boolean; launchId?: string } | undefined =
  ipcRenderer.sendSync('elnox:feature-flags')

// Local, sanitized skin payload for the first renderer theme paint. This does
// not wait on `gateway.ready`, so an unreachable remote primary cannot force
// the built-in palette over the skin configured on this machine.
const localSkin = ipcRenderer.sendSync('elnox:skin:local')

// This machine's UI preferences store (#145213), read before the first paint so
// a preference set in another window or in this machine's Webapp paints at once.
const uiPreferencesSnapshot = ipcRenderer.sendSync('elnox:ui-preferences:snapshot')

contextBridge.exposeInMainWorld('elnoxDesktop', {
  glassSupported: translucencySupport?.glass === true,
  translucencySupported: translucencySupport?.translucency === true,
  // Launch-flag fact: the app was started with --local, so the renderer may
  // show the local-models surfaces. Static for the window's lifetime.
  localModelsEnabled: launchFlags?.localModels === true,
  // Dev-only launch fact: an unpackaged app started with --fresh-install, so
  // onboarding treats this launch as a fresh install. Always false when packaged.
  assumeFreshInstall: launchFlags?.assumeFreshInstall === true,
  // This app launch's id: the same in every window until the app quits.
  launchId: typeof launchFlags?.launchId === 'string' ? launchFlags.launchId : undefined,
  localSkin: localSkin && typeof localSkin === 'object' ? localSkin : null,
  uiPreferences: {
    snapshot: uiPreferencesSnapshot && typeof uiPreferencesSnapshot === 'object' ? uiPreferencesSnapshot : null,
    read: () => ipcRenderer.invoke('elnox:ui-preferences:read'),
    write: payload => ipcRenderer.invoke('elnox:ui-preferences:write', payload),
    onChanged: callback => {
      const listener = (_event, snapshot) => callback(snapshot)
      ipcRenderer.on('elnox:ui-preferences:changed', listener)

      return () => ipcRenderer.removeListener('elnox:ui-preferences:changed', listener)
    }
  },
  getConnection: (profile, opts) => ipcRenderer.invoke('elnox:connection', profile, opts).then(unwrapCloudSignInIpc),
  // Loopback origin that hosts YouTube's player for the file:// renderer.
  getEmbedHostOrigin: () => ipcRenderer.invoke('elnox:embed-host:origin'),
  // Registry-scoped backend resolution: { connectionId, profile } → descriptor.
  getConnectionFor: payload => ipcRenderer.invoke('elnox:connection:for', payload).then(unwrapCloudSignInIpc),
  getProfileRoutes: profiles => ipcRenderer.invoke('elnox:plugin-profile-routes', profiles),
  revalidateConnection: () => ipcRenderer.invoke('elnox:connection:revalidate'),
  getGatewayWsUrl: (profile, options) =>
    ipcRenderer
      .invoke('elnox:gateway:ws-url', profile, options?.wake ? { wake: true } : undefined)
      .then(unwrapCloudSignInIpc),
  // Registry-scoped fresh WS URL: { connectionId, profile } → result shape of
  // getGatewayWsUrl, minted against that connection's backend.
  getGatewayWsUrlFor: payload => ipcRenderer.invoke('elnox:gateway:ws-url-for', payload).then(unwrapCloudSignInIpc),
  // { connectionId, profile, pluginId, path } → one-use local plugin socket URL, null, or { refused: 'permission' }.
  getPluginWsUrl: payload => ipcRenderer.invoke('elnox:plugin:ws-url', payload),
  // Union agent roster across every registered connection.
  getAgentRoster: () => ipcRenderer.invoke('elnox:agents:roster'),
  openSessionWindow: (sessionId, opts) => ipcRenderer.invoke('elnox:window:openSession', sessionId, opts),
  openSessionInTerminal: (sessionId, opts) => ipcRenderer.invoke('elnox:window:openInTerminal', sessionId, opts),
  openWindow: (options?: DesktopProfileRoute) => ipcRenderer.invoke('elnox:window:openInstance', options),
  openBrowserWindow: tabId => ipcRenderer.invoke('elnox:window:openBrowser', tabId),
  windowRelay: {
    send: payload => ipcRenderer.send('elnox:window:relay', payload),
    onMessage: callback => {
      const listener = (_event, payload) => callback(payload)
      ipcRenderer.on('elnox:window:relay', listener)

      return () => ipcRenderer.removeListener('elnox:window:relay', listener)
    }
  },
  onBrowserPopoutClosed: callback => {
    const listener = (_event, tabId) => callback(tabId)
    ipcRenderer.on('elnox:browser-popout:closed', listener)

    return () => ipcRenderer.removeListener('elnox:browser-popout:closed', listener)
  },
  claimAmbientCue: key => ipcRenderer.invoke('elnox:ambient:claim', key),
  windowControls: {
    custom: customWindowControlsEnabled(),
    minimize: () => ipcRenderer.send('elnox:window-control', 'minimize'),
    toggleMaximize: () => ipcRenderer.send('elnox:window-control', 'toggle-maximize'),
    close: () => ipcRenderer.send('elnox:window-control', 'close')
  },
  wakeIndicator: {
    getState: () => ipcRenderer.invoke('elnox:wake-indicator:get'),
    setState: state => ipcRenderer.send('elnox:wake-indicator:set', state),
    onState: callback => {
      const listener = (_event, state) => callback(state)
      ipcRenderer.on('elnox:wake-indicator:state', listener)

      return () => ipcRenderer.removeListener('elnox:wake-indicator:state', listener)
    }
  },
  chatOnboarding: {
    size: mode => ipcRenderer.send('elnox:window:size', mode)
  },
  petOverlay: {
    // Main renderer → main process: window lifecycle + drag. `request` is
    // `{ bounds, screen }`; resolves with the screen bounds it actually used.
    open: request => ipcRenderer.invoke('elnox:pet-overlay:open', request),
    close: () => ipcRenderer.invoke('elnox:pet-overlay:close'),
    setBounds: bounds => ipcRenderer.send('elnox:pet-overlay:set-bounds', bounds),
    setIgnoreMouse: ignore => ipcRenderer.send('elnox:pet-overlay:ignore-mouse', ignore),
    // Flip the overlay focusable (and focus it) while the composer needs keys.
    setFocusable: focusable => ipcRenderer.send('elnox:pet-overlay:set-focusable', focusable),
    // Main renderer → overlay (forwarded by main): push the latest pet state.
    pushState: payload => ipcRenderer.send('elnox:pet-overlay:state', payload),
    // Overlay → main renderer (forwarded by main): pop back in / composer submit.
    control: payload => ipcRenderer.send('elnox:pet-overlay:control', payload),
    // Overlay subscribes to state pushes.
    onState: callback => {
      const listener = (_event, payload) => callback(payload)
      ipcRenderer.on('elnox:pet-overlay:state', listener)

      return () => ipcRenderer.removeListener('elnox:pet-overlay:state', listener)
    },
    // Main renderer subscribes to overlay control messages.
    onControl: callback => {
      const listener = (_event, payload) => callback(payload)
      ipcRenderer.on('elnox:pet-overlay:control', listener)

      return () => ipcRenderer.removeListener('elnox:pet-overlay:control', listener)
    }
  },
  // HUD mode: the chrome-free floating chat. A full app renderer (own gateway)
  // sized as a floating bar, so it mounts the real composer. Main owns the
  // window; `onChanged` keeps every window's toggle truthful.
  hud: {
    nativeDrag: hudNativeDrag,
    windowing: {
      clientPlacement: hudWindowing?.clientPlacement !== false,
      controlDrag: hudWindowing?.controlDrag === true,
      nativeDrag: hudNativeDrag,
      solid: hudWindowing?.solid === true,
      workspaceTransfer: hudWindowing?.workspaceTransfer === true
    },
    open: request => ipcRenderer.invoke('elnox:hud:open', request),
    close: () => ipcRenderer.invoke('elnox:hud:close'),
    setIgnoreMouse: ignore => ipcRenderer.send('elnox:hud:ignore-mouse', ignore),
    beginMove: () => ipcRenderer.send('elnox:hud:begin-move'),
    endMove: () => ipcRenderer.send('elnox:hud:end-move'),
    moveBy: delta => ipcRenderer.send('elnox:hud:move-by', delta),
    setWorkspaceTransfer: transferring => ipcRenderer.send('elnox:hud:workspace-transfer', transferring),
    setBounds: bounds => ipcRenderer.send('elnox:hud:set-bounds', bounds),
    resetLayout: () => ipcRenderer.invoke('elnox:hud:reset-layout'),
    // Whether the band covers the window below the bar. Main pairs it with the
    // user's translucency setting to decide the native frost (macOS vibrancy /
    // Windows 11 DWM backdrop) — see hudFrostFor.
    setFrost: showing => ipcRenderer.invoke('elnox:hud:frost', showing),
    // The HUD tells main which session it is on; main hands that back to the
    // app window when the HUD closes, so the app can re-home onto it.
    setSession: sessionId => ipcRenderer.send('elnox:hud:session', sessionId),
    onGoto: callback => {
      const listener = (_event, sessionId) => callback(sessionId)
      ipcRenderer.on('elnox:hud:goto', listener)

      return () => ipcRenderer.removeListener('elnox:hud:goto', listener)
    },
    onChanged: callback => {
      const listener = (_event, state) => callback(state)
      ipcRenderer.on('elnox:hud:changed', listener)

      return () => ipcRenderer.removeListener('elnox:hud:changed', listener)
    },
    // Linux only, and silent elsewhere: where the cursor is, in page
    // coordinates, or null when it has left the window. Stands in for the
    // mousemove that `setIgnoreMouseEvents(true, { forward: true })` delivers on
    // macOS and Windows but not here.
    onCursor: callback => {
      const listener = (_event, point) => callback(point)
      ipcRenderer.on('elnox:hud:cursor', listener)

      return () => ipcRenderer.removeListener('elnox:hud:cursor', listener)
    },
    // Main's game-overlay watch: whether a fullscreen app (a game) is under
    // the HUD, so the renderer can step back to the low-opacity overlay
    // treatment while one owns the screen.
    onGameOverlay: callback => {
      const listener = (_event, state) => callback(state)
      ipcRenderer.on('elnox:hud:game-overlay', listener)

      return () => ipcRenderer.removeListener('elnox:hud:game-overlay', listener)
    }
  },
  hudModifier: {
    getSettings: () => ipcRenderer.invoke('elnox:hud-modifier:settings:get'),
    setEnabled: enabled => ipcRenderer.invoke('elnox:hud-modifier:settings:set', enabled),
    openPermissionSettings: () => ipcRenderer.invoke('elnox:hud-modifier:permission'),
    onStatus: callback => {
      const listener = (_event: Electron.IpcRendererEvent, status: HudModifierStatus) => callback(status)
      ipcRenderer.on('elnox:hud-modifier:status', listener)

      return () => ipcRenderer.removeListener('elnox:hud-modifier:status', listener)
    }
  } satisfies HudModifierApi,
  // macOS native screenshot gesture; captures require a main-issued request.
  screenshot:
    process.platform === 'darwin'
      ? {
          getSettings: () => ipcRenderer.invoke('elnox:screenshot:settings:get'),
          setEnabled: enabled => ipcRenderer.invoke('elnox:screenshot:settings:set', enabled),
          openPermissionSettings: kind => ipcRenderer.invoke('elnox:screenshot:permission', kind),
          capture: requestId => ipcRenderer.invoke('elnox:screenshot:capture', requestId),
          onStatus: callback => {
            const listener = (_event, status) => callback(status)
            ipcRenderer.on('elnox:screenshot:status', listener)

            return () => ipcRenderer.removeListener('elnox:screenshot:status', listener)
          },
          onRequest: callback => {
            const channel = 'elnox:screenshot:request'
            const listener = (_event, requestId) => callback(requestId)

            if (ipcRenderer.listenerCount(channel) === 0) {
              ipcRenderer.send('elnox:screenshot:subscribe', true)
            }

            ipcRenderer.on(channel, listener)

            return () => {
              ipcRenderer.removeListener(channel, listener)

              if (ipcRenderer.listenerCount(channel) === 0) {
                ipcRenderer.send('elnox:screenshot:subscribe', false)
              }
            }
          }
        }
      : undefined,
  // Quick Entry: the global-hotkey mini composer window. Main owns the OS
  // shortcut + the persisted preference; the quick window only captures text
  // and hands it back, and the primary renderer submits it through the normal
  // prompt path.
  quickEntry: {
    getSettings: () => ipcRenderer.invoke('elnox:quick-entry:settings:get'),
    setSettings: patch => ipcRenderer.invoke('elnox:quick-entry:settings:set', patch),
    // Invoke returns the delivery result so the draft is not lost (#85590).
    submit: payload => ipcRenderer.invoke('elnox:quick-entry:submit', payload),
    // Main cannot invoke the primary renderer, so it receives this ack (#85590).
    ackSubmit: (correlationId, result) => ipcRenderer.send('elnox:quick-entry:ack', { correlationId, result }),
    dismiss: () => ipcRenderer.send('elnox:quick-entry:dismiss'),
    // Primary renderer → main → quick window: gateway connection state + the
    // recent-session options the target picker offers. Main caches the latest
    // payload so a freshly spawned quick window starts from truth.
    pushState: payload => ipcRenderer.send('elnox:quick-entry:state', payload),
    // Quick window subscribes to those pushes.
    onState: callback => {
      const listener = (_event, payload) => callback(payload)
      ipcRenderer.on('elnox:quick-entry:state', listener)

      return () => ipcRenderer.removeListener('elnox:quick-entry:state', listener)
    },
    // Main → primary renderer: a submit captured by the quick window.
    onSubmit: callback => {
      const listener = (_event, payload) => callback(payload)
      ipcRenderer.on('elnox:quick-entry:submit', listener)

      return () => ipcRenderer.removeListener('elnox:quick-entry:submit', listener)
    },
    // Main → quick window: you were just summoned (reset draft + refocus).
    onShown: callback => {
      const listener = () => callback()
      ipcRenderer.on('elnox:quick-entry:shown', listener)

      return () => ipcRenderer.removeListener('elnox:quick-entry:shown', listener)
    },
    // Main → quick window: the outcome of a submit whose relay already timed
    // out. Delivery is now KNOWN — reconcile the unknown state instead of
    // leaving the user to resend a prompt that may already be delivered.
    onLateResult: callback => {
      const listener = (_event, payload) => callback(payload)
      ipcRenderer.on('elnox:quick-entry:late-result', listener)

      return () => ipcRenderer.removeListener('elnox:quick-entry:late-result', listener)
    }
  },
  getBootProgress: () => ipcRenderer.invoke('elnox:boot-progress:get'),
  getConnectionConfig: profile => ipcRenderer.invoke('elnox:connection-config:get', profile),
  saveConnectionConfig: payload => ipcRenderer.invoke('elnox:connection-config:save', payload),
  applyConnectionConfig: payload => ipcRenderer.invoke('elnox:connection-config:apply', payload),
  testConnectionConfig: payload => ipcRenderer.invoke('elnox:connection-config:test', payload),
  // Plugin SDK host.setProfileBackend / clearProfileBackend: main confirms
  // natively before a plugin's backend serves, or stops serving, a profile.
  setProfileBackend: payload => ipcRenderer.invoke('elnox:profile-backend:set', payload),
  confirmSetProfileBackend: payload => ipcRenderer.invoke('elnox:profile-backend:confirm-set', payload),
  clearProfileBackend: payload => ipcRenderer.invoke('elnox:profile-backend:clear', payload),
  confirmClearProfileBackend: payload => ipcRenderer.invoke('elnox:profile-backend:confirm-clear', payload),
  // Opt-in OS-keychain encryption for stored gateway secrets (default off —
  // see secret-storage-policy.ts). get never touches the OS keychain.
  getSecretStorageEncryption: () => ipcRenderer.invoke('elnox:secret-storage:get'),
  setSecretStorageEncryption: (on: boolean) => ipcRenderer.invoke('elnox:secret-storage:set', on),
  // v2 multi-connection registry: named agent sources (local / remote / cloud / ssh).
  connections: {
    list: () => ipcRenderer.invoke('elnox:connections:list'),
    save: payload => ipcRenderer.invoke('elnox:connections:save', payload),
    remove: id => ipcRenderer.invoke('elnox:connections:remove', id),
    setPrimary: id => ipcRenderer.invoke('elnox:connections:set-primary', id),
    setLaunchMode: mode => ipcRenderer.invoke('elnox:connections:set-launch-mode', mode),
    setLastUsed: id => ipcRenderer.invoke('elnox:connections:set-last-used', id),
    test: id => ipcRenderer.invoke('elnox:connections:test', id),
    updateManaged: id => ipcRenderer.invoke('elnox:connections:update-managed', id),
    // Fan out `elnox update` to every eligible registered connection.
    // Optional excludeIds skips rows the caller updates through another path.
    updateAll: options => ipcRenderer.invoke('elnox:connections:update-all', options),
    // Registry lifecycle push (main → renderer): a connection was removed or
    // materially edited, so secondaries scoped to it must be disposed (and,
    // for edits, re-dialed at the new target).
    onChanged: callback => {
      const listener = (_event, payload) => callback(payload)
      ipcRenderer.on('elnox:connections:changed', listener)

      return () => ipcRenderer.removeListener('elnox:connections:changed', listener)
    }
  },
  sshConfigHosts: () => ipcRenderer.invoke('elnox:ssh-config:hosts'),
  sshResolveHost: host => ipcRenderer.invoke('elnox:ssh-config:resolve', host),
  probeConnectionConfig: remoteUrl => ipcRenderer.invoke('elnox:connection-config:probe', remoteUrl),
  // `options` lets a registry-editor draft sign in BEFORE it is saved: the
  // main process settles the draft's connection id up front so the login
  // window writes into the per-connection cookie jar the saved entry will
  // read (not the legacy shared jar an unsaved URL would fall back to).
  oauthLoginConnectionConfig: (remoteUrl, options) =>
    ipcRenderer.invoke('elnox:connection-config:oauth-login', remoteUrl, options),
  oauthLogoutConnectionConfig: remoteUrl => ipcRenderer.invoke('elnox:connection-config:oauth-logout', remoteUrl),
  // Hermes Cloud: one system-browser sign-in powers discovery + silent
  // per-agent sign-in (portal token exchange).
  cloud: {
    status: () => ipcRenderer.invoke('elnox:cloud:status'),
    login: () => ipcRenderer.invoke('elnox:cloud:login'),
    cancelLogin: () => ipcRenderer.invoke('elnox:cloud:login-cancel'),
    loginUrl: () => ipcRenderer.invoke('elnox:cloud:login-url'),
    logout: () => ipcRenderer.invoke('elnox:cloud:logout'),
    discover: () => ipcRenderer.invoke('elnox:cloud:discover'),
    agentSignIn: (dashboardUrl, agentId) => ipcRenderer.invoke('elnox:cloud:agent-sign-in', dashboardUrl, agentId)
  },
  profile: {
    getDefault: () => ipcRenderer.invoke('elnox:profile:default:get'),
    setDefault: (route: DesktopProfileRoute) => ipcRenderer.invoke('elnox:profile:default:set', route),
    onDefaultChanged: (callback: (route: DesktopProfileRoute | null, change?: DesktopDefaultProfileChange) => void) => {
      const listener = (
        _event: Electron.IpcRendererEvent,
        route: DesktopProfileRoute | null,
        change?: DesktopDefaultProfileChange
      ) => callback(route, change)
      ipcRenderer.on('elnox:profile:default:changed', listener)

      return () => ipcRenderer.removeListener('elnox:profile:default:changed', listener)
    },
    get: () => ipcRenderer.invoke('elnox:profile:get'),
    remember: name => ipcRenderer.invoke('elnox:profile:remember', name),
    importConnections: (record: Record<string, string>) =>
      ipcRenderer.invoke('elnox:profile:connections:import', record),
    rememberConnection: (connectionId: string, profile: string) =>
      ipcRenderer.invoke('elnox:profile:connections:remember', connectionId, profile),
    set: name => ipcRenderer.invoke('elnox:profile:set', name)
  },
  // Main answers with its envelope (apps/shared/src/cloud-signin-ipc.ts): the
  // remote body, a refused Cloud sign-in, or an expected 404 (which Electron
  // would otherwise log with a stack), each its own variant, never by shape.
  api: request => ipcRenderer.invoke('elnox:api', request).then(unwrapCloudSignInIpc),
  notify: payload => ipcRenderer.invoke('elnox:notify', payload),
  notifySupported: () => ipcRenderer.invoke('elnox:notify:supported'),
  claimStartupLatency: () => ipcRenderer.invoke('elnox:startup-latency:claim'),
  requestMicrophoneAccess: () => ipcRenderer.invoke('elnox:requestMicrophoneAccess'),
  readWindowBelow: () => ipcRenderer.invoke('elnox:window:readBelow'),
  readFileDataUrl: filePath => ipcRenderer.invoke('elnox:readFileDataUrl', filePath),
  readFileDataUrlForAttach: filePath => ipcRenderer.invoke('elnox:readFileDataUrlForAttach', filePath),
  dataUrlReadMax: {
    get: () => ipcRenderer.invoke('elnox:data-url-read-max:get'),
    set: maxMb => ipcRenderer.invoke('elnox:data-url-read-max:set', maxMb)
  },
  readFileText: filePath => ipcRenderer.invoke('elnox:readFileText', filePath),
  readPluginSource: (filePath: string) => ipcRenderer.invoke('elnox:readPluginSource', filePath),
  selectPaths: options => ipcRenderer.invoke('elnox:selectPaths', options),
  selectSavePath: options => ipcRenderer.invoke('elnox:selectSavePath', options),
  saveTextFileAs: request => ipcRenderer.invoke('elnox:saveTextFileAs', request),
  writeClipboard: text => ipcRenderer.invoke('elnox:writeClipboard', text),
  readClipboard: () => ipcRenderer.invoke('elnox:readClipboard'),
  saveGatewayFile: payload => ipcRenderer.invoke('elnox:saveGatewayFile', payload),
  saveImageFromUrl: url => ipcRenderer.invoke('elnox:saveImageFromUrl', url),
  contextMenuEdit: command => ipcRenderer.invoke('elnox:context-menu:edit', command),
  contextMenuCopyImage: () => ipcRenderer.invoke('elnox:context-menu:copy-image'),
  contextMenuSpellcheck: action => ipcRenderer.invoke('elnox:context-menu:spellcheck', action),
  contextMenuGuestAddWord: payload => ipcRenderer.invoke('elnox:context-menu:guest-add-word', payload),
  spellcheckDictionary: (op, word) => ipcRenderer.invoke('elnox:spellcheck:dictionary', { op, word }),
  onContextMenuSpellcheck: callback => {
    const listener = (_event, payload) => callback(payload)
    ipcRenderer.on('elnox:context-menu-spellcheck', listener)

    return () => ipcRenderer.removeListener('elnox:context-menu-spellcheck', listener)
  },
  saveImageBuffer: (data, ext, name) => ipcRenderer.invoke('elnox:saveImageBuffer', { data, ext, name }),
  capturePreview: payload => ipcRenderer.invoke('elnox:capturePreview', payload),
  savePastedText: text => ipcRenderer.invoke('elnox:savePastedText', { text }),
  saveClipboardImage: () => ipcRenderer.invoke('elnox:saveClipboardImage'),
  getPathForFile: file => {
    try {
      return webUtils.getPathForFile(file) || ''
    } catch {
      return ''
    }
  },
  normalizePreviewTarget: (target, baseDir) => ipcRenderer.invoke('elnox:normalizePreviewTarget', target, baseDir),
  watchPreviewFile: url => ipcRenderer.invoke('elnox:watchPreviewFile', url),
  watchDirectory: dir => ipcRenderer.invoke('elnox:watchDirectory', dir),
  stopPreviewFileWatch: id => ipcRenderer.invoke('elnox:stopPreviewFileWatch', id),
  setActiveWork: payload => ipcRenderer.send('elnox:active-work', payload),
  scheduleStreamWorkWake: (token, delayMs) => ipcRenderer.send('elnox:stream-work-wake', { token, delayMs }),
  onStreamWorkWake: callback => {
    const listener = (_event, token) => callback(token)
    ipcRenderer.on('elnox:stream-work-ready', listener)

    return () => ipcRenderer.removeListener('elnox:stream-work-ready', listener)
  },
  setTitleBarTheme: payload => ipcRenderer.send('elnox:titlebar-theme', payload),
  setNativeTheme: mode => ipcRenderer.send('elnox:native-theme', mode),
  setTranslucency: payload => ipcRenderer.send('elnox:translucency', payload),
  setKeepAwake: mode => ipcRenderer.send('elnox:keep-awake', mode),
  // Once per computer, after a timed sleep interrupted a turn with keep-awake off.
  onKeepAwakeOffer: callback => {
    const listener = () => callback()
    ipcRenderer.on('elnox:keep-awake-offer', listener)

    return () => ipcRenderer.removeListener('elnox:keep-awake-offer', listener)
  },
  minimizeToTray: {
    get: () => ipcRenderer.invoke('elnox:minimize-to-tray:get'),
    set: on => ipcRenderer.invoke('elnox:minimize-to-tray:set', on),
    onChanged: callback => {
      const listener = (_event, status) => callback(status)
      ipcRenderer.on('elnox:minimize-to-tray:changed', listener)

      return () => ipcRenderer.removeListener('elnox:minimize-to-tray:changed', listener)
    }
  },
  gatewayService: {
    get: () => ipcRenderer.invoke('elnox:gateway-service:get'),
    set: enabled => ipcRenderer.invoke('elnox:gateway-service:set', enabled),
    onChanged: callback => {
      const listener = (_event: unknown, status: GatewayServiceStatus) => callback(status)
      ipcRenderer.on('elnox:gateway-service:changed', listener)

      return () => ipcRenderer.removeListener('elnox:gateway-service:changed', listener)
    }
  } satisfies GatewayServiceBridge,
  setDisableF12: blocked => ipcRenderer.send('elnox:devtools:disable-f12', blocked),
  setF12ShortcutActive: active => ipcRenderer.send('elnox:f12ShortcutActive', Boolean(active)),
  onF12Shortcut: callback => {
    const listener = (_event, input) => callback(input)
    ipcRenderer.on('elnox:f12-shortcut', listener)

    return () => ipcRenderer.removeListener('elnox:f12-shortcut', listener)
  },
  setPreviewShortcutActive: active => ipcRenderer.send('elnox:previewShortcutActive', Boolean(active)),
  setPreviewGuestHidden: (webContentsId, hidden) =>
    ipcRenderer.send('elnox:preview-guest-hidden', { webContentsId, hidden: Boolean(hidden) }),
  beginPreviewGuestActivity: webContentsId => ipcRenderer.invoke('elnox:preview-guest-activity:begin', webContentsId),
  endPreviewGuestActivity: token => ipcRenderer.invoke('elnox:preview-guest-activity:end', token),
  executePreviewGuestScript: (token, code) => ipcRenderer.invoke('elnox:preview-guest-activity:script', token, code),
  syncPreviewSignins: request => ipcRenderer.invoke('elnox:preview-signins:sync', request),
  migratePreviewSigninsForProfile: (request: { oldProfile: string; newProfile: string }) =>
    ipcRenderer.invoke('elnox:preview-signins:profile-renamed', request),
  dropPreviewSigninsForProfile: (request: { profile: string }) =>
    ipcRenderer.invoke('elnox:preview-signins:profile-deleted', request),
  openExternal: url => ipcRenderer.invoke('elnox:openExternal', url),
  freeTierChallenge: {
    // Load the account service's challenge page in a hidden window (revealed
    // only if the page asks for the human). Resolves with how it ended.
    run: request => ipcRenderer.invoke('elnox:freeTierChallenge:run', request)
  },
  mcpOauth: {
    // One-shot loopback listener for MCP OAuth against remote backends: bind
    // on this machine, hand redirectUri to mcp.servers.oauth.start, then wait
    // for the provider redirect and relay code/state via oauth.callback.
    listen: () => ipcRenderer.invoke('elnox:mcp-oauth:listen'),
    wait: (id, timeoutMs) => ipcRenderer.invoke('elnox:mcp-oauth:wait', id, timeoutMs),
    cancel: id => ipcRenderer.invoke('elnox:mcp-oauth:cancel', id)
  },
  openPreviewInBrowser: url => ipcRenderer.invoke('elnox:openPreviewInBrowser', url),
  reachPreviewUrl: url => ipcRenderer.invoke('elnox:preview:reach', url),
  setActiveConnectionRoute: route => ipcRenderer.send('elnox:connection:active-route', route),
  fetchLinkTitle: url => ipcRenderer.invoke('elnox:fetchLinkTitle', url),
  resolveFavicon: url => ipcRenderer.invoke('elnox:resolveFavicon', url),
  sanitizeWorkspaceCwd: cwd => ipcRenderer.invoke('elnox:workspace:sanitize', cwd),
  settings: {
    getDefaultProjectDir: () => ipcRenderer.invoke('elnox:setting:defaultProjectDir:get'),
    setDefaultProjectDir: dir => ipcRenderer.invoke('elnox:setting:defaultProjectDir:set', dir),
    pickDefaultProjectDir: () => ipcRenderer.invoke('elnox:setting:defaultProjectDir:pick')
  },
  preparedSubmissions: {
    read: () => ipcRenderer.invoke('elnox:prepared-submissions:read'),
    update: (key, entry) => ipcRenderer.invoke('elnox:prepared-submissions:update', key, entry),
    compareAndSet: (key, expected, entry) =>
      ipcRenderer.invoke('elnox:prepared-submissions:compare-and-set', key, expected, entry)
  },
  zoom: {
    // Current zoom of this window, as { level, percent }.
    get: () => ipcRenderer.invoke('elnox:zoom:get'),
    // Synchronous zoom factor (1 = 100%). Coordinate math needs it in the
    // same tick as the event it converts, so no IPC round-trip here.
    factor: () => webFrame.getZoomFactor(),
    setPercent: percent => ipcRenderer.send('elnox:zoom:set-percent', percent),
    // Fires on every zoom change, including the Ctrl/Cmd +/-/0 shortcuts,
    // so the settings UI can stay in sync with the keyboard.
    onChanged: callback => {
      const listener = (_event, payload) => callback(payload)
      ipcRenderer.on('elnox:zoom:changed', listener)

      return () => ipcRenderer.removeListener('elnox:zoom:changed', listener)
    }
  },
  revealLogs: () => ipcRenderer.invoke('elnox:logs:reveal'),
  getRecentLogs: () => ipcRenderer.invoke('elnox:logs:recent'),
  // Fire-and-forget: persists a renderer error-boundary catch (with component
  // stack) to desktop.log so crashes survive the window (#79428).
  reportRendererError: report => ipcRenderer.send('elnox:logs:renderer-error', report),
  logLine: (line: string): void => ipcRenderer.send('elnox:logs:renderer-line', line),
  readDir: dirPath => ipcRenderer.invoke('elnox:fs:readDir', dirPath),
  gitRoot: startPath => ipcRenderer.invoke('elnox:fs:gitRoot', startPath),
  revealPath: targetPath => ipcRenderer.invoke('elnox:fs:reveal', targetPath),
  openDir: dirPath => ipcRenderer.invoke('elnox:fs:openDir', dirPath),
  desktopPluginsRoot: () => ipcRenderer.invoke('elnox:fs:desktopPluginsRoot'),
  reconcileDesktopPlugins: async () => (await ipcRenderer.invoke('elnox:fs:reconcileDesktopPlugins')).published,
  reconcileDesktopPluginsReport: () => ipcRenderer.invoke('elnox:fs:reconcileDesktopPlugins'),
  logsRoot: (profile?: string) => ipcRenderer.invoke('elnox:fs:logsRoot', profile),
  renamePath: (targetPath, newName) => ipcRenderer.invoke('elnox:fs:rename', targetPath, newName),
  writeTextFile: (filePath, content) => ipcRenderer.invoke('elnox:fs:writeText', filePath, content),
  trashPath: targetPath => ipcRenderer.invoke('elnox:fs:trash', targetPath),
  pluginFiles: {
    request: (pluginId, labels) => ipcRenderer.invoke('elnox:pluginFiles:request', pluginId, labels),
    grants: pluginId => ipcRenderer.invoke('elnox:pluginFiles:grants', pluginId),
    revoke: (pluginId, folderId) => ipcRenderer.invoke('elnox:pluginFiles:revoke', pluginId, folderId),
    op: (pluginId, request) => ipcRenderer.invoke('elnox:pluginFiles:op', pluginId, request),
    onChanged: callback => {
      const listener = (_event, change) => callback(change)
      ipcRenderer.on('elnox:pluginFiles:changed', listener)

      return () => ipcRenderer.removeListener('elnox:pluginFiles:changed', listener)
    }
  },
  git: {
    worktreeList: repoPath => ipcRenderer.invoke('elnox:git:worktreeList', repoPath),
    worktreeAdd: (repoPath, options) => ipcRenderer.invoke('elnox:git:worktreeAdd', repoPath, options),
    worktreeRemove: (repoPath, worktreePath, options) =>
      ipcRenderer.invoke('elnox:git:worktreeRemove', repoPath, worktreePath, options),
    branchSwitch: (repoPath, branch) => ipcRenderer.invoke('elnox:git:branchSwitch', repoPath, branch),
    branchList: repoPath => ipcRenderer.invoke('elnox:git:branchList', repoPath),
    baseBranchList: repoPath => ipcRenderer.invoke('elnox:git:baseBranchList', repoPath),
    repoStatus: repoPath => ipcRenderer.invoke('elnox:git:repoStatus', repoPath),
    fileDiff: (repoPath, filePath) => ipcRenderer.invoke('elnox:git:fileDiff', repoPath, filePath),
    scanRepos: (roots, options) => ipcRenderer.invoke('elnox:git:scanRepos', roots, options),
    review: {
      list: (repoPath, scope, baseRef) => ipcRenderer.invoke('elnox:git:review:list', repoPath, scope, baseRef),
      diff: (repoPath, filePath, scope, baseRef, staged) =>
        ipcRenderer.invoke('elnox:git:review:diff', repoPath, filePath, scope, baseRef, staged),
      stage: (repoPath, filePath) => ipcRenderer.invoke('elnox:git:review:stage', repoPath, filePath),
      unstage: (repoPath, filePath) => ipcRenderer.invoke('elnox:git:review:unstage', repoPath, filePath),
      revert: (repoPath, filePath) => ipcRenderer.invoke('elnox:git:review:revert', repoPath, filePath),
      revParse: (repoPath, ref) => ipcRenderer.invoke('elnox:git:review:revParse', repoPath, ref),
      commit: (repoPath, message, push) => ipcRenderer.invoke('elnox:git:review:commit', repoPath, message, push),
      commitContext: repoPath => ipcRenderer.invoke('elnox:git:review:commitContext', repoPath),
      push: repoPath => ipcRenderer.invoke('elnox:git:review:push', repoPath),
      shipInfo: repoPath => ipcRenderer.invoke('elnox:git:review:shipInfo', repoPath),
      prList: (repoPath, branches, numbers) =>
        ipcRenderer.invoke('elnox:git:review:prList', repoPath, branches, numbers),
      createPr: repoPath => ipcRenderer.invoke('elnox:git:review:createPr', repoPath)
    }
  },
  terminal: {
    attach: id => ipcRenderer.invoke('elnox:terminal:attach', id),
    cwd: id => ipcRenderer.invoke('elnox:terminal:cwd', id),
    dispose: id => ipcRenderer.invoke('elnox:terminal:dispose', id),
    resize: (id, size) => ipcRenderer.invoke('elnox:terminal:resize', id, size),
    start: options => ipcRenderer.invoke('elnox:terminal:start', options),
    write: (id, data) => ipcRenderer.invoke('elnox:terminal:write', id, data),
    onData: (id, callback) => {
      const channel = `elnox:terminal:${id}:data`
      const listener = (_event, payload) => callback(payload)
      ipcRenderer.on(channel, listener)

      return () => ipcRenderer.removeListener(channel, listener)
    },
    onExit: (id, callback) => {
      const channel = `elnox:terminal:${id}:exit`
      const listener = (_event, payload) => callback(payload)
      ipcRenderer.on(channel, listener)

      return () => ipcRenderer.removeListener(channel, listener)
    }
  },
  userDevice: {
    state: () => ipcRenderer.invoke('elnox:user-device:state'),
    setMode: mode => ipcRenderer.invoke('elnox:user-device:set-mode', mode),
    authorize: params => ipcRenderer.invoke('elnox:user-device:authorize', params),
    grant: (sessionId, scope) => ipcRenderer.invoke('elnox:user-device:grant', sessionId, scope),
    exec: params => ipcRenderer.invoke('elnox:user-device:exec', params),
    cancel: params => ipcRenderer.invoke('elnox:user-device:cancel', params),
    release: params => ipcRenderer.invoke('elnox:user-device:release', params),
    onChanged: callback => {
      const listener = (_event, payload) => callback(payload)
      ipcRenderer.on('elnox:user-device:changed', listener)

      return () => ipcRenderer.removeListener('elnox:user-device:changed', listener)
    }
  },
  onClosePreviewRequested: callback => {
    const listener = () => callback()
    ipcRenderer.on('elnox:close-preview-requested', listener)

    return () => ipcRenderer.removeListener('elnox:close-preview-requested', listener)
  },
  onPreviewNav: callback => {
    const listener = (_event, command) => callback(command)
    ipcRenderer.on('elnox:preview-nav', listener)

    return () => ipcRenderer.removeListener('elnox:preview-nav', listener)
  },
  onOpenFolderRequested: callback => {
    const listener = () => callback()
    ipcRenderer.on('elnox:open-folder-requested', listener)

    return () => ipcRenderer.removeListener('elnox:open-folder-requested', listener)
  },
  onOpenUpdatesRequested: callback => {
    const listener = () => callback()
    ipcRenderer.on('elnox:open-updates', listener)

    return () => ipcRenderer.removeListener('elnox:open-updates', listener)
  },
  onDeepLink: callback => {
    const listener = (_event, payload) => callback(payload)
    ipcRenderer.on('elnox:deep-link', listener)

    return () => ipcRenderer.removeListener('elnox:deep-link', listener)
  },
  signalDeepLinkReady: () => ipcRenderer.invoke('elnox:deep-link-ready'),
  // A pop-out's Sign in to Nous: the main window runs it (electron/cloud-signin-window.ts).
  requestCloudSignIn: () => ipcRenderer.send('elnox:cloud-signin:request'),
  takeCloudSignInRequest: () => ipcRenderer.invoke('elnox:cloud-signin:take'),
  onCloudSignInRequested: callback => {
    const listener = () => callback()
    ipcRenderer.on('elnox:cloud-signin:start', listener)

    return () => ipcRenderer.removeListener('elnox:cloud-signin:start', listener)
  },
  // The main window's sign-in succeeded: every window hears it (a parked Cloud machine redials).
  cloudSignInDone: () => ipcRenderer.send('elnox:cloud-signin:done'),
  onCloudSignedIn: callback => {
    const listener = () => callback()
    ipcRenderer.on('elnox:cloud-signin:signed-in', listener)

    return () => ipcRenderer.removeListener('elnox:cloud-signin:signed-in', listener)
  },
  probePluginRepo: payload => ipcRenderer.invoke('elnox:plugin:probe', payload),
  installDesktopPlugin: payload => ipcRenderer.invoke('elnox:plugin:installDesktop', payload),
  removeDesktopPlugin: payload => ipcRenderer.invoke('elnox:plugin:removeDesktop', payload),
  onWindowStateChanged: callback => {
    const listener = (_event, payload) => callback(payload)
    ipcRenderer.on('elnox:window-state-changed', listener)

    return () => ipcRenderer.removeListener('elnox:window-state-changed', listener)
  },
  onFocusSession: callback => {
    const listener = (_event, sessionId) => callback(sessionId)
    ipcRenderer.on('elnox:focus-session', listener)

    return () => ipcRenderer.removeListener('elnox:focus-session', listener)
  },
  onNotificationAction: callback => {
    const listener = (_event, payload) => callback(payload)
    ipcRenderer.on('elnox:notification-action', listener)

    return () => ipcRenderer.removeListener('elnox:notification-action', listener)
  },
  onNotificationActivate: callback => {
    const listener = (_event, payload) => callback(payload)
    ipcRenderer.on('elnox:notification-activate', listener)

    return () => ipcRenderer.removeListener('elnox:notification-activate', listener)
  },
  onExternalOpenFailed: callback => {
    const listener = (_event, payload) => callback(payload)
    ipcRenderer.on('elnox:external-open-failed', listener)

    return () => ipcRenderer.removeListener('elnox:external-open-failed', listener)
  },
  onPreviewFileChanged: callback => {
    const listener = (_event, payload) => callback(payload)
    ipcRenderer.on('elnox:preview-file-changed', listener)

    return () => ipcRenderer.removeListener('elnox:preview-file-changed', listener)
  },
  onBackendExit: callback => {
    const listener = (_event, payload) => callback(payload)
    ipcRenderer.on('elnox:backend-exit', listener)

    return () => ipcRenderer.removeListener('elnox:backend-exit', listener)
  },
  // Soft gateway-mode apply finished tearing down the primary backend. Renderer
  // should wipe session lists + re-dial without a window reload. `detail.profile`
  // names the one profile whose route moved (a plugin's setProfileBackend).
  onConnectionApplied: callback => {
    const listener = (_event, detail) => callback(detail && typeof detail === 'object' ? detail : {})
    ipcRenderer.on('elnox:connection:applied', listener)

    return () => ipcRenderer.removeListener('elnox:connection:applied', listener)
  },
  onPowerResume: callback => {
    const listener = () => callback()
    ipcRenderer.on('elnox:power-resume', listener)

    return () => ipcRenderer.removeListener('elnox:power-resume', listener)
  },
  // AC ↔ battery transitions; renderers slow their backstop polls on battery.
  getOnBattery: () => ipcRenderer.invoke('elnox:power-battery:get'),
  onBatteryChanged: callback => {
    const listener = (_event, onBattery) => callback(Boolean(onBattery))
    ipcRenderer.on('elnox:power-battery', listener)

    return () => ipcRenderer.removeListener('elnox:power-battery', listener)
  },
  // Whether the user is at this computer, by the OS idle clock where one is trustworthy.
  presence: {
    get: () => ipcRenderer.invoke('elnox:presence:get'),
    onChange: callback => {
      const listener = (_event, snapshot) => callback(snapshot)
      ipcRenderer.on('elnox:presence', listener)

      return () => ipcRenderer.removeListener('elnox:presence', listener)
    }
  },
  onBootProgress: callback => {
    const listener = (_event, payload) => callback(payload)
    ipcRenderer.on('elnox:boot-progress', listener)

    return () => ipcRenderer.removeListener('elnox:boot-progress', listener)
  },
  // First-launch bootstrap progress -- emitted by the install.ps1 stage
  // runner in main.ts (apps/desktop/electron/bootstrap-runner.ts).
  // Renderer's install overlay subscribes to live events and queries the
  // current snapshot via getBootstrapState() to recover after a devtools
  // reload mid-bootstrap.
  getBootstrapState: () => ipcRenderer.invoke('elnox:bootstrap:get'),
  probeLocalBackend: () => ipcRenderer.invoke('elnox:local-backend:probe'),
  continueBootstrapLocal: () => ipcRenderer.invoke('elnox:bootstrap:continue-local'),
  recycleBackend: profile => ipcRenderer.invoke('elnox:backend:recycle', profile),
  resetBootstrap: () => ipcRenderer.invoke('elnox:bootstrap:reset'),
  updateHold: {
    recheck: () => ipcRenderer.invoke('elnox:update-hold:recheck'),
    quit: () => ipcRenderer.invoke('elnox:update-hold:quit'),
    startAnyway: (request: { holdId: string; confirmed: true }) =>
      ipcRenderer.invoke('elnox:update-hold:start-anyway', request)
  },
  repairBootstrap: () => ipcRenderer.invoke('elnox:bootstrap:repair'),
  cancelBootstrap: () => ipcRenderer.invoke('elnox:bootstrap:cancel'),
  onBootstrapEvent: callback => {
    const listener = (_event, payload) => callback(payload)
    ipcRenderer.on('elnox:bootstrap:event', listener)

    return () => ipcRenderer.removeListener('elnox:bootstrap:event', listener)
  },
  getVersion: (scope?: { connectionId?: string; profile?: string }) => ipcRenderer.invoke('elnox:version', scope),
  relaunchApp: () => ipcRenderer.invoke('elnox:app:relaunch'),
  getMachineProfile: () => ipcRenderer.invoke('elnox:machine:profile'),
  getRemoteDisplayReason: () => ipcRenderer.invoke('elnox:get-remote-display-reason'),
  uninstall: {
    summary: () => ipcRenderer.invoke('elnox:uninstall:summary'),
    run: mode => ipcRenderer.invoke('elnox:uninstall:run', { mode }),
    openAppsSettings: () => ipcRenderer.invoke('elnox:uninstall:openAppsSettings')
  },
  updates: {
    check: opts => ipcRenderer.invoke('elnox:updates:check', opts),
    apply: opts => ipcRenderer.invoke('elnox:updates:apply', opts),
    setChannel: name => ipcRenderer.invoke('elnox:updates:channel:set', name),
    getPrestage: () => ipcRenderer.invoke('elnox:updates:prestage:get'),
    setPrestage: enabled => ipcRenderer.invoke('elnox:updates:prestage:set', enabled),
    onStatus: callback => {
      const listener = (_event, payload) => callback(payload)
      ipcRenderer.on('elnox:updates:status', listener)

      return () => ipcRenderer.removeListener('elnox:updates:status', listener)
    },
    onProgress: callback => {
      const listener = (_event, payload) => callback(payload)
      ipcRenderer.on('elnox:updates:progress', listener)

      return () => ipcRenderer.removeListener('elnox:updates:progress', listener)
    },
    takePendingRun: () => ipcRenderer.invoke('elnox:updates:metric:take'),
    ackPendingRun: sent => ipcRenderer.invoke('elnox:updates:metric:ack', sent),
    onPendingRun: callback => {
      const listener = () => callback()
      ipcRenderer.on('elnox:updates:metric:pending', listener)

      return () => ipcRenderer.removeListener('elnox:updates:metric:pending', listener)
    }
  },
  desktopMetrics: {
    setEnabled: (on, profile) => ipcRenderer.invoke('elnox:desktop-metrics:set-enabled', on, profile),
    takeRendererCrashes: () => ipcRenderer.invoke('elnox:desktop-metrics:crash:take'),
    ackRendererCrashes: sent => ipcRenderer.invoke('elnox:desktop-metrics:crash:ack', sent)
  },
  themes: {
    fetchMarketplace: id => ipcRenderer.invoke('elnox:vscode-theme:fetch', id),
    searchMarketplace: query => ipcRenderer.invoke('elnox:vscode-theme:search', query)
  },
  // Find-in-page (Ctrl/Cmd+F): delegates to Electron's
  // webContents.findInPage on the IPC sender's window so a Cmd+F pressed
  // in a secondary session window searches THAT window, not the primary.
  // `onFoundInPage` returns the unsubscribe fn; the renderer wires it via
  // `initFindInPageListener` in store/find-in-page.ts and tears it down
  // when the FindBar unmounts.
  findInPage: (query, options) => ipcRenderer.invoke('elnox:find-in-page', query, options),
  stopFindInPage: () => ipcRenderer.invoke('elnox:stop-find-in-page'),
  onFoundInPage: callback => {
    const listener = (_event, result) => callback(result)
    ipcRenderer.on('elnox:found-in-page', listener)

    return () => ipcRenderer.removeListener('elnox:found-in-page', listener)
  },
  // Main-process `before-input-event` forwards Ctrl/Cmd+F here so renderer
  // can open the FindBar even when the GTK compositor has already grabbed
  // the chord at the windowing layer (#81727).
  onOpenFindBarRequested: callback => {
    const listener = () => callback()
    ipcRenderer.on('elnox:open-find-bar', listener)

    return () => ipcRenderer.removeListener('elnox:open-find-bar', listener)
  }
})
