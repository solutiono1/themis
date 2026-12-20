# Design System Inspired by Themis (Derived from Reference Image 7)

## 1. Visual Theme & Atmosphere

Themis embodies a **quiet, architectural, and institutional-editorial** visual language. Rather than leaning on dark-mode crypto clichés or neon gradients, it pairs a warm alabaster stone canvas (`#F5F4F1`) with crisp white surfaces (`#FFFFFF`), razor-thin warm hairline borders (`#E5E3DD`), obsidian charcoal typography (`#141413`), and a signature **burnished bronze-amber atmospheric backdrop** (`#1C1208` → `#8A5218` → `#C67B28`) reserved strictly for high-emphasis product showcase and conversion frames.

### Key Characteristics
- **Warm Alabaster Canvas:** Every page rests on a calm `#F5F4F1` stone background that gives dense forensic telemetry breathing room and high daytime readability.
- **High-Contrast Editorial Serif Headings:** Tall, condensed editorial serif display type (`Instrument Serif`) communicates legal, customs, and institutional authority.
- **Technical Monospace Metadata:** Uppercase `10px–11px` tracked monospace eyebrows, NetUID badges (`SN28`, `SN19`), and tabular numeric scores (`70/100`) anchor the technical precision.
- **Architectural Hairline Borders:** Cards and tables rely on crisp `1px solid #E5E3DD` borders rather than heavy drop shadows.
- **Burnished Bronze Showcase Frames:** Deep warm espresso-to-amber photographic/atmospheric backdrops frame floating white UI cards for dramatic visual hierarchy without visual clutter.
- **Micro-Status Square Pips:** Subtle `6px` emerald (`#16A34A`), amber (`#D97706`), and crimson (`#DC2626`) indicators communicate live subnet health and risk states cleanly.
- **Vertical Signal-Bar Architectural Motif:** Full-width fine vertical bar graphics in the hero and footer visually echo cryptographic hash streams and multi-subnet signal density.

---

## 2. Color Palette & Roles

### Primary
- **Obsidian Ink (`#141413`):** Primary headings, primary CTA button fills, active brand mark, and high-contrast data figures.
- **Warm Alabaster (`#F5F4F1`):** Primary page background canvas across Landing, Workbench, Case Ledger, Forensic Dossier, and PQC Verifier.

### Accent Colors
- **Burnished Bronze (`#9A5B1A`):** Signature editorial accent used in atmospheric showcase backdrops, subtle highlights, and active focus rings.
- **Amber Glow (`#C67B28`):** Highlight stop in warm bronze showcase gradients and secondary editorial warmth.
- **Deep Espresso (`#1C1208`):** Dark anchor stop for burnished-bronze hero/CTA backdrop frames.

### Interactive
- **Primary Button Fill (`#141413`) / Hover (`#292826`):** Solid dark action buttons with crisp `#FFFFFF` text and subtle translate/arrow motion.
- **Secondary Button Fill (`#FFFFFF`) / Hover (`#F0EEE9`):** Outlined `1px solid #D8D5CD` buttons for secondary flows (`Verify Offline`, `Download JSON`).
- **Status Live / Verified (`#16A34A` / soft tint `#ECFDF3`):** Live Bittensor subnets (`HTTP 200`), `APPROVE` verdicts, and `PQ-VERIFIED` seals.
- **Status Warning / Fallback (`#D97706` / soft tint `#FFFBEB`):** Deterministic fallback mode, `HOLD_FOR_REVIEW`, and tamper simulation trigger.
- **Status Critical / Tampered (`#DC2626` / soft tint `#FEF2F2`):** `REJECT`, `ESCALATE_SIU`, cross-case duplicate photo alerts, and invalid PQC signatures.

