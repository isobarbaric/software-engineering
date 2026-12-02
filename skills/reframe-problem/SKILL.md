---
name: reframe-problem
description: Identify established technical vocabulary and related fields that clarify a software problem, then rewrite its statement using evidence from the user's artifacts. Use when the user asks what kind of problem they are solving, which concepts to research, or how to reframe an approach. Do not use for routine implementation, prose polishing, or choosing identifiers for an already understood concept.
---

# Reframe Problem

Help the user recognize existing bodies of knowledge that could change their
engineering decisions. A more technical description is useful only if it makes
the problem, constraints, or available solutions more precise.

## Ground the interpretation

Inspect the relevant original request, code, and design artifacts. Separate
observed behavior from intended behavior and assumptions; a prior summary is
not a substitute for available primary artifacts. If the artifacts are missing,
work from the supplied description and disclose that limit.

When multiple problem classes fit, give the leading interpretations and the
observable distinction that would select between them. Recommend the best
supported interpretation, or ask for the missing decisive evidence when no
interpretation is defensible. Do not make a disputed premise sound settled by
assigning it a technical name.

## Teach useful vocabulary

Prioritize terms by the engineering decisions they could change. For each term:

- Explain it plainly and connect it to a specific detail in the user's problem.
- Cite a real system, official document, or research paper demonstrating that
  meaning; open the source and verify the claim before citing it.
- Show a concrete investigation, requirement, or agent request the term enables.

Prefer a short, consequential set over a glossary quota. Distinguish established
terminology from your own analogy. If a source cannot be verified, omit the
citation and disclose the evidence gap; never imply verification succeeded.

Examine neighboring disciplines when they offer a useful model. Explain the
shared structure, the assumptions that fail to transfer, and which concepts
remain useful. Similar vocabulary alone is not evidence of similar guarantees.

## Return a sharper problem statement

Identify omitted constraints or failure modes that materially affect the
framing. Explain their consequences and label unresolved questions rather than
inventing requirements.

Rewrite the user's problem with the useful terms, preserving their goal,
constraints, and explicit non-goals. Keep proposed scope changes and unresolved
assumptions separate from the rewritten statement. Finish with the next question
or investigation that would most reduce uncertainty.

This helper produces analysis, not an implementation plan or code changes.
Leave planning to `engineer` when needed. Use `name-software-concepts` for a
subsequent naming decision about an established concept; do not turn vocabulary
discovery into an unsolicited rename or a mandatory workflow stage.

## Inspiration

Inspired by Cursor pstack's
[reframe skill](https://github.com/cursor/plugins/blob/main/pstack/skills/reframe/SKILL.md).
This version uses independent wording and defines a bounded helper for this
engineering stack.
