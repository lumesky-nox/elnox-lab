/**
 * Which persisted keys are machine-level UI preferences (#145213).
 *
 * Only these leave localStorage for the machine's shared store, so native
 * Desktop and every browser that opens this machine's Webapp show the same
 * choices. Scoped families keep their scope inside the key name (a
 * `….profile.<name>` or per-connection suffix): only the location changes.
 *
 * Deliberately NOT here (they stay in this browser/window):
 * - credentials, grants and connection config: gateway registry, custom model
 *   endpoints, plugin decisions and preview-script grants, embed permissions;
 * - per-window or per-device runtime state: layout tree, open tiles and tabs,
 *   last route/session, scroll, zoom, pet and popout geometry, keep-awake;
 * - drafts, queues, journals and caches: composer queue, in-flight turns,
 *   pending/prepared submissions, previews, pricing, backend skin cache, the
 *   "provider configured" onboarding cache (each backend answers that itself);
 * - one-off notices: butterbar, update and real-profile prompts.
 */

const SHARED_KEYS: ReadonlySet<string> = new Set([
  // Appearance.
  'elnox-desktop-theme-v2',
  'elnox-desktop-mode-v1',
  'elnox-desktop-profile-themes-v1',
  'elnox-desktop-profile-modes-v1',
  'elnox-desktop-user-themes-v1',
  'elnox.desktop.backdrop.v1',
  'elnox.desktop.chat-text-scale.v1',
  'elnox.desktop.interfaceMode.v1',
  'elnox.desktop.portalAccent.v1',
  'elnox.desktop.portalArtwork.v1',
  'elnox.desktop.portalDensity.v1',
  'elnox.desktop.portalReadingWidth.v1',
  'elnox.desktop.textDirection',
  'elnox.desktop.translucency.v2',
  'elnox.desktop.user-bubble-transparency.v1',
  // Sessions sidebar and profile rail.
  'elnox.desktop.agentShell.v1',
  'elnox.desktop.agentsGroupedByWorkspace',
  'elnox.desktop.profileColors',
  'elnox.desktop.profileOrder',
  'elnox.desktop.profileRailVisible',
  'elnox.desktop.sessionListDensity',
  'elnox.desktop.sessionOrder',
  'elnox.desktop.sessionOrder.manual',
  'elnox.desktop.showAllProfiles',
  'elnox.desktop.sidebarAgentsGrouped.allProfiles',
  'elnox.desktop.sidebarCardRows',
  'elnox.desktop.sidebarGrouping',
  'elnox.desktop.sidebarGrouping.allProfiles',
  'elnox.desktop.sidebarRowMeta',
  'elnox.desktop.sidebarShowAllSessions',
  'elnox.desktop.sidebarShowArchived',
  'elnox.desktop.sidebarSortKey',
  // Status bar.
  'elnox.desktop.statusbarHidden.v2',
  'elnox.desktop.statusbarOrder.v1',
  'elnox.desktop.statusbarVisible.v2',
  // Transcript and tools.
  'elnox.desktop.hideThreadTimeline',
  'elnox.desktop.reasoning.collapsedByDefault',
  'elnox.desktop.toolView.hideCodeDiffs',
  'elnox.desktop.toolView.technical',
  // Shell, panes and behaviour.
  'elnox.desktop.alwaysExternalLinks.v1',
  'elnox.desktop.capabilities.catalogCardView',
  'elnox.desktop.composerPopout.enabled',
  'elnox.desktop.composerPopout.gesturesEnabled',
  'elnox.desktop.files.showIgnored',
  'elnox.desktop.keybinds',
  'elnox.desktop.layoutPresets.v2',
  'elnox.desktop.panesFlipped',
  'elnox.desktop.tabStripDefault',
  'elnox.desktop.titlebarAppActions',
  // Guidance: what the user already skipped, saw or dismissed does not come
  // back in every new browser or origin (#145600).
  'elnox-onboarding-skipped-v1',
  'elnox.desktop.guidance.v1',
  'elnox.desktop.tips.last.v1',
  'elnox.desktop.tips.next.v1',
  'elnox.desktop.tips.retired.v1',
  'elnox.desktop.tips.rotation.v1',
  'elnox.desktop.tips.shownAt.v1',
  'elnox.desktop.tours.v1',
  // Sound and media.
  'elnox.desktop.autoSpeakReplies',
  'elnox.desktop.completionSoundVariantId',
  'elnox.desktop.hapticsMuted',
  'elnox.desktop.videoPlaybackSpeed',
  // Model picker.
  'elnox.desktop.collapsed-providers',
  'elnox.desktop.favorite-models',
  // visible-models is a diff against known-models: they only make sense together.
  'elnox.desktop.known-models',
  'elnox.desktop.model-presets',
  'elnox.desktop.visible-models'
])

/** Families whose scope rides in the key suffix (gateway aliases/order/collapsed). */
const SHARED_PREFIXES: readonly string[] = ['elnox.desktop.sidebar.gatewayGroups.v1.']

export function isSharedPreferenceKey(key: string): boolean {
  return SHARED_KEYS.has(key) || SHARED_PREFIXES.some(prefix => key.startsWith(prefix))
}