### Neutral Scale
- **Ink 900 (`#141413`):** Primary headings and labels.
- **Ink 700 (`#3D3B37`):** Subheadings and strong body text.
- **Ink 500 (`#66645E`):** Standard body paragraphs and descriptions.
- **Ink 400 (`#8C8980`):** Monospace eyebrows, table headers, and helper captions.
- **Stone 200 (`#E5E3DD`):** Default card, divider, and table row borders.
- **Stone 100 (`#ECEAE4`):** Subtle hover fill on white cards and input backgrounds.
- **Pure White (`#FFFFFF`):** Elevated cards, form panels, and floating showcase surfaces.

### Surface & Borders
- **Page Canvas:** `#F5F4F1`
- **Card Surface:** `#FFFFFF` with `1px solid #E5E3DD`
- **Inset / Code Surface:** `#F8F7F4` with `1px solid #E5E3DD`
- **Strong Border (Hover / Focus):** `#C8C4BA` / `#141413`

---

## 3. Typography Rules

### Font Family
- **Primary (Display):** `Instrument Serif`, Georgia, `"Times New Roman"`, serif
- **Secondary (UI / Body):** `Inter`, -apple-system, BlinkMacSystemFont, `"Segoe UI"`, sans-serif
- **Monospace (Telemetry / Crypto / Eyebrows):** `JetBrains Mono`, ui-monospace, SFMono-Regular, monospace

### Hierarchy

| Role | Font | Size | Weight | Line Height | Letter Spacing | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Display 1** | Instrument Serif | `56px–72px` | `400` | `1.04` | `-0.02em` | Hero H1, tight editorial rhythm |
| **Display 2** | Instrument Serif | `36px–48px` | `400` | `1.08` | `-0.015em` | Section headers (`Before we get to work.`) |
| **Heading 3** | Inter | `18px–20px` | `600` | `1.3` | `-0.01em` | Card titles, Workbench panel headers |
| **Body Large** | Inter | `16px–17px` | `400` | `1.6` | `0em` | Hero subtitle, section intros (max 60ch) |
| **Body Regular** | Inter | `14px` | `400` | `1.55` | `0em` | Card descriptions, table rows, form values |
| **Link / Nav** | JetBrains Mono | `11px` | `500` | `1.2` | `0.08em` | Uppercase tracked nav links |
| **Input** | Inter / Mono | `14px` | `400` | `1.4` | `0em` | Clean `#FFFFFF` field, mono for hashes/dates |
| **Caption / Eyebrow** | JetBrains Mono | `11px` | `500` | `1.3` | `0.06em` | Metadata, NetUID tags, metric captions |

### Principles
- Reserve `Instrument Serif` exclusively for Display H1/H2 headings and major verdict titles — never for paragraphs, form labels, or buttons.
- Keep landing-page copy minimal: 1–2 short lines per card, 1 sentence per hero subtitle, zero marketing buzzword filler.
- Apply `font-variant-numeric: tabular-nums` to all risk scores, USD amounts, block numbers, and latencies.
- Use uppercase `11px` `JetBrains Mono` with `0.08em` tracking for section eyebrows and navigation items.
- Maintain generous vertical rhythm between eyebrow, serif heading, and body copy.

---

## 4. Component Stylings

### Buttons
- **Primary Button:**
  - Background: `#141413` | Text Color: `#FFFFFF` | Padding: `10px 18px` | Border Radius: `6px` | Border: `1px solid #141413`
  - Font Size: `13px` | Font Weight: `500` | Font Family: `Inter` | Height: `40px` | Line Height: `1`
  - Hover State: Background `#292826`, subtle `-1px` lift, trailing chevron/arrow translates `+3px` (`transition: all 180ms cubic-bezier(0.22, 1, 0.36, 1)`)
  - Active State: `scale(0.985)`
- **Secondary / Ghost Button:**
  - Background: `#FFFFFF` | Text Color: `#141413` | Padding: `10px 16px` | Border Radius: `6px` | Border: `1px solid #D8D5CD`
  - Font Size: `13px` | Font Weight: `500` | Font Family: `Inter` | Height: `40px` | Line Height: `1`
  - Hover State: Background `#F0EEE9`, Border `#B9B5AA`
  - Active State: Background `#E5E3DD`
