# 11: Web demo — evidence panel, Next/Restart controls, and animations

**What to build:** The full presenter-facing polish layer: chat-bubble evidence per Moment, pacing controls, and motion that makes the demo feel like a real product.

**Blocked by:** 10 (server, state machine, SSE, React scaffold)

**Status:** done

- [ ] Chat-bubble evidence panel rendered alongside each Moment's cards. Displays each message in `evidence_messages` as a bubble with author name, timestamp, and full message text. The substring matching the `proof_quote` for that item is visually highlighted within the bubble text.
- [ ] "Next →" button (prominent, centre or bottom of screen) calls `POST /next`. "Restart" button (corner, visually subdued) calls `POST /restart`. Both buttons are disabled while a request is in flight.
- [ ] SSE `EventSource` reconnects automatically if the connection drops (exponential back-off or simple retry on `onerror`).
- [ ] Framer Motion `AnimatePresence`: Hawk cards slide in from below on first appearance when a new Moment introduces them.
- [ ] Status badge transitions (e.g. `unknown → confirmed`) use a Framer Motion cross-fade so the change is visible without being jarring.
- [ ] Evidence panel fades in alongside the card for each Moment.
- [ ] Overdue `last_checked` timestamp pulses red via a CSS keyframe animation (no JS timer needed).
- [ ] Lint error list displayed in the UI for Moment 1 (renders each string in `lint_errors` as a labelled error row beneath the card or in a panel).
