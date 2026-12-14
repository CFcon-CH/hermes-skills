---
name: grill
description: Stress-test a plan or decision until it is testable.
version: 1.0.0
author: CFcon (adapted from Kherep)
license: Apache-2.0
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Planning, Decisions, Requirements, Interview, Risk]
    related_skills: [domain-modeling, improve-codebase-architecture]
---

# Grill

Interview the user in focused rounds until the decision is testable. The result should expose assumptions, trade-offs, unresolved facts, and an observable acceptance criterion.

## When to use

Use when the user wants to stress-test a consequential plan, decision, design, proposal, or migration whose goal or constraints remain uncertain.

Skip this skill for a small lookup, obvious one-line edit, or mechanical rename.

## Privacy first

Before reading sources or dispatching work, classify whether the subject may contain secrets, credentials, personal data, customer material, or private infrastructure details. Keep protected content within an authorized local path. The interview itself must not copy protected payloads into an unapproved context.

## Work in rounds

Model the subject as a decision tree. Ask only questions whose prerequisites are settled. Group independent questions into one round, wait for answers, then recompute the open frontier.

Ask every round through the `clarify` tool, never as a list of questions in the chat text. One `clarify` call holds at most five independent questions; a larger round becomes several calls. If one answer would change another question, ask them in separate calls. Each question:

- stands on its own, because the user may see only the question form;
- offers two to four concrete alternatives in `choices`, not an open "what do you think", and never lists the options inside the question text;
- puts the recommended option first. Hermes marks the first choice `(Recommended)` itself, so do not add the label. Put the one-sentence reason in the recommended choice text.

Recommendations are required when there is enough evidence to make one. Clearly label uncertainty. Only when `clarify` is not available in the current context, fall back to this text format:

```text
Q1 - Short title
Question with concrete alternatives.
Recommendation: preferred option and one-sentence reason.
```

## Measure facts, ask for decisions

Resolve facts from current code, configuration, executable behavior, or primary documentation when access is allowed. Ask the user about priorities, acceptable trade-offs, authority, and intent. A fact that cannot be established remains `UNKNOWN`; do not turn it into a guess or ask the user to validate a claim the tools could measure.

## Done condition

Finish when these fields are concrete:

| Field | Complete when |
| --- | --- |
| Goal | one sentence in the user's terms |
| Observable outcome | a third party can verify it |
| Scope | included and excluded work are named |
| Constraints | time, cost, compatibility, and authority limits are clear |
| Privacy class | still valid after what was learned |
| Acceptance criterion | written before implementation begins |
| Open risks | accepted, mitigated, or marked unknown |

Record the result in the artifact or tracking system chosen by the user or project. No particular issue tracker, project key, language, or document format is required.
