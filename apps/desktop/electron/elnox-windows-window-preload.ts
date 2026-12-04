import { ipcRenderer } from 'electron'

ipcRenderer.send('elnox-windows-window:sandbox', process.sandboxed === true)
