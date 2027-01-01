# Ten-minute practice

## Define · 2 minutes

Show “Improve error handling” beside `rcreate Improve error handling.`
Explain that the second asks for a draft, so the code stays untouched. Ask
which failure the learner wants to fix. Offer a timeout while saving a profile,
an invalid email, or a custom failure. Start a one-sentence objective using
their choice. Keep the same scenario through the remaining cards.

## Clarify · 2 minutes

Ask what the user should see and what must survive a failure. For a timeout,
compare “show an error” with `rclarify Keep my edits and show a Retry button.`
Ask whether retrying should be automatic. Reflect the answer back as a visible
outcome and a boundary. Clarification can be skipped when intent is settled.

## Refine · 2 minutes

Show `rrefine --no-auto`. Ask what test would catch a plausible mistake.
For a timeout, ask what happens if the user clicks Retry twice. Invite a
decision on duplicate requests. Show how their answer closes a gap.
Refinement checks the draft. It does not establish that the software works.

## Finalize · 2 minutes

Present a compact before and after. Use the original vague request, then
a practice prompt with the learner's objective, scope, expected behavior
and test. Mark undecided details as gaps and ask what still needs a choice.
Explain `rfinalize --no-exec --no-plan --no-save`. It keeps an ordinary final
prompt in chat even when personal automation is enabled. Never finalize a
practice example as live work.

## Preview · 2 minutes

Show `rplan --dry-run --no-exec` as an example after a successful finalization.
Simulate two possibilities. One bounded change with a known check may go direct.
A change spanning UI and server retries may need one coordinated plan.
Ask which better fits and why. Explain that a preview saves nothing and
proves no tests passed. End with one question about what would demonstrate
success. Offer `rguide task` to apply the method to their own work.
