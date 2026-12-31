# Control Anchor: a proof of concept funders can try

**The problem:** An AI answer can sound right without showing what it used or who can act on it. Control Anchor separates the model's response, the software's control finding, and the human decision. A reviewer can look at the saved evidence instead of rerunning the model.

**What actually ran:** In the [verified Windows development run](BRAIN_DEVELOPMENT_PROGRESS_2026-12-18.md), one local model answered a fictional reconciliation request. An independent rule found the discrepancy, Sophia checked that the observations were tied to the evidence and returned HOLD, and a fresh Home process reopened the verified export without calling the model again. Review stayed pending. That was a source-running Workbench, not a public download or installed release.

**Current installed application milestone (December 25, 2026):** A separately attended Windows engineering installation reached installed graphical Home in read-only status mode, advancing the [scoped installer tracker](WINDOWS_INSTALLER_TRACKER.md) to five of seven checkpoints (I1–I5). That installed session did not run a live model job; the December 18 result above was a source-running development exercise.

**Separate installed Python milestone (December 31, 2026):** A maintained engineering package was installed in an isolated Python 3.12 environment on Linux and its actual command-line application processed a fictional supplied response. It detected a misbound source reference, retained the human decision as pending, refused finalization and regenerated the same report without changing the retained store. A separate controlled model-free source workflow completed selected Analyst advisory validation and current reviewer proof inspection while substantive Sophia review remained HOLD and human review stayed pending. Neither result establishes a native installed service, live model operation, human approval, or an audit assurance opinion. The exercises below remain the existing offline public reviewer demo, not that private engineering package or an installation procedure.

## Try it in three minutes

Use an existing Python 3.12 installation and start in the root of this repository. No packages, API keys, model or internet connection are needed after checkout. Use fictional inputs only.

1. **Challenge the finding.** The included fictional stock count lists 44 items; two shelves contain 24 and 19. Run the public control on the supplied rule and evidence, saving a local report:

   ```sh
   python -S -B approval_control_demo.py --plan fixtures/funding-demo/plan.json --context fixtures/funding-demo/context.json --output funder-review-1
   ```

   Open `funder-review-1/review.html` and `funder-review-1/result.json`. The control computes 43 and returns FAIL. The input bindings show which values it used. The rule finding does not make a human decision.

   For **PASS**, save a separate valid JSON copy as `stock-pass.json` in the repository root, outside the tracked fixtures. Change only `evidence.listed_total` from 44 to 43. The complete copy is:

   ```json
   {"source":{"shelf_a":24,"shelf_b":19},"evidence":{"listed_total":43}}
   ```

   Run:

   ```sh
   python -S -B approval_control_demo.py --plan fixtures/funding-demo/plan.json --context stock-pass.json --output funder-review-pass
   ```

   For **HOLD**, save another separate valid JSON copy as `stock-hold.json`. Keep `evidence.listed_total` at 43 and remove the `source.shelf_b` field entirely (do not set it to zero or null):

   ```json
   {"source":{"shelf_a":24},"evidence":{"listed_total":43}}
   ```

   Run:

   ```sh
   python -S -B approval_control_demo.py --plan fixtures/funding-demo/plan.json --context stock-hold.json --output funder-review-hold
   ```

   Open each new directory's `review.html` and `result.json`. Expect PASS and HOLD respectively. Reopen the first HTML report and confirm its finding still says FAIL. Keep the original tracked context unchanged; use new local copy and output names if these already exist.

2. **Check that retained evidence can be independently verified.** Run the separate public custody exercise in another fresh output directory:

   ```sh
   python -S -B demo.py --output funder-custody-1
   ```

   Open `funder-custody-1/summary.json` and `funder-custody-1/review.html`. The genuine fixture packages verify. The deliberately altered copy and the copy missing original evidence are rejected. This exercise uses a different fictional record and scripted review. It is not the same record as step 1 and does not invoke Home or a model. See [what to inspect](../README.md#what-to-inspect) for a separate verification command and the artifact paths.

All commands use the public reviewer demo as published. A rerun needs new output directory names so earlier records remain available. These exercises do not prove the truth of a source, authorize a transaction, or establish audit assurance.

## What funding would help prove next

[December 19 delivery update](BRAIN_DEVELOPMENT_PROGRESS_2026-12-19.md): Setup’s launch routes were verified and packaging inputs rebuilt. The [Windows installer tracker](WINDOWS_INSTALLER_TRACKER.md) records verified engine compilation, including the latest source-qualified successor. The first secure-staging launcher build failed its final checkout verification. The corrected full single-click wrapper subsequently compiled, linked, passed final checkout verification and artifact retention, and was independently inspected. The unsigned, owner-only candidate subsequently passed the actual native Setup start-and-cancel check on Windows with a fresh standard destination, secure staging and no installation. At that dated checkpoint, three of seven installer benchmarks had scoped proof; full installation qualification and public release remained pending. See the [live installer tracker](WINDOWS_INSTALLER_TRACKER.md) for the current verified count, evidence scope, and outstanding qualification steps.

The next scoped milestones are I6, completing a fresh fictional control task through installed live Work, and I7, independently verifying that the retained evidence reopens and recovery does not redispatch. Clean-OS installation and distribution qualification remain separate. These milestones are separate from the optional hosted ChatGPT connection and from multi-device operation.
