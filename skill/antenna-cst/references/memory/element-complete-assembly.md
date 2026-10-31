---
name: element-complete-assembly
description: "User expects the FULL device per the article (both radiators, all nodes) in one model/drawing, not the core block alone; check the article's node list before calling it done"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 0d8339a5-f683-4826-8340-7a4b2238ef28
  modified: 2026-10-28T20:41:23.230Z
---

When modelling a device from an article/patent, the user wants every node the source describes, assembled
end-to-end (28.10.2026: Ka transmit-array element — I first delivered only the Faraday rod, then the rod with
coil/yokes, then the chain without the receiving radiator; each time: «сделано не всё по статье», «там он имеет
2 излучателя»).

**Why:** the deliverable is the article's element as a whole; partial models look finished but aren't.

**How to apply:** before reporting, list the source's nodes (figures' position numbers) and tick each one; the
assembly drawing and the final model must contain all of them (for a transmit-array element: receiving radiator,
transitions, phase shifter with coil/yokes, polarizer, polarization isolation, aperture radiator, housing).
Model the element in its array cell (Floquet ports both sides) rather than as separate one-sided blocks.
Related: [[hfss-ferrite-pitfalls]], [[antenna-cst-user-rules]].