- **Tertiary Button:**
  - Background: `transparent` | Text Color: `#66645E` | Padding: `6px 10px` | Border Radius: `6px` | Border: `none`
  - Font Size: `12px` | Font Weight: `500` | Font Family: `JetBrains Mono` | Height: `32px` | Line Height: `1.2`
  - Hover State: Text `#141413`, Background `#ECEAE4`
  - Active State: Background `#E5E3DD`

### Cards & Containers
- **Standard Card:** Background `#FFFFFF` | Border `1px solid #E5E3DD` | Border Radius `10px` | Padding `24px` | Box Shadow `0 1px 2px rgba(20,20,19,0.03)` | Hover Border `#CBC7BD`
- **Feature Card (Wide / Bronze Frame):** Outer atmospheric bronze backdrop (`border-radius: 14px`, `padding: 32px–48px`) framing an inset `#FFFFFF` surface (`border-radius: 10px`, `box-shadow: 0 20px 50px rgba(20,12,4,0.22)`)
- **Highlighted Container (Alert / Verdict):** Soft semantic tint (`#ECFDF3`, `#FFFBEB`, or `#FEF2F2`) with matching `1px` border (`#BBF7D0`, `#FDE68A`, `#FECACA`) and `10px` radius

### Inputs & Forms
- **Text Input:** Background `#FFFFFF` | Text `#141413` | Padding `10px 12px` | Border `1px solid #D8D5CD` | Radius `6px` | Height `40px` | Placeholder `#8C8980` | Focus Border `#141413` + `0 0 0 3px rgba(20,20,19,0.08)` | Disabled Background `#F5F4F1` + Text `#8C8980`
- **Input Label:** `12px` `Inter` weight `500`, color `#3D3B37`, `margin-bottom: 6px`
- **Input Helper Text:** `11px` `JetBrains Mono`, color `#8C8980`

### Navigation
- **Primary Navigation:** Sticky `64px` top bar, Background `rgba(245, 244, 241, 0.90)` with `backdrop-filter: blur(12px)`, bottom border `1px solid #E5E3DD`
- **Navigation Link:** `11px` uppercase `JetBrains Mono`, `0.08em` tracking, `#66645E` default, `#141413` hover/active with crisp bottom underline or `#ECEAE4` pill

---

## 5. Layout Principles

### Spacing System
Base unit: `4px`. Scale: `4, 8, 12, 16, 20, 24, 32, 48, 64, 96, 128px`.
- Tight component gaps: `8px–12px`
- Card internal padding: `20px–28px`
- Grid gutters: `16px–24px`
- Section vertical breathing room: `80px–112px`

### Grid & Container
- Max width: `1200px` for Landing editorial sections; `1360px` for `/workbench` and `/cases/[id]` operational density.
- Grids: 12-column responsive layout (`3x2` for capabilities & architecture metrics, `5/7` split for Workbench intake vs. live trace).

### Whitespace Philosophy
Generous, editorial whitespace is the primary luxury signal. Every section opens with breathing room (`80px+`), minimal text, and clear focal anchors so judges and enterprise buyers scan the entire value proposition effortlessly in under 20 seconds.

### Border Radius Scale
- `4px`: Inline tags, NetUID pills, micro-badges
- `6px`: Buttons, inputs, tabs
- `10px`: Standard white cards, tables, modals
- `14px`: Burnished-bronze atmospheric feature & CTA frames
- `9999px`: Status dots & live indicator pills

---

## 6. Depth & Elevation

| Level | Treatment | Use |
| :--- | :--- | :--- |
| **Flat** | No shadow, `1px solid #E5E3DD` | Standard bento cards, tables, FAQ rows |
| **Subtle** | `0 1px 3px rgba(20,20,19,0.04)` | Interactive cards, input fields on hover |
| **Elevated** | `0 20px 50px rgba(20,12,4,0.22)` | Floating white UI cards inside bronze showcase frames & cookie banner |

