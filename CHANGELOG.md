# Changelog

## 2026-04-10

### Design refresh (Zindi-inspired)

- **Color scheme:** shifted from the previous turquoise/FSO palette to a Zindi-inspired palette (clean white background, dark neutral ink, Zindi orange `#f56e41` as the primary accent). Dark mode retained with a neutral dark theme (`#141414` / `#1c1c1c`) and the same orange accent.
- **Reduced brutalism:** softened the UI away from hard offset shadows and sharp corners.
  - Rounded corners on cards, buttons, pills, panels, icons, and avatars.
  - Replaced thick ink borders / offset shadows with lighter borders and soft elevation.
  - Updated hover states to subtle lift/shadow instead of hard offset shifts.
- **Buttons:** primary CTA styled orange-first (Zindi-style), with softer hover/active states; ghost/done buttons softened.
- **Typography:** switched UI/body fonts to **IBM Plex Sans** (Zindi uses IBM Plex Sans) while keeping **IBM Plex Mono** for code/monospace labels.
- **UI details:** rounded progress bar, softened pills (including done state), updated nav active/hover styling, and refreshed theme-color meta for light/dark.

### Theme toggle & brand decorations

- **Dark/light mode switch:** added a manual theme toggle in the header (`app/components/ThemeToggle.tsx`) with localStorage persistence and an inline no-flash theme script in `app/root.tsx`. Dark mode remains supported (system preference by default, manual override when toggled).
- **Zindi octagon blocks:** added the 3 Zindi brand block/octagon decorations to the home hero (`public/brand/block-*.png`, `app/routes/home.tsx`, `app/app.css`) as decorative elements, hidden on small screens.
