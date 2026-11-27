# ADR 0001 — SSE for demo state transport

**Date:** 2026-11-27  
**Status:** Accepted

## Context

The Hawk demo is a React + FastAPI web application where a presenter advances through 7 scripted Moments using a "Next →" button during a live video call. Each button press changes server-side state; the browser must reflect that change immediately.

Two realistic options:

| Option | Mechanism | Trade-off |
|---|---|---|
| Polling | Frontend requests current state every ~1 s | Simple to implement; visible lag between button press and UI update; wastes requests when nothing has changed |
| SSE | Server pushes a new event the instant state changes | Real-time feel; single persistent HTTP connection; no extra library on either side |

WebSockets were considered but ruled out: they require bidirectional communication, which this use case does not need. The browser never sends data over the transport — it only receives state updates.

## Decision

Use **Server-Sent Events (SSE)** via a FastAPI `StreamingResponse` endpoint. The React client opens one `EventSource` connection on mount and applies each pushed state snapshot directly to component state.

## Consequences

- FastAPI route for `/stream` must keep the connection open and yield JSON events on each `POST /next`.
- React client uses the browser-native `EventSource` API — no additional dependency.
- Restart (moment 1 again) closes and reopens the `EventSource`.
- A reviewer running the `pytest` integration test bypasses SSE entirely, calling `POST /next` and `GET /state` directly — no streaming required for CI.
