# Design direction: governed AI reconciliation

AI can do data matching and analysis now handled in spreadsheets. In a controlled environment, the question is whether a reviewer can establish that it followed the organization's rules and independently reproduce the checks that matter. Control Anchor is the interface to the Triadic Brain for adopting those controls and inspecting the work.

**Example.** Give an AI worker an employee's trade order report and an independent broker execution report. The worker compares orders and fills rather than merely comparing totals. A separately assigned verifier checks the source joins and calculations. The audit layer evaluates the work against the exact control version adopted by the organization. A confirmed exception and a missing end-of-day reconciliation are distinct triggers for a separately authorized notification. The record distinguishes drafting, sending and delivery, and shows whether corrective work was timely and accurate.

Professionals can author controls in ordinary language or import a matrix. The design calls for AI to map the controls and propose evidence fields with source references for human review. Missing or unsupported requirements remain visible. The Brain records what it observes as work happens, including failures and disagreement, so an authorized auditor can inspect the originals, see the applied rule beside the result, and reperform the checks independently.

**Evidence boundary.** This is a design target, not a claim that all of these steps are shipped, independently qualified or sufficient for a regulatory or assurance conclusion. The public reviewer demo illustrates bounded checks on supplied inputs; it does not demonstrate live multi-model reconciliation or notification delivery.
