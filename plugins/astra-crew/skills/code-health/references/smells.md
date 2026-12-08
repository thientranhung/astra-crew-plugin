# Smell catalogue for code-health

Each entry: what it is · how to confirm by reading (the lead only says where to look) · usual refactor. Names follow Fowler's *Refactoring* (2nd ed.) and common usage.

## Size and shape
- **God file / God object**: one file or type owns several unrelated jobs. *Confirm*: list the jobs it does; more than one reason to change = SRP violation. Check whether unrelated callers import it and whether its commits touch different features. *Refactor*: split along the reasons to change (Extract Class / Move Function), one job at a time, behind the existing interface first.
- **Long function**: *Confirm*: does it mix levels (I/O, parsing, business rule, formatting) or run several phases in sequence? A long but flat table or a config literal is usually fine, so dismiss it. *Refactor*: Extract Function per phase, Split Phase, Replace Temp with Query.
- **High cyclomatic / cognitive complexity**: *Confirm*: nested conditionals, flag arguments, type or status switches repeated in many places. *Refactor*: Guard clauses, Decompose Conditional, Replace Conditional with Polymorphism or a lookup table, separate validation from action.
- **Long parameter list** (7 or more): *Confirm*: do parameters travel together (data clump)? Are some only passed through? *Refactor*: Introduce Parameter Object, Preserve Whole Object, construct dependencies in one place.
- **Large React component**: state, fetching, derived data and rendering in one component. *Confirm*: count the useState/useEffect calls and fetch calls, and see whether separate sections share state. *Refactor*: extract a state hook or reducer per concern, a data-access hook, and presentational subcomponents.

## Coupling and cohesion
- **Low cohesion**: a module whose parts do not use each other. *Refactor*: split by the clusters that do.
- **Shotgun surgery / change coupling**: one change edits many files (see co-change pairs). *Confirm*: read 2–3 commits that touched the pair and check whether they repeat the same rule twice. *Refactor*: move the shared rule into one module.
- **Feature envy / inappropriate intimacy**: code that mostly reads another module's internals. *Refactor*: Move Function to the data's owner, narrow the interface.
- **Wide interface / interface pollution**: consumers depend on a big interface but use a sliver of it. *Refactor*: define narrow interfaces where they are consumed.
- **Shallow module**: interface nearly as complex as the implementation. *Confirm* with the deletion test (references/codebase-design.md). *Refactor*: merge into a deeper module.
- **Hand-written fake that re-implements real logic**: the fake duplicates business rules and drifts. *Refactor*: contract tests shared by real and fake, or test against a local real dependency.

## Duplication and dead code
- **Duplicated code / duplicated rule**: the same logic in two places, or the same rule in two languages (for example Go and SQL, or backend and frontend types). *Confirm*: diff the two copies and note where they already drift. *Refactor*: single source (shared function, generated types, one query).
- **Dead code / speculative generality**: code with no callers, unused parameters, "not implemented" stubs, flags always on. *Confirm*: rg for callers (watch for reflection and registration by name). *Refactor*: delete it, with a test proving nothing relied on it.

## Consistency
- **Two ways to do one job**: two HTTP clients, two error styles, two date libraries. *Refactor*: pick the one the standards doc names and migrate the rest.
- **Misleading names**: a name that says something different from what the code does. *Refactor*: rename to the GLOSSARY term.

## Also-noticed (one line each, not the focus)
- **Swallowed errors**: `_ = call()` on a call that returns an error, empty `if err != nil {}`, `catch {}`, log-and-continue on a write path.
- **Untested critical path**: complex code with no test that exercises its branches.
- **Security smell**: secrets in code, missing authorization check, string-built SQL. Refer the owner to `astra-crew:security` instead of going deep.
