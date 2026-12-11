import type { GatewayHostTranslations } from './types_gateway_host'

// Settings → Gateways copy where the connection cannot change, spread into de.ts.
export const deGatewayHost: GatewayHostTranslations = {
  unavailableTitle: 'Gateway-Einstellungen nicht verfügbar',
  unavailableDesc: 'Die Desktop-IPC-Brücke stellt keine Gateway-Einstellungen bereit.',
  webappHostTitle: 'Elnox-Host',
  webappHostDesc:
    'Die Webapp läuft immer auf dem Elnox-Host, der sie bereitstellt. Die gespeicherten Verbindungen unten sind die Liste dieses Rechners, geteilt mit der Elnox-Desktop-App; andere Gateways werden über diesen Host erreicht.',
  webappOauthPaste: {
    title: 'Anmeldung abschließen',
    description:
      'Wenn der Anmelde-Tab auf einer Adresse endete, die nicht lädt (dieser Browser läuft nicht auf dem Rechner des Gateways), füge diese Adresse hier ein.',
    placeholder: 'http://127.0.0.1:…/webapp/gateway-connections/oauth/callback?…',
    finish: 'Abschließen',
    failed: 'Anmeldung konnte nicht abgeschlossen werden'
  },
  webAccess: {
    title: 'Webzugriff',
    intro: "Verwalte den Webapp-Listener des Gateways. Angemeldete Personen können auf diesem Computer Befehle ausführen.",
    failed: 'Der Webzugriff konnte nicht geändert werden',
    running: 'Läuft',
    stopped: 'Gestoppt',
    starting: 'Wird gestartet',
    stopping: 'Wird gestoppt',
    restartNeeded: 'Neustart nötig',
    unavailable: 'Nicht verfügbar',
    notRunningDetail: "Führe `elnox webapp` aus, um sie lokal zu öffnen.",
    runningLan: 'Öffne diese Adresse auf einem Gerät im selben Netzwerk.',
    runningPublic: 'Über deine URL bereitgestellt.',
    runningLocal: "Nur auf diesem Computer erreichbar.",
    pendingOn: 'Gespeichert. Das Gateway stellt die Web-App nach seinem Neustart bereit.',
    pendingOff: 'Ausgeschaltet, aber das Gateway stellt die Web-App bis zu seinem Neustart weiter bereit.',
    unavailableDetail: reason => `Das Gateway konnte die Web-App nicht bereitstellen: ${reason}`,
    restartBusy:
      'Gespeichert. Ein Chat läuft, deshalb wurde das Gateway nicht neu gestartet. Wähle „Gateway neu starten“, sobald er beendet ist.',
    restartFailed:
      'Gespeichert, aber das Gateway konnte nicht neu starten. Wähle „Gateway neu starten“, um es erneut zu versuchen.',
    restartFailedBecause: reason => `Das Gateway konnte nicht neu starten: ${reason}`,
    startTimedOut: 'Das Gateway hat die Web-App nicht innerhalb von 90 Sekunden bereitgestellt.',
    stopTimedOut: 'Das Gateway hat die Bereitstellung der Web-App nicht innerhalb von 90 Sekunden beendet.',
    stop: 'Stoppen',
    restartGateway: 'Gateway neu starten',
    lanUnencrypted:
      'Die Verbindung ist nicht verschlüsselt: Andere in diesem Netzwerk könnten mitlesen, was du sendest und empfängst.',
    multiAccount: providers =>
      `Die Anmeldung über ${providers} kann mehr als ein Konto zulassen. Wer sich anmeldet, handelt als du, mit denselben Chats, demselben Gedächtnis, demselben Agenten und demselben Terminal. Gib jeder Person ein eigenes Profil oder eine eigene Elnox-Instanz.`,
    multiAccountDocs: 'Ein Besitzer pro Elnox'
  },
  userDevice: {
    section: 'Dein Computer',
    title: 'Ausführung auf diesem Computer',
    description:
      'Agenten auf deinen anderen Rechnern und in Hermes Cloud dürfen Befehle ausführen, Dateien lesen und bearbeiten und Apps auf diesem Computer nutzen. Die Befehlsfreigaben von Elnox gelten weiterhin.',
    modes: { off: 'Aus', ask: 'Jedes Mal fragen', always: 'Immer erlauben' },
    status: (os, shell) => `${os} · ${shell}`,
    noGitBash:
      'Zum Ausführen von Befehlen wird Git for Windows benötigt. Installiere es von git-scm.com und starte Elnox neu.',
    computerUseOn: 'Computersteuerung ist verfügbar.',
    computerUseOff: 'Computersteuerung ist auf diesem Computer nicht installiert.',
    failed: 'Einstellung konnte nicht geändert werden'
  }
}
