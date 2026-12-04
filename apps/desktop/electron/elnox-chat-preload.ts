import { contextBridge, ipcRenderer } from 'electron'

import { createElnoxChatBridge } from './elnox-chat-bridge'

if (process.isMainFrame) {
  contextBridge.exposeInMainWorld('elnoxChat', createElnoxChatBridge(ipcRenderer))
}
