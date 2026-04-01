# Project: LoL Healing Tool

## Frontend Design Guidelines

### Design Philosophy
- **No generic defaults.** No purple gradients, no rounded-everything, no cookie-cutter layouts.
- Every design choice must be intentional and serve the user experience.
- Before writing any UI code, define: purpose, audience, mood, and visual direction.

### Visual Direction
- **Theme:** Dark gaming aesthetic inspired by League of Legends client UI
- **Color Palette:**
  - Primary: Gold/amber tones (`#C89B3C`, `#F0E6D2`) — echoing LoL's gold UI accents
  - Background: Deep blues/dark navy (`#010A13`, `#0A1428`, `#1E2328`)
  - Accent: Teal/cyan (`#0AC8B9`) for interactive elements and highlights
  - Danger/health: Red (`#E84057`) for damage, Green (`#1FAD5F`) for healing
  - Text: Light gold (`#A09B8C`) for body, bright gold (`#F0E6D2`) for headings
- **Typography:**
  - Headings: Bold, semi-condensed sans-serif (Beaufort for LoL, or Inter/Spiegel as web alternatives)
  - Body: Clean sans-serif, good readability at small sizes
  - Data/stats: Monospace or tabular figures for number alignment
- **Borders & Surfaces:**
  - Subtle gold borders on key containers (`1px solid rgba(200, 155, 60, 0.3)`)
  - Frosted glass / semi-transparent panels over dark backgrounds
  - Hextech-inspired angular accents where appropriate

### Component Standards
- Use CSS custom properties for all theme values — no hardcoded colors
- Responsive: mobile-first, but optimized for desktop (primary use case for gamers)
- Animations: subtle and fast (150-250ms). No bouncy or playful motion — keep it sharp and precise
- Loading states: use skeleton screens, not spinners
- Data tables: zebra striping with hover highlights, sortable columns

### Layout Principles
- Dashboard-style layout with clear information hierarchy
- Stats and numbers should be scannable at a glance
- Group related healing data logically (by champion, by item, by game phase)
- Use cards/panels to separate distinct data sections

### Accessibility
- Minimum contrast ratio 4.5:1 for text
- All interactive elements must have visible focus states
- Color should never be the only way to convey information — use icons/labels too

### Tech Preferences
- Vanilla HTML/CSS/JS unless complexity demands a framework
- If a framework is needed, prefer React or Vue
- Tailwind CSS is acceptable — use with custom theme config matching the palette above
- Chart library: Chart.js or lightweight alternatives for data visualization

## Code Standards
- Clean, readable code over clever code
- Comment only when logic isn't self-evident
- Use semantic HTML elements
- CSS: prefer custom properties and logical grouping over utility-class soup
