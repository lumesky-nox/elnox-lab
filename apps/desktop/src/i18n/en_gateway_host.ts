import type { GatewayHostTranslations } from './types_gateway_host'

// Settings → Gateways copy where the connection cannot change, spread into en.ts.
export const enGatewayHost: GatewayHostTranslations = {
  unavailableTitle: 'Gateway settings unavailable',
  unavailableDesc: 'Connection settings can only be changed from the Elnox Desktop app on the computer running it.',
  webappHostTitle: 'Elnox host',
  webappHostDesc:
    'The Webapp always runs on the Elnox host that serves it. The saved connections below are this machine\'s list, shared with the Elnox Desktop app; other gateways are reached through this host.',
  webappOauthPaste: {
    title: 'Finish signing in',
    description:
      'If the sign-in tab ended on an address that would not load (this browser is not on the gateway\'s machine), paste that address here.',
    placeholder: 'http://127.0.0.1:…/webapp/gateway-connections/oauth/callback?…',
    finish: 'Finish',
    failed: 'Could not finish signing in'
  },
  webAccess: {
    title: 'Web access',
    intro: "Manage the gateway’s Webapp listener. Anyone signed in can run commands on this computer.",
    failed: "Couldn't change web access",
    running: 'Running',
    stopped: 'Stopped',
    starting: 'Starting',
    stopping: 'Stopping',
    restartNeeded: 'Restart needed',
    unavailable: 'Unavailable',
    notRunningDetail: "Run `elnox webapp` to open it locally.",
    runningLan: 'Open this address on a device on the same network.',
    runningPublic: 'Served through your URL.',
    runningLocal: "Only this computer can open it.",
    pendingOn: 'Saved. The gateway serves the web app once it restarts.',
    pendingOff: 'Turned off, but the gateway keeps serving the web app until it restarts.',
    unavailableDetail: reason => `The gateway couldn't serve the web app: ${reason}`,
    restartBusy: "Saved. A chat is running, so the gateway didn't restart. Choose Restart gateway once it ends.",
    restartFailed: "Saved, but the gateway couldn't restart. Choose Restart gateway to try again.",
    restartFailedBecause: reason => `The gateway couldn't restart: ${reason}`,
    startTimedOut: "The gateway didn't serve the web app within 90 seconds.",
    stopTimedOut: "The gateway didn't stop serving the web app within 90 seconds.",
    stop: 'Stop',
    restartGateway: 'Restart gateway',
    lanUnencrypted: 'The connection is not encrypted: others on this network could read what you send and receive.',
    multiAccount: providers =>
      `Sign-in through ${providers} can let in more than one account. Everyone who signs in acts as you, with the same chats, memory, agent and terminal. Give each person their own profile or Elnox instance.`,
    multiAccountDocs: 'One owner per Elnox'
  },
  userDevice: {
    section: 'Your computer',
    title: 'Execution on this computer',
    description:
      'Let agents running elsewhere, such as on Hermes Cloud, run commands, read and edit files, and use apps on this computer. Elnox’s command approvals still apply.',
    modes: { off: 'Off', ask: 'Ask every time', always: 'Always allow' },
    status: (os, shell) => `${os} · ${shell}`,
    noGitBash:
      'Git for Windows is needed to run commands here. Install it from git-scm.com, then restart Elnox.',
    computerUseOn: 'Computer use is available.',
    computerUseOff: 'Computer use is not installed on this computer.',
    failed: 'Could not change this setting'
  }
}