---

## 7. Do's and Don'ts

### Do
- Use `#F5F4F1` warm alabaster canvas with `#FFFFFF` crisp cards and `#E5E3DD` hairline borders.
- Pair `Instrument Serif` display headings with `Inter` UI copy and `JetBrains Mono` technical metadata.
- Keep landing copy razor-short (under 2 lines per card) with zero unsupported claims or fake testimonials.
- Use smooth `180ms` cubic-bezier button hover transitions (arrow nudge, border contrast, subtle lift).
- Surface real Bittensor subnets, real Finney block anchors, and honest `LIVE` vs `FALLBACK` telemetry.
- Include explicit form consent, Cookie Banner, `/terms`, `/privacy`, `/cookies`, and working case deletion.

### Don't
- Never revert to generic dark-navy neon-blue/purple crypto templates or glowing glassmorphism.
- Never display fake logos ("AWS", "J.P. Morgan"), fake reviews, or unverified `99.99%` SLA claims.
- Never clutter cards with walls of paragraph text or cheesy AI-generated robot/brain stock art.
- Never use serif fonts for form inputs, tables, or buttons.

---

## 8. Responsive Behavior

### Breakpoints
| Name | Width | Key Changes |
| :--- | :--- | :--- |
| **Mobile** | `< 640px` | Single-column stack, compact nav drawer/links, `40px` H1 |
| **Tablet** | `640px–1024px` | 2-column grids, stacked Workbench intake above trace |
| **Desktop** | `1024px–1280px` | 3-column bento grids, 5/7 split Workbench |
| **Wide** | `> 1280px` | Centered `1200px` editorial / `1360px` operational container |

### Touch Targets
Minimum `40px` button/input height; `8px–12px` minimum gap between adjacent interactive controls.

### Collapsing Strategy
Top nav collapses secondary links cleanly on mobile while keeping brand mark + primary CTA visible; 3-column bento cards collapse `3 → 2 → 1`; bronze showcase frames reduce padding from `48px` to `16px`.

---

## 9. Agent Prompt Guide

### Quick Color Reference
- Canvas: `#F5F4F1`
- Card: `#FFFFFF`
- Border: `#E5E3DD`
- Primary Ink / CTA: `#141413` (Hover `#292826`)
- Muted Text: `#66645E`
- Mono Meta: `#8C8980`
- Bronze Frame: `#1C1208` → `#8A5218` → `#C67B28`
- Status: Live `#16A34A` | Warning `#D97706` | Critical `#DC2626`

### Iteration Guide
1. Always set page canvas to `#F5F4F1` and primary cards to `#FFFFFF` with `1px solid #E5E3DD`.
2. Always use `Instrument Serif` for Display H1/H2 (`font-normal tracking-tight`), `Inter` for UI/body, and `JetBrains Mono` for uppercase nav links, NetUID tags, and hashes.
3. Always use `#141413` for primary buttons with `#FFFFFF` text, `6px` radius, and trailing arrow `group-hover:translate-x-0.5` transition.
4. Always wrap showcase previews and the bottom CTA in the warm burnished-bronze atmospheric frame (`#1C1208` → `#8A5218` → `#C67B28`).
5. Always keep copy ultra-concise — cut filler adjectives and unverified marketing claims.
6. Never add fake testimonials, fake customer logos, or unverified compliance badges.
7. Always include the subtle Cookie Consent Banner and footer links to `/terms`, `/privacy`, and `/cookies`.
8. Always require explicit submission consent on Workbench forms and support one-click case deletion (`DELETE /api/v1/cases/{id}`).
9. Always preserve pure-browser zero-trust verification on `/verify` with the 1-field tamper test.
10. Always use the custom **Themis** geometric scales mark as both favicon and top-left navbar logo.
