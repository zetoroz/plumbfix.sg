# PlumbFix design system

World: plain, fast, black-and-white utility. A plumbing emergency wants a tool, not a brochure. Derived from the Uber reference (REFERENCE.md); no Uber names, logos or fonts are used.

If a skill conflicts with this file, this file wins.

## Colour

| Token | Hex | Role |
|---|---|---|
| `--ink` | #000000 | Headings, primary buttons, footer ground, dark bands |
| `--ink-raised` | #282828 | Raised cards on dark bands |
| `--canvas` | #ffffff | Page ground |
| `--canvas-soft` | #efefef | Form inputs, soft cards, category pills |
| `--canvas-softer` | #f3f3f3 | Alternate section ground, table header |
| `--pressed` | #e2e2e2 | Pressed state, table row lines, card borders |
| `--body` | #5e5e5e | Body text (6.48:1 on white, 5.64:1 on soft) |
| `--muted` | #6b6b6b | Secondary text, captions, meta (5.33:1 on white, 4.80:1 on softer) |
| `--hairline` | #afafaf | Dividers and icon strokes only. Never text (2.19:1) |
| `--signal` | #ffc043 | Price highlights and the "urgent" tag only, always with black text (12.87:1) |
| `--on-dark` | #ffffff | Text on black |
| `--on-dark-muted` | #b8b8b8 | Secondary text on black (10.59:1) |
| `--whatsapp` | #25d366 | The WhatsApp button fill only, black icon and text |

No other colours. No gradients.

## Type

Display: **Archivo** (700). Text: **Figtree** (400, 500, 600). Both Google Fonts, `font-display: swap`.

| Level | Desktop | Mobile (≤ 640px) | Weight | Use |
|---|---|---|---|---|
| display | 52 / 60 | 36 / 44 | 700 | Hero h1 only |
| h2 | 36 / 44 | 28 / 36 | 700 | Section headings, guide h1 |
| h3 | 24 / 32 | 22 / 28 | 700 | Card titles, guide h2 |
| h4 | 20 / 28 | 18 / 24 | 700 | Guide h3, FAQ questions |
| body-lg | 18 / 28 | 18 / 28 | 400 | Hero sub, guide lead |
| body | 16 / 24 | 16 / 24 | 400 | Running text |
| label | 16 / 20 | 16 / 20 | 500 | Buttons, nav, form labels |
| small | 14 / 20 | 14 / 20 | 400 | Meta, captions, footer |

Headings: letter-spacing -0.02em. Guide body copy max width 68ch.

## Spacing

4px base. Scale: 4, 8, 12, 16, 20, 24, 32, 48, 64, 96.
Section padding: 96 desktop, 64 mobile. Page gutter: 32 desktop, 16 mobile. Content max width 1200.

## Radius

0 for form inputs (square, the reference's signature), 8 small chips, 16 cards and the request-form card, 999 buttons and pills.

## Shadow

| Level | Value | Use |
|---|---|---|
| 1 | 0 4px 16px rgba(0,0,0,.12) | Resting cards on white |
| 2 | 0 4px 16px rgba(0,0,0,.16) | The hero enquiry card |
| 3 | 0 2px 8px rgba(0,0,0,.16) | Floating WhatsApp pill |

## Components

- **Nav:** white, 64px tall, wordmark left, 3 links, black pill "WhatsApp us" right. Mobile: wordmark plus the pill; links in a full-screen menu.
- **Hero:** white, h1 left, "What's the problem?" card right (stacks below on mobile). No form: each problem is a full-width row (name, "from" price, arrow) that opens WhatsApp with that problem pre-filled. Floating WhatsApp pill appears once the hero scrolls away.
- **Buttons:** primary black pill / white text; secondary white pill with 1px `--pressed` border; WhatsApp green pill with black text. 48px tall, 44px minimum tap.
- **Price card:** soft ground, job name (h4), price range set large in Archivo on a `--signal` highlight, 2 lines on what changes the price.
- **Guide card:** white, 16 radius, level-1 shadow, category label, title, one-line summary.
- **Table:** header `--canvas-softer`, label weight; rows divided by `--pressed`.
- **FAQ:** rows divided by `--pressed`, question in h4, plus/minus icon.
- **Footer:** black, `--on-dark` text, small type.

## Motion

Quick and mechanical, like a utility app. Buttons scale to 0.97 on press (100ms, ease-out), lift 1px on hover. Cards lift 2px on hover (200ms, cubic-bezier(.2,.8,.2,1)). Hero enters once: h1 then card, 60ms stagger, opacity and 8px rise. No scroll-triggered fades. Everything rests under `prefers-reduced-motion`.

## Changes from the reference (stage 2 review)

1. **Contrast:** reference mute grey #afafaf failed as text (2.19:1 on white, 1.91:1 on soft grey). Kept only for dividers; added `--muted` #6b6b6b for secondary text (5.33:1).
2. **Spacing:** dropped 6px, which is off the 4px base. Added 48, 64, 96 for section rhythm (reference stopped at 32).
3. **Type scale:** reference had display sizes 36 and 32 only 4px apart; dropped 32. Caption 12px raised to 14px for phone reading. Display line height 64 tightened to 60 (1.15).
4. **Fonts:** proprietary Uber Move replaced with Archivo + Figtree.
5. **Link blue** #0000ee dropped; links are black with an underline, to keep the two-colour world.
6. **Added** `--signal` yellow for prices and the WhatsApp green, both with black text (12.87:1 and 10.59:1).
7. **Kept on purpose:** h4 20 and body-lg 18 are close in size but h4 is Archivo 700 and body-lg is Figtree 400, so weight and face separate them.
