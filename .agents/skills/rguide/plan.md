# Plan and verify a change

## Pick the route

Ask the learner to compare fixing one label, changing one API and its callers,
and updating independent modules with separate tests. Use the installed
planning contract to explain direct work, one cohesive plan and independent
batches. Ask what shared file or requirement could rule out a batch.

## Read a preview

Show `rplan --dry-run --no-exec` after a successful ordinary finalization.
Give a clearly hypothetical route, affected area and verification check.
Ask which assumption could change the route. Explain that `rexec` needs
an authorized finalized source and `rexecplan` needs a prepared plan.
Mention `rcreatebatch` and `rexecbatch` only for proven independent children.

## Judge the evidence

Ask whether passing a unit test proves that a workflow is accepted.
Contrast advisory `rreview` findings with an assigned independent `rverify`
verdict and the execution owner's acceptance decision. Check available
host capabilities before recommending independent work. Ask what evidence
is missing and offer a read-only status check. Never invent a verdict.
