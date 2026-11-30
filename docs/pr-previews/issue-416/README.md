# Window control icon alignment

Before: `main` at `aa56a956`. After: `codex/416-window-controls`.

1440 × 900, Grimoire, 100% scale, cozy density. Captured the real desktop
Library preview with the native window API simulated to expose window controls
in Chromium. Both captures use the same native API shim and sample data; the
rendered controls and their CSS are the application implementation. No OS
window was closed. Crops show the upper-right 200 × 80 pixels, before and after
maximizing. The full app captures retain the surrounding UI.

The maximize and close glyphs now each span 12 × 12 pixels (excluding stroke),
with a 1⅓px stroke and unchanged 34 × 34px button targets. The cropped X view box
keeps both SVGs in the same 1rem box, so the icon cannot shrink inside its
button at larger text scales. Also measured matching glyph heights at 80%,
100%, and 150%; `after-scaled-controls.png` shows 150%. Maximize switches to
Restore and back through the simulated window API. Real Windows/Linux window
management was not exercised on this macOS host.
