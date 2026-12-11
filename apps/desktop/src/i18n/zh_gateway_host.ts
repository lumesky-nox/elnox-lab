import type { GatewayHostTranslations } from './types_gateway_host'

// Settings → Gateways copy where the connection cannot change, spread into zh.ts.
export const zhGatewayHost: GatewayHostTranslations = {
  unavailableTitle: '网关设置不可用',
  unavailableDesc: '桌面 IPC 桥未暴露网关设置。',
  webappHostTitle: 'Elnox 主机',
  webappHostDesc:
    'Webapp 始终运行在提供它的 Elnox 主机上。下方已保存的连接是这台机器的列表，与 Elnox Desktop 应用共享；其他网关通过此主机访问。',
  webappOauthPaste: {
    title: '完成登录',
    description: '如果登录标签页停在无法打开的地址（此浏览器不在网关所在的机器上），请将该地址粘贴到这里。',
    placeholder: 'http://127.0.0.1:…/webapp/gateway-connections/oauth/callback?…',
    finish: '完成',
    failed: '无法完成登录'
  },
  webAccess: {
    title: '网页访问',
    intro: "管理网关 Web 应用。任何登录者都可以在此计算机上执行命令。",
    failed: '无法更改网页访问',
    running: '运行中',
    stopped: '已停止',
    starting: '正在启动',
    stopping: '正在停止',
    restartNeeded: '需要重启',
    unavailable: '不可用',
    notRunningDetail: "运行 `elnox webapp` 在本机打开。",
    runningLan: '在同一网络中的设备上打开此地址。',
    runningPublic: '通过你的网址提供服务。',
    runningLocal: "仅可在本机打开。",
    pendingOn: '已保存。网关重启后将提供网页应用。',
    pendingOff: '已关闭，但网关在重启前仍会继续提供网页应用。',
    unavailableDetail: reason => `网关无法提供网页应用：${reason}`,
    restartBusy: '已保存。有对话正在进行，因此网关没有重启。对话结束后请选择“重启网关”。',
    restartFailed: '已保存，但网关无法重启。请选择“重启网关”重试。',
    restartFailedBecause: reason => `网关无法重启：${reason}`,
    startTimedOut: '网关未能在 90 秒内提供网页应用。',
    stopTimedOut: '网关未能在 90 秒内停止提供网页应用。',
    stop: '停止',
    restartGateway: '重启网关',
    lanUnencrypted: '连接未加密：同一网络中的其他人可能读取你发送和接收的内容。',
    multiAccount: providers =>
      `通过 ${providers} 登录可能允许多个账户进入。每个登录的人都以你的身份操作，使用相同的聊天、记忆、智能体和终端。请为每个人提供独立的配置文件或 Elnox 实例。`,
    multiAccountDocs: '每个 Elnox 只有一个所有者'
  },
  userDevice: {
    section: '你的电脑',
    title: '在此电脑上执行',
    description:
      '允许你其他机器上和 Hermes Cloud 中的智能体在这台电脑上运行命令、读取和编辑文件以及使用应用。Elnox 的命令审批仍然适用。',
    modes: { off: '关闭', ask: '每次询问', always: '始终允许' },
    status: (os, shell) => `${os} · ${shell}`,
    noGitBash:
      '需要 Git for Windows 才能在此运行命令。请从 git-scm.com 安装，然后重启 Elnox。',
    computerUseOn: '电脑操控可用。',
    computerUseOff: '此电脑未安装电脑操控。',
    failed: '无法更改此设置'
  }
}
