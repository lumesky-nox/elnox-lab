import type { ThemeColors } from './theme.js'

const RICH_RE = /\[(?:bold\s+)?(?:dim\s+)?(#(?:[0-9a-fA-F]{3,8}))\]([\s\S]*?)(\[\/\])/g

export function parseRichMarkup(markup: string): Line[] {
  const lines: Line[] = []

  for (const raw of markup.split('\n')) {
    const trimmed = raw.trimEnd()

    if (!trimmed) {
      lines.push(['', ' '])

      continue
    }

    const matches = [...trimmed.matchAll(RICH_RE)]

    if (!matches.length) {
      lines.push(['', trimmed])

      continue
    }

    let cursor = 0

    for (const m of matches) {
      const before = trimmed.slice(cursor, m.index)

      if (before) {
        lines.push(['', before])
      }

      lines.push([m[1]!, m[2]!])
      cursor = m.index! + m[0].length
    }

    if (cursor < trimmed.length) {
      lines.push(['', trimmed.slice(cursor)])
    }
  }

  return lines
}

const DIAMOND_ART = [
  '              ◆',
  '            ▟   ▙',
  '          ▟       ▙',
  '        ▟           ▙',
  '      ▟               ▙',
  '    ▟                   ▙',
  '  ▟                       ▙',
  ' ◆            ◆            ◆',
  '  ▜                       ▛',
  '    ▜                   ▛',
  '      ▜               ▛',
  '        ▜           ▛',
  '          ▜       ▛',
  '            ▜   ▛',
  '              ◆'
]

const DIAMOND_GRADIENT = [2, 2, 1, 1, 0, 0, 0, 0, 0, 0, 0, 1, 1, 2, 2] as const

export function sessionHero(c: ThemeColors, customHero?: string): Line[] {
  if (customHero) {
    return parseRichMarkup(customHero)
  }

  const p = [c.primary, c.accent, c.border, c.muted]

  return DIAMOND_ART.map((text, i) => [p[DIAMOND_GRADIENT[i]!] ?? c.muted, text])
}

export const DEFAULT_HERO_WIDTH = Math.max(...DIAMOND_ART.map(line => line.length))

export const artWidth = (lines: Line[]) => lines.reduce((m, [, t]) => Math.max(m, t.length), 0)

type Line = [string, string]
