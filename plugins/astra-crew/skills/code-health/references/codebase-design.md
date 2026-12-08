# Deep-module vocabulary (distilled)

Distilled from Matt Pocock's `codebase-design` and `improve-codebase-architecture` skills (mattpocock/skills v1.3.2, MIT; notice in [LICENSE-mattpocock-skills.txt](LICENSE-mattpocock-skills.txt)). Rewritten for code-health; any errors are ours.

## Terms (use exactly; avoid "component", "service", "boundary")
- **Module**: anything with an interface and an implementation, at any scale: function, type, package, or a slice across tiers.
- **Interface**: everything a caller must know to use the module: signature plus invariants, ordering, error modes, config, performance.
- **Depth**: leverage at the interface. Deep = much behaviour behind a small interface. Shallow = interface nearly as complex as the implementation.
- **Seam**: the place where behaviour can change without editing there; where an interface lives.
- **Adapter**: a concrete thing that fills a seam (Postgres repo, in-memory fake).
- **Leverage**: what callers gain from depth. **Locality**: what maintainers gain: change and bugs concentrate in one place.

## Principles
- **Deletion test**: imagine deleting the module. If complexity disappears, it was a pass-through (shallow). If it reappears across N callers, it earns its keep.
- **The interface is the test surface**: if tests must reach past the interface, the module has the wrong shape.
- **One adapter = hypothetical seam, two adapters = real seam**: don't add a port for one implementation.
- **Depth is a property of the interface**: a deep module may be built from small internal parts. They just aren't exposed.

## Dependency categories (how a deepened module gets tested)
1. In-process (pure or in-memory): merge and test directly.
2. Local-substitutable (local Postgres, in-memory FS): test with the stand-in; the seam stays internal.
3. Remote but owned: port at the seam, in-memory adapter for tests, network adapter for production.
4. True external (Stripe and similar): injected port, mock adapter in tests.

Testing: replace, don't layer. Once tests at the deepened interface exist, delete the old tests on shallow parts.

## Scope by hot spots (YAGNI)
Deepening pays back through future change, so weight recently changed areas higher. code-health still reads cold giants, because a wrong design in rarely touched code is a finding too. Rank it lower and say it is cold.

## Design it twice (for architecture findings)
The first idea is rarely the best. For a chosen candidate give 2–3 **radically different** shapes, for example: minimal interface (1–3 entry points), optimised for the most common caller, ports and adapters. Compare them on depth, locality and seam placement, then recommend one.
