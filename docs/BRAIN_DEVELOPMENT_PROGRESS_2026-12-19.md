# December 19, 2026: Windows delivery progress

**Control Anchor: Powered by the Triadic Brain** has a verified live, model-backed [workflow in the Windows development Workbench](BRAIN_DEVELOPMENT_PROGRESS_2026-12-18.md). The next step is to prove that a new user can install and reopen that Workbench. This update separates the Windows work already verified from the checks still ahead.

| Area | What was verified | What remains |
| --- | --- | --- |
| Setup and reopening | Two controlled Windows checks exercised the first-run preparation and reopen routes. The shipped Setup launcher then ran on Windows from a path containing spaces, with inert stand-ins for its two child steps. A fresh setup called preparation and then the graphical entry; reopening skipped preparation. Both routes returned the child’s actual status. | The test did not open the real Setup window, install the product, or change an existing installation. |
| Packaging | The app-only packaging inputs and installer source were regenerated with the corrected launcher. Every tracked file in the tested Windows source checkout matched its Git revision. The updated CI test selection was checked for stale source and changed inputs. | No hosted job qualified that revision, no executable was compiled, and no clean installation ran. |
| Local-model choice | Separate controlled Windows development checks inspected a selected local GGUF model file without requiring an Ollama server. A stale provider selection was refused, and a saved inspection preview could be recovered without activating the model. | Direct inference from that setup path was not tested. It is separate from the live local-model workflow already demonstrated. |
| Human review | In controlled Windows development, pending review survived without a decision or default action. Separate review fixtures checked that a delayed confirmation must still match the current record and reviewer before anything is submitted. | These were controlled checks, not a human approval or a test of the installed workflow. |

The public repository still runs the [offline reviewer demo](FUNDING_DEMO.md) with fictional inputs. It does not include the Windows application, installer, or a bundled model, and it makes no model calls. The hosted ChatGPT connection and multi-device operation remain separate, unverified milestones.

**Next milestone:** Build the Windows installer, verify it with its matching app files, and open, close, and reopen Workbench on a clean test system. Then run a new fictional control task and independently verify that the exported evidence reopens without sending the request again.

[Track the seven installer benchmarks](WINDOWS_INSTALLER_TRACKER.md).

[Return to the reviewer demo](../README.md)
