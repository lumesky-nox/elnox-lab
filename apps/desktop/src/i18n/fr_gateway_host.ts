import type { GatewayHostTranslations } from './types_gateway_host'

// Settings → Gateways copy where the connection cannot change, spread into fr.ts.
export const frGatewayHost: GatewayHostTranslations = {
  unavailableTitle: 'Paramètres du gateway indisponibles',
  unavailableDesc: "Le pont IPC du desktop n'expose pas les paramètres du gateway.",
  webappHostTitle: 'Hôte Elnox',
  webappHostDesc:
    'La Webapp s’exécute toujours sur l’hôte Elnox qui la sert. Les connexions enregistrées ci-dessous sont la liste de cette machine, partagée avec l’app Elnox Desktop ; les autres passerelles sont atteintes via cet hôte.',
  webappOauthPaste: {
    title: 'Terminer la connexion',
    description:
      'Si l’onglet de connexion s’est arrêté sur une adresse qui ne charge pas (ce navigateur n’est pas sur la machine de la passerelle), collez cette adresse ici.',
    placeholder: 'http://127.0.0.1:…/webapp/gateway-connections/oauth/callback?…',
    finish: 'Terminer',
    failed: 'Impossible de terminer la connexion'
  },
  webAccess: {
    title: 'Accès web',
    intro: "Gérez l’accès Web de la passerelle. Toute personne connectée peut exécuter des commandes sur cet ordinateur.",
    failed: "Impossible de modifier l'accès web",
    running: 'En cours',
    stopped: 'Arrêté',
    starting: 'Démarrage',
    stopping: 'Arrêt en cours',
    restartNeeded: 'Redémarrage requis',
    unavailable: 'Indisponible',
    notRunningDetail: "Exécutez `elnox webapp` pour l’ouvrir en local.",
    runningLan: 'Ouvrez cette adresse sur un appareil du même réseau.',
    runningPublic: 'Servi via votre URL.',
    runningLocal: "Accessible uniquement sur cet ordinateur.",
    pendingOn: "Enregistré. La passerelle servira l'application web après son redémarrage.",
    pendingOff: "Désactivé, mais la passerelle continue de servir l'application web jusqu'à son redémarrage.",
    unavailableDetail: reason => `La passerelle n'a pas pu servir l'application web : ${reason}`,
    restartBusy:
      "Enregistré. Une conversation est en cours, la passerelle n'a donc pas redémarré. Choisissez « Redémarrer la passerelle » une fois qu'elle est terminée.",
    restartFailed: "Enregistré, mais la passerelle n'a pas pu redémarrer. Choisissez « Redémarrer la passerelle » pour réessayer.",
    restartFailedBecause: reason => `La passerelle n'a pas pu redémarrer : ${reason}`,
    startTimedOut: "La passerelle n'a pas servi l'application web en 90 secondes.",
    stopTimedOut: "La passerelle n'a pas cessé de servir l'application web en 90 secondes.",
    stop: 'Arrêter',
    restartGateway: 'Redémarrer la passerelle',
    lanUnencrypted:
      "La connexion n'est pas chiffrée : d'autres personnes sur ce réseau pourraient lire ce que vous envoyez et recevez.",
    multiAccount: providers =>
      `La connexion via ${providers} peut admettre plus d'un compte. Toute personne connectée agit en votre nom, avec les mêmes discussions, la même mémoire, le même agent et le même terminal. Donnez à chacun son propre profil ou sa propre instance Elnox.`,
    multiAccountDocs: 'Un seul propriétaire par Elnox'
  },
  userDevice: {
    section: 'Votre ordinateur',
    title: 'Exécution sur cet ordinateur',
    description:
      'Autorisez les agents de vos autres machines et de Hermes Cloud à exécuter des commandes, lire et modifier des fichiers et utiliser des apps sur cet ordinateur. Les approbations de commandes de Elnox s’appliquent toujours.',
    modes: { off: 'Désactivé', ask: 'Demander à chaque fois', always: 'Toujours autoriser' },
    status: (os, shell) => `${os} · ${shell}`,
    noGitBash:
      'Git for Windows est nécessaire pour exécuter des commandes ici. Installez-le depuis git-scm.com, puis redémarrez Elnox.',
    computerUseOn: 'Le contrôle de l’ordinateur est disponible.',
    computerUseOff: 'Le contrôle de l’ordinateur n’est pas installé sur cet ordinateur.',
    failed: 'Impossible de modifier ce réglage'
  }
}
