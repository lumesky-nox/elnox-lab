import type { GatewayHostTranslations } from './types_gateway_host'

// Settings → Gateways copy where the connection cannot change, spread into es.ts.
export const esGatewayHost: GatewayHostTranslations = {
  unavailableTitle: 'Ajustes del gateway no disponibles',
  unavailableDesc:
    'Los ajustes de conexión solo se pueden cambiar desde la app Elnox Desktop en el equipo que la ejecuta.',
  webappHostTitle: 'Host de Elnox',
  webappHostDesc:
    'La Webapp siempre se ejecuta en el host de Elnox que la sirve. Las conexiones guardadas de abajo son la lista de esta máquina, compartida con la app Elnox Desktop; los demás gateways se alcanzan a través de este host.',
  webappOauthPaste: {
    title: 'Terminar de iniciar sesión',
    description:
      'Si la pestaña de inicio de sesión terminó en una dirección que no carga (este navegador no está en la máquina del gateway), pega esa dirección aquí.',
    placeholder: 'http://127.0.0.1:…/webapp/gateway-connections/oauth/callback?…',
    finish: 'Terminar',
    failed: 'No se pudo terminar el inicio de sesión'
  },
  webAccess: {
    title: 'Acceso web',
    intro: "Gestiona el acceso web de la puerta de enlace. Quienes inicien sesión pueden ejecutar comandos en este equipo.",
    failed: 'No se pudo cambiar el acceso web',
    running: 'En ejecución',
    stopped: 'Detenido',
    starting: 'Iniciando',
    stopping: 'Deteniendo',
    restartNeeded: 'Reinicio necesario',
    unavailable: 'No disponible',
    notRunningDetail: "Ejecuta `elnox webapp` para abrirlo localmente.",
    runningLan: 'Abre esta dirección en un dispositivo de la misma red.',
    runningPublic: 'Servido a través de tu URL.',
    runningLocal: "Solo se puede abrir en este equipo.",
    pendingOn: 'Guardado. El gateway servirá la aplicación web cuando se reinicie.',
    pendingOff: 'Desactivado, pero el gateway sigue sirviendo la aplicación web hasta que se reinicie.',
    unavailableDetail: reason => `El gateway no pudo servir la aplicación web: ${reason}`,
    restartBusy:
      'Guardado. Hay un chat en curso, así que el gateway no se reinició. Elige «Reiniciar gateway» cuando termine.',
    restartFailed: 'Guardado, pero el gateway no pudo reiniciarse. Elige «Reiniciar gateway» para volver a intentarlo.',
    restartFailedBecause: reason => `El gateway no pudo reiniciarse: ${reason}`,
    startTimedOut: 'El gateway no sirvió la aplicación web en 90 segundos.',
    stopTimedOut: 'El gateway no dejó de servir la aplicación web en 90 segundos.',
    stop: 'Detener',
    restartGateway: 'Reiniciar gateway',
    lanUnencrypted: 'La conexión no está cifrada: otros en esta red podrían leer lo que envías y recibes.',
    multiAccount: providers =>
      `El inicio de sesión con ${providers} puede admitir más de una cuenta. Quien inicia sesión actúa como tú, con los mismos chats, memoria, agente y terminal. Da a cada persona su propio perfil o instancia de Elnox.`,
    multiAccountDocs: 'Un solo dueño por Elnox'
  },
  userDevice: {
    section: 'Tu ordenador',
    title: 'Ejecución en este ordenador',
    description:
      'Permite que los agentes de tus otras máquinas y de Hermes Cloud ejecuten comandos, lean y editen archivos y usen apps en este ordenador. Las aprobaciones de comandos de Elnox siguen aplicándose.',
    modes: { off: 'Desactivado', ask: 'Preguntar siempre', always: 'Permitir siempre' },
    status: (os, shell) => `${os} · ${shell}`,
    noGitBash:
      'Se necesita Git for Windows para ejecutar comandos aquí. Instálalo desde git-scm.com y reinicia Elnox.',
    computerUseOn: 'El uso del ordenador está disponible.',
    computerUseOff: 'El uso del ordenador no está instalado en este ordenador.',
    failed: 'No se pudo cambiar este ajuste'
  }
}
