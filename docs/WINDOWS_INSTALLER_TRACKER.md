# Windows installer benchmark tracker

**Control Anchor: Powered by the Triadic Brain** · Updated December 22, 2026

**2 of 7 benchmarks passed: package verification and an actual Windows compile.** The exact application-only carrier and compiler instructions were assembled from verified source and runtime files, with no bundled model. A corrected application candidate passed focused Windows source qualification and a subsequent hosted Windows compiler run. Its real 64-bit Setup engine and full carrier were independently verified, including the downloaded and extracted files. An actual native launch then refused to prepare the package because its working folder allowed unrelated write access. That refusal was correct; secure automatic staging is being repaired. The candidate is not yet qualified for installation or distribution. Earlier tests from source, including the [live local-model workflow](BRAIN_DEVELOPMENT_PROGRESS_2026-12-18.md), do not establish that the installed product works.

| ID | Benchmark | What earns a pass | Status |
| --- | --- | --- | --- |
| I1 | Verify the package inputs | The build revision and generated Setup instructions agree on every file, destination, size, and checksum. | **Passed: package inputs and recipe verified; Windows qualification was source-only.** |
| I2 | Build the installer | The existing Windows compiler produces an executable. Verify it against the tested revision and the application files it needs. | **Passed: source-qualified candidate, compile-only.** Corrected source checks passed and the actual Windows compiler returned exit code zero for the successor. Its full carrier and independently verified 64-bit engine were rebuilt and reopened without changing their payload or implying installation authority. |
| I3 | Start Setup from the delivered bundle | Launch the actual bundle on clean Windows, reach its Setup screen, and confirm it waits for the user. Cancelling does not install anything. | **Pending: actual native launch refused before preparation.** File integrity passed; unsafe inherited write access triggered the protected-input guard. A protected staging repair is underway. No Setup window, elevation or installation occurred. A reviewed native staging and folder-selection implementation is prepared for compile-only qualification; it is not yet compiled. |
| I4 | Install on clean Windows | Complete Setup with normal Windows consent and verify installed files, access permissions, and the launch shortcut. | **Pending.** |
| I5 | Launch the installed Workbench | Use the shortcut to open Home from installed files, not a source checkout. No ChatGPT account, tunnel, or bundled model is needed to reach Home. | **Pending.** |
| I6 | Run a real job and verify its report | Use a fresh fictional control case through installed Home with a compatible live local model. Capture the reply, independently check a discrepancy, and verify the export records the actual settings, findings, and review state. | **Pending.** The source-running live demonstration is separate. |
| I7 | Reopen and recover | Close and reopen installed Home. Verify the same record and report return without another model call or implied approval; interrupted Setup must not report success. | **Pending.** |

## User-selected installation location

A controlled source change now supports an explicitly selected existing supported local base. The actual deciding path checks the folder, persistent access-control capability, protected ancestors, and a fresh installation identity before preparation, and checks them again before the Install action and at the creation boundary. A changed or unsafe destination is refused; the standard Windows location remains available. Existing folder permissions are not modified. The native folder chooser and protected staging still require actual Windows compilation and open-and-close qualification. This is not I3 or I4 proof.

## Direct-model carrier preparation

Controlled source preparation now authors a pinned builder plan, waits for the operator without a human-input deadline, and copies and independently reopens a separate direct-model carrier using the selected runtime and model-file identities. Finite and unlimited output settings were exercised with inert test inputs. A changed plan was refused; the original native-only Setup path remains separate. The new launcher routing was exercised with injected TLS and process observations; the maintained portable dependency reader separately passed its isolated import checks. This does not confer real Windows host qualification, compile an executable, install anything or start a model. This separate direct-model result does not change the installation status. The compiled app-only carrier reached its first attended native startup attempt. Secure staging must be repaired and requalified before the next clean Windows Setup check.

## How we track proof

The [standalone Brain integration tracker](BRAIN_INTEGRATION_TRACKER.md) covers source-first product proof. A prepared installer remains a separate milestone.

Each pass records the tested revision, the actual entry point, the observed result, and what remains untested. A passing compile does not count as an installation. A passing installation does not count as a working product until a new job runs, its report can be verified, and the saved result reopens without replay. After a failure, preserve the original result and record what changed before rerunning. User decisions do not time out or turn into default approvals.

**Separate track: optional ChatGPT connection.** The standalone installer does not depend on it. Its proposed guided setup must prove that an authorized fictional record can be read and that access is refused after permission is withdrawn. A connected tunnel by itself does not earn that pass.

The [public reviewer demo](FUNDING_DEMO.md) remains an offline proof of concept and does not distribute the Windows installer. See the [Windows development update](BRAIN_DEVELOPMENT_PROGRESS_2026-12-19.md) for prior evidence.
