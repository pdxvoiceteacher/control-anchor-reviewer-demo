# Triadic Brain testing update | December 4, 2026

We are building a Workbench where people can set rules for AI-assisted work,
see what evidence was used, and make the final decision themselves. This
update describes what we tested, what broke, and what still needs proof.

## What ran

The first workbook run exercised part of **27 of 37 worksheets** on a
development checkout. A worksheet groups related requirements; a test case
checks one behavior. **159 distinct cases passed and 3 failed** in the
baseline record. We wrote **16 new cases**, including checks that investigated
why the failures occurred. Those cases are not an additional pass count.
Ten worksheets had no execution evidence, and partial coverage is not
completion.

The tests ran the real decision and record-keeping code where applicable.
They used fictional inputs and substituted controlled responses for external
systems. For selected paths, we checked that a missing fact stayed unresolved,
that recorded outcomes could be inspected after restart, and that reopening
did not submit the work again. This was source testing, not a run of the full
installed product.

## What failed and what we changed

Three cases expected the software to cancel a specific queued job after its
worker configuration changed. Instead, the safety check stopped the worker
before it could select a job. Calling that a cancellation would have described
an action that never happened.

We updated the worker's diagnostic to distinguish **blocked before selecting
a job** from **a specific job was cancelled under valid authority**. We kept
the safety check in place. **Eleven focused checks passed** in the follow-up.
The blocked and authorized-cancellation checks showed no new model reservation.
We kept the original failures in the record. The follow-up is a separate run,
not a revision of the baseline score or a rerun of the entire workbook. We still
need to verify how the operator sees the refusal if the configuration mismatch
continues.

## How we decide what to test

1. Start with the documented behavior or the rule a user actually adopted.
   Decide the expected result before running the case.
2. Change one thing at a time when comparing outcomes: for example, change the
   observed date, change the rule, or remove the evidence.
3. Inspect both the result and its retained record. When an action should be
   blocked, check that it did not happen rather than relying on a message alone.
4. Keep offline tests, live model work, installed behavior, and real human
   acceptance separate. A pass in one is not proof of the others.

## What you can try, and what's next

The [public demo](SMALL_ORG_CONTROL_REVIEW.md#run-a-control-and-evidence-you-supply)
lets you change a fictional equipment return date or its rule, or leave the
evidence out. Check that the result changes appropriately and that the report
shows the inputs you supplied. This is a model-free exercise you can reproduce
here. The workbook numbers above refer to controlled development testing outside
this repository.

This round did not validate live model judgment, installed Windows behavior,
real human acceptance, or the completeness of the audit trail. It is not an
assurance or compliance opinion. A planned interface improvement is an optional
guided setup in the web Workbench, so users can work through a rule in plain
language, see how the software interpreted it, and review it before activation.
That wizard is not available in this demo.
