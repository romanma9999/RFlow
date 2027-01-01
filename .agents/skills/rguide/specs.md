# Requirements and repairs

## Decide whether a rule changes

Use the example “The rule rejects empty names but the form accepts them.”
Ask how this differs from “Also reject whitespace-only names.” The first
restores a rule. For the second, check whether the rule already covers
whitespace. Do not invent a requirement. Ask for one example from the learner.

## Find the authority

Consult the current project instructions, relevant index and settings using
the installed specification and library contracts. In pure mode look for
applicable existing rules. In managed mode check the selected provider and
approved source. Report uncertainty if the source is missing. Ask who owns
the decision. Never initialize a provider or change modes.

## Review the boundary

For a repair, propose a bounded `rcreate` message with a regression check.
For a changed requirement explain the separate `rfinalize --spec` review and
exact approval required before publication. Only for applicable managed work
describe how approved sources lead to `rplanspecs` and staged `rexecspecs`.
Ask what must be approved before implementation. Do not publish or stage.
