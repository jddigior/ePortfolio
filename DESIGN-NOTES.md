# Design notes

## What makes a site read as AI-built (researched 2026-11-24)

Sources: 925 Studios ("AI slop fonts and gradients", "AI slop web design guide"), Utsubo ("The built-with-AI tell"), MindStudio and Aura ("avoid vibe-coded landing pages"), the Laith0003 ux-skill "Anti AI slop ban list", Built In ("AI makes bad design look good enough"), plus Wikipedia's "Signs of AI writing" for copy.

Visual tells
- Inter (or another system grotesk) for everything, with no deliberate type pairing
- Purple to blue gradients, gradient text, and gradient blobs or mesh backgrounds as wallpaper
- Glassmorphism cards (frosted blur, translucent white borders) and soft drop-shadow cards everywhere
- The stock SaaS skeleton: centered hero, three rounded feature cards in a row, logo strip, testimonial carousel, CTA band
- Oversized pill "eyebrow" labels above every heading that add no information
- Emoji or icon bullets, sparkle icons, a green "available for work" pulsing dot
- Hover effects on everything (tilt, glow, lift) that do nothing useful
- Dark mode with neon accents as the default "tech" look
- Skill bars and percentage meters ("Python 85%")
- Huge rounded corners on everything, identical radius and spacing on every element
- Stock or generated imagery instead of the person's own work
- Animated counters and scroll-triggered fade-ins on every block

Copy tells
- Generic hero lines ("Hi, I'm X, a passionate engineer who loves solving problems")
- Contrasts that add weight but no fact ("not just X, but Y"), one-line closers, forced groups of three
- Inflated words (seamless, robust, cutting-edge, passionate, leverage, showcase, delve)
- Bold labels with colons on every list item, em dashes everywhere
- Services sections and claims nobody can check

## Portfolio layout, December 2026

The homepage opens with Jonathan's work at Neuralink and Tesla alongside his isometric CAD render of Axon V2. The drawing labels link to the actual gearbox, wrist and gripper sections. The demo loads footage of three tests on demand. The full study distinguishes shoulder lift from payload at full reach.

The featured projects show a personal build and two student team designs. Every card includes an image, Jonathan's contribution and a result. The gallery at `/projects/` includes every visible project. Filtering sets a URL query parameter so a visitor can share a category or return to it from a case study. All projects remain visible without JavaScript.

The layout uses self-hosted DM Sans for headings and body text and IBM Plex Mono for drawing labels and project context. Font licenses are in `assets/fonts/`. The CAD illustration uses a background grid and a silhouette traced against `_src/axon-iso.png`. If the CAD view changes, update the inline clip path in `build.py` and the three callout positions in `assets/site.css`.

When reviewing changes, check both colour schemes, reduced motion, keyboard navigation and a narrow mobile screen. Verify deep links to Axon subsystems, demo playback, the project filters, the résumé and all local media after rebuilding.
