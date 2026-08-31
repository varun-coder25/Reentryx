# REENTRY-X Design Direction

## Three initial stylistic approaches

### Theme Name: Orbital Instrument
Very Brief Intro: A dark, restrained mission-control interface built around instrument panels, aerospace typography, and a single signal-orange accent. It feels precise, operational, and calm under pressure.
Probability: 0.07

### Theme Name: Polar Cartography
Very Brief Intro: A cool, map-led interface using ice blue, graphite, and cartographic linework to make the Earth and trajectory data feel like the primary story. It feels analytical, geographic, and quietly authoritative.
Probability: 0.04

### Theme Name: Flight Deck Paper
Very Brief Intro: A light technical field-notes aesthetic with warm white surfaces, black drafting lines, and safety-yellow annotations. It feels archival, legible, and engineered rather than software-native.
Probability: 0.02

## Chosen approach: Orbital Instrument

### Design Movement
Contemporary aerospace mission-control, informed by cockpit instrumentation, industrial technical manuals, and the restraint of modern flight software. The interface should feel like a live operations console rather than a consumer dashboard.

### Core Principles
1. **Signal over decoration.** Every accent communicates status, phase, selection, or risk; nothing glows without a reason.
2. **Instrument hierarchy.** Large numeric telemetry, compact labels, hairline dividers, and chart annotations establish an operational reading order.
3. **Grounded depth.** Graphite surfaces, subtle grain, recessed panels, and selective shadows create physicality without faux-3D gloss.
4. **Calm under uncertainty.** Trajectory uncertainty and local consequence zones remain visually distinct, with language that is precise and never sensational.

### Color Philosophy
The base is near-black graphite with blue-black secondary surfaces to evoke a control room after dark. Signal orange is the ownable brand color: it recalls atmospheric heating and hardware warning paint, but is used sparingly for active states and key trajectory events. Desaturated cyan indicates data in motion; pale gray-blue provides readable instrumentation text. Risk uses muted amber and red only when semantically necessary, never as ambient decoration.

### Layout Paradigm
A persistent left operations rail anchors navigation while the content area behaves like a staggered instrument bench: a telemetry strip, a large map/chart stage, and supporting diagnostic panels offset in deliberate columns. Dense information is framed by generous negative space and hairline alignment marks instead of card grids everywhere.

### Signature Elements
1. A vertical orange mission rail with numbered phase markers and a live status pulse.
2. Monospaced telemetry labels paired with oversized tabular numerals.
3. Fine crosshair, bracket, and coordinate motifs around maps, charts, and selected fragments.

### Interaction Philosophy
Interactions should feel like engaging instrumentation: selection is crisp, hover reveals context without shifting layout, and active states are shown with orange rails or cyan traces. Navigation changes the analysis view in place and preserves the operational shell. All controls remain keyboard reachable and communicate state with text as well as color.

### Animation
Use short, physically intuitive transitions under 240ms for navigation, tabs, and selected rows. Telemetry values may have a slow, subtle shimmer or pulse only in live-status contexts. Map and chart traces should draw in once on entry; avoid looping spectacle. Respect prefers-reduced-motion by removing non-essential pulses and entrance movement.

### Typography System
Use **Space Grotesk** for display headings and high-value section labels, with **IBM Plex Mono** for telemetry, coordinates, dataset names, and technical metadata. Headings are tight and sentence-cased; labels are uppercase with increased tracking; numbers use tabular alignment. Avoid Inter and avoid excessive bolding.

### Brand Essence
REENTRY-X is a mission-control workspace for engineers and analysts who need to inspect re-entry trajectories, fragmentation, footprint, and risk without losing the chain of evidence. Personality: **precise, composed, observant**.

### Brand Voice
Headlines are concise operational statements; CTAs are verbs that describe an analytical action; microcopy names the state and the source instead of overselling. Example lines: “Trace the event from interface to impact.” “Reduced-order demonstration — not a certified public-safety system.”

### Wordmark & Logo
The mark is a geometric descending arc interrupted by a small re-entry capsule notch, drawn as a bold orange line symbol with no text. The wordmark uses a custom-spaced uppercase REENTRY-X lockup with a narrow orange slash between the X and the baseline metadata.

### Signature Brand Color
**Re-entry orange — #F56A2A.** It is warm enough to feel like atmospheric heating, but earthy and industrial rather than neon. It owns the active state, breakup point, and the visual heartbeat of the product.
