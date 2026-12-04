import '@/styles.css'

import { createRoot } from 'react-dom/client'
import { MemoryRouter } from 'react-router'

import type { OwnedChatPreload } from '@/api/elnox-chat-connection'
import { ElnoxConversation } from '@/api/elnox-conversation'
import { RootErrorBoundary } from '@/components/error-boundary'
import { RootTooltipProvider } from '@/components/ui/tooltip'
import { ThemeProvider } from '@/themes/context'

import { ElnoxChatWorkspace } from './elnox-chat-workspace'

export function mountElnoxChat(preload: OwnedChatPreload) {
  const root = createRoot(document.getElementById('root')!)
  const conversation = new ElnoxConversation(preload)

  // Use in-memory view state so conversation selection keeps the admitted file URL.
  root.render(
    <RootErrorBoundary>
      <ThemeProvider>
        <RootTooltipProvider>
          <MemoryRouter>
            <ElnoxChatWorkspace conversation={conversation} />
          </MemoryRouter>
        </RootTooltipProvider>
      </ThemeProvider>
    </RootErrorBoundary>
  )
  window.addEventListener('pagehide', () => {
    conversation.dispose()
    root.unmount()
  }, { once: true })
  void conversation.start()
}
