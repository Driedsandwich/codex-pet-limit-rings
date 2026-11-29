# Release Checklist

Commands in the evidence sections record how each release was checked at the time. `tools/smoke-release-artifact.sh` now requires an explicit version and `EXPECTED_SHA256`; older entries that omit the digest are historical and no longer run as written.

## Published v1.0.18 Evidence

- Compatibility [PR #58](https://github.com/Driedsandwich/codex-pet-limit-rings/pull/58) merged at `234229a1ec8ef9e582abc99cc5b524cd6d790dc4` (tree `bbcda93a14d929f437c40fdb4c8c0355609c98c6`); tested head `659fd891bdc859b210bc97583de915ed2e3b5080`.
- [Source push CI](https://github.com/Driedsandwich/codex-pet-limit-rings/actions/runs/37952650572), [PR CI](https://github.com/Driedsandwich/codex-pet-limit-rings/actions/runs/37952656390), and [main CI](https://github.com/Driedsandwich/codex-pet-limit-rings/actions/runs/37952988268) passed on macOS 15 and 26.
- [v1.0.18 release](https://github.com/Driedsandwich/codex-pet-limit-rings/releases/tag/v1.0.18) was published at 2026-10-09 15:39:04 UTC (October 10 JST), release ID `408060426`, non-draft and non-prerelease. Annotated tag `b377193089f051f15aa7c3fc43c1510edba96ab8` targets the merge commit above.
- ZIP SHA-256: `cd449e6c9f701a59ceccd0601cad606f7d2c850de1ea6d57b00d1199ae022e8b`. Local package, GitHub asset digest, and public re-download agree. Version/build `1.0.18 / 27`, arm64, minimum macOS 15.0, ad-hoc signed and not notarized.
- Regression tests, independent static review, the full package gate, and fixed-SHA public artifact smoke verification passed.
- The installed app matches the package. Live diagnostics on ChatGPT 26.1007.21159 / CLI 0.162.0-alpha.17.2 reported ready app-server, current rate-limit and usage data, and a readable pet frame. The operator confirmed correct pet-relative ring placement. The previous installation was preserved for rollback.
- The new display-sized profile retains earlier profiles and requires current attached display, explicit pet visibility, saved position, and configured size evidence. Window metadata does not prove sprite visibility in every transient Quick Chat or orbit state. See [release notes](release-notes-v1.0.18.md).

```bash
EXPECTED_MIN_OS=15.0 \
EXPECTED_SHA256=cd449e6c9f701a59ceccd0601cad606f7d2c850de1ea6d57b00d1199ae022e8b \
  tools/smoke-release-artifact.sh 1.0.18
```

## Published v1.0.17 Evidence

- [PR #56](https://github.com/Driedsandwich/codex-pet-limit-rings/pull/56) merged at `0dd8c9e6ff69d8a7ea32188be6b04e366e069ac6` (tree `e2af20ada1bc9a9ef5fd5a7ead528961b113dde8`); its tested head was `921ece9a36fc41551b4040395ca9db8af482060e`.
- [Source push CI](https://github.com/Driedsandwich/codex-pet-limit-rings/actions/runs/37752069191) and [main CI](https://github.com/Driedsandwich/codex-pet-limit-rings/actions/runs/37752659102) succeeded on macOS 15 and 26.
- [v1.0.17 release](https://github.com/Driedsandwich/codex-pet-limit-rings/releases/tag/v1.0.17) was published on 2026-10-08 at 08:55:01 UTC (release ID `406621833`) and was latest at publication, non-draft, and non-prerelease. Annotated tag `033243dbe3bb45eff51706e4cc9b091ecde4cad7` targets the merge commit above.
- ZIP SHA-256: `b1631c363510028524b9196c33213b2839c62d366dedea9b41d8c9744ff20f31`. Version/build `1.0.17 / 26`, arm64, minimum macOS 15.0, ad-hoc signed and not notarized.
- Regression tests, independent review, and the full package gate passed. The public ZIP was downloaded again and passed the fixed-SHA artifact smoke test.
- The actual Swift anonymous transport successfully fetched and validated public v1.0.16 metadata and distribution assets when that release was latest. Periodic scheduling has offline test coverage, not a full day of wall-clock observation.
- The existing local v1.0.16 installation was not replaced. No v1.0.17 installation, new live-account diagnostic, or visual confirmation is claimed.

```bash
EXPECTED_MIN_OS=15.0 \
EXPECTED_SHA256=b1631c363510028524b9196c33213b2839c62d366dedea9b41d8c9744ff20f31 \
  tools/smoke-release-artifact.sh 1.0.17
```

## Source And Scope

- Confirm the branch is based on the intended upstream commit.
- Confirm [downstream-scope.md](downstream-scope.md) names the same upstream baseline and feature boundary.
- Review `git diff` and the commit list for unrelated files or generated artifacts.
- Keep upstream compatibility fixes separate from downstream-only features.
- Preserve `LICENSE` and upstream attribution.

## Automated Gate

Run:

```bash
tools/verify-release.sh
```

The gate must pass shell syntax, plist validation, regression tests, Swift compilation, preview rendering, credential-path checks, secret-like material checks, MIT license presence, and version consistency.

Build the release package and checksum:

```bash
tools/package-release.sh
```

Inspect the generated ZIP and `.sha256` file under ignored `dist/`. The published v1.0.18 package is ad-hoc signed and not notarized. Confirm the packaged binary and `LSMinimumSystemVersion` both report macOS `15.0`, confirm English and Japanese localization resources are present, and confirm the re-extracted binary contains no local build-machine path.

The packaging command verifies its checksum before returning. Automated previews and diagnostics use `tools/fixture-codex-app-server.py` with isolated state and assert the fixture version and ready response; they do not access the real account. The Runtime Gate below separately checks the live installed app. To repeat the checksum check manually, run it from `dist/` so the relative archive name resolves:

```bash
(cd dist && shasum -a 256 -c CodexPetLimitRings-v1.0.18-macos-arm64.zip.sha256)
```

## Runtime Gate

After installing the published release, verify:

```bash
pgrep -fl CodexPetLimitRings
launchctl print "gui/$(id -u)/com.codex-pet.limit-rings" >/dev/null
"$HOME/Applications/CodexPetLimitRings.app/Contents/MacOS/CodexPetLimitRings" --diagnose
```

Confirm the menu-bar source is `App Server`, `Cached`, or `Local`, full limit details are read-only, Daily Usage shows a graph or explicit empty/unsupported state, notifications are off by default, the ring remains centered on the pet, and the error log is empty.

## Publication Gate

- Review the exact commit SHA and tag name.
- Review repository visibility, remote destination, and release notes.
- Confirm no local paths, logs, state files, screenshots with private content, or `tmp/` artifacts are included.
- Create the fork, push, upstream PR, and downstream release as separate operations.
- Record the fork URL, commit/tag, CI result, PR URL/status, and known limitations.
- After publication and a fixed-SHA download check, update the latest-release CI pin and current download instructions without changing historical evidence.

### Published v1.0.16 Evidence

- [PR #54](https://github.com/Driedsandwich/codex-pet-limit-rings/pull/54) merged at `75a81ac4467dc16b3f4b55e9e3654622b49fcd66` (tree `f35dc26370f0624f3d1e2ee72ea8fa7767412348`); its tested head was `b378056f2975b5b00304d74eca16c7a0fd106fd8`.
- [PR CI](https://github.com/Driedsandwich/codex-pet-limit-rings/actions/runs/37745709429) and [main CI](https://github.com/Driedsandwich/codex-pet-limit-rings/actions/runs/37745944630) succeeded on macOS 15 and 26.
- [v1.0.16 release](https://github.com/Driedsandwich/codex-pet-limit-rings/releases/tag/v1.0.16) was published on 2026-10-08 at 08:23:40 UTC (release ID `406594246`) and was latest at publication. Annotated tag `a1cb0477f970ba8327676e283d57ac8bffba565e` targets the merge commit above.
- ZIP SHA-256: `0518630feb3b8604814df288bb62324075c1b048afff88a10358627a5441fae5`. Version/build `1.0.16 / 25`, arm64, minimum macOS 15.0, ad-hoc signed and not notarized.
- The public ZIP was downloaded again and passed the fixed-SHA artifact smoke test. Publication reused the previously verified package without rebuilding or reinstalling it.
- Every installed bundle file matched the package. Separate live diagnostics reported a ready app-server, current rate-limit and usage data, and a readable pet frame on Codex 26.1002.52244 / CLI 0.162.0-alpha.2. The operator confirmed visible rings.

```bash
EXPECTED_MIN_OS=15.0 \
EXPECTED_SHA256=0518630feb3b8604814df288bb62324075c1b048afff88a10358627a5441fae5 \
  tools/smoke-release-artifact.sh 1.0.16
```

### Published v1.0.15 Evidence

- [PR #52](https://github.com/Driedsandwich/codex-pet-limit-rings/pull/52) merged at `d8ec339acb458d39d5cc3263044bf597db85947d` (tree `559a8aa53c27d471f1a956432183131643e441cc`); its head was `21c1e0298e9804f1933e2ce7112d7a11bb5c738c`.
- [PR CI](https://github.com/Driedsandwich/codex-pet-limit-rings/actions/runs/36324135834) and [main CI](https://github.com/Driedsandwich/codex-pet-limit-rings/actions/runs/36324300943) succeeded on macOS 15 and 26.
- [v1.0.15 release](https://github.com/Driedsandwich/codex-pet-limit-rings/releases/tag/v1.0.15) was published on 2026-09-27 at 14:04:21 UTC (release ID `397672145`); it was latest at publication, non-draft, and non-prerelease. Annotated tag `8fd40c324ffba7112596268656bbdd9a71a6cb27` targets the merge commit above.
- ZIP SHA-256: `1f9ea91cb9602e5d6710db0011b3ff0240cab0027b3c1d47fca3101602eca1aa`; the GitHub asset digest matched. Version/build `1.0.15 / 24`, arm64, minimum macOS 15.0, ad-hoc signed and not notarized.
- The published ZIP was downloaded again and passed the fixed-SHA artifact smoke test. The installed bundle matched the candidate; earlier live diagnostics reported ready app-server and readable pet frame, and the user confirmed visible rings.

```bash
EXPECTED_MIN_OS=15.0 \
EXPECTED_SHA256=1f9ea91cb9602e5d6710db0011b3ff0240cab0027b3c1d47fca3101602eca1aa \
  tools/smoke-release-artifact.sh 1.0.15
```

### Published v1.0.14 Evidence

- Release target: `c53255e47155930b8ebc83f97aa836a9d1b5ebf1`; tree equals the tested PR head.
- [PR #50](https://github.com/Driedsandwich/codex-pet-limit-rings/pull/50) merged; [main CI](https://github.com/Driedsandwich/codex-pet-limit-rings/actions/runs/35799230479) passed on macOS 15 and 26.
- Release: [v1.0.14](https://github.com/Driedsandwich/codex-pet-limit-rings/releases/tag/v1.0.14).
- ZIP SHA-256: `7e4ebe4b43fd9b73ea7668fa5394136736db58b30c95ed633aac09f6bf66bb47`.
- Version/build: `1.0.14 / 23`; arm64, minimum macOS 15.0, ad-hoc signed and not notarized.
- The installed bundle matched the tested package; the separate live diagnostic reported ready app-server and a readable pet frame, with notifications off.
- Fixed-SHA re-download and all artifact gates passed, with synthetic account data for preview/diagnostics. A re-signed ZIP with only its plist minimum OS changed was correctly rejected.

```bash
EXPECTED_MIN_OS=15.0 \
EXPECTED_SHA256=7e4ebe4b43fd9b73ea7668fa5394136736db58b30c95ed633aac09f6bf66bb47 \
  tools/smoke-release-artifact.sh 1.0.14
```

### Published v1.0.13 Evidence

- Release commit and target: `acf93391a925999e28df7888ece97e65fc26e92a`.
- Tag and Release: [`v1.0.13`](https://github.com/Driedsandwich/codex-pet-limit-rings/releases/tag/v1.0.13).
- Release ZIP SHA-256: `dd0ef8c31df8af0c5e3dbc2b5fcf614cfc4942f8191aec3f164eabbbc8c76a78`.
- Packaged architecture: Apple silicon `arm64`.
- Packaged minimum OS: macOS `15.0` in both `LSMinimumSystemVersion` and the Mach-O build command.
- Signing status: ad-hoc signed and not notarized.
- Merge-commit CI passed on macOS 15 and macOS 26 (`https://github.com/Driedsandwich/codex-pet-limit-rings/actions/runs/33234562005`).
- The installed and published binaries matched, and the live 163-by-163 ring panel center matched the configured 80-by-86.667 pet canvas center within macOS window-coordinate rounding.
- The published artifact smoke test passed checksum, archive allowlisting, local-path sanitization, signature, architecture, version, deployment-target, English/Japanese resources, preview execution, and privacy-safe diagnostic checks:

```bash
EXPECTED_MIN_OS=15.0 \
EXPECTED_SHA256=dd0ef8c31df8af0c5e3dbc2b5fcf614cfc4942f8191aec3f164eabbbc8c76a78 \
  tools/smoke-release-artifact.sh 1.0.13
```

### Published v1.0.12 Evidence

- Release commit and target: `08754b592841bf0bfccd885fb688e8deec4342e9`.
- Tag and Release: [`v1.0.12`](https://github.com/Driedsandwich/codex-pet-limit-rings/releases/tag/v1.0.12).
- Release ZIP SHA-256: `bd5d5142887fd9d475a0b0f6a5d66be9c36c5f666b69239f42e56ade29880392`.
- Packaged architecture: Apple silicon `arm64`.
- Packaged minimum OS: macOS `15.0` in both `LSMinimumSystemVersion` and the Mach-O build command.
- Signing status: ad-hoc signed and not notarized.
- Merge-commit CI passed on macOS 15 and macOS 26 (`https://github.com/Driedsandwich/codex-pet-limit-rings/actions/runs/33230792378`).
- The published artifact smoke test passed checksum, archive allowlisting, local-path sanitization, signature, architecture, version, deployment-target, English/Japanese resources, preview execution, and privacy-safe diagnostic checks:

```bash
EXPECTED_MIN_OS=15.0 \
EXPECTED_SHA256=bd5d5142887fd9d475a0b0f6a5d66be9c36c5f666b69239f42e56ade29880392 \
  tools/smoke-release-artifact.sh 1.0.12
```

### Published v1.0.11 Evidence

- Release commit and target: `7df5bba91e1f1c5805da463164edc71aa995c7b4`.
- Tag and Release: [`v1.0.11`](https://github.com/Driedsandwich/codex-pet-limit-rings/releases/tag/v1.0.11).
- Release ZIP SHA-256: `7bb566878c8fa4e841ea504b4d09d5bdd551faeb7809a2ca68042706a161d439`.
- Packaged architecture: Apple silicon `arm64`.
- Packaged minimum OS: macOS `15.0` in both `LSMinimumSystemVersion` and the Mach-O build command.
- Signing status: ad-hoc signed and not notarized.
- Merge-commit CI passed on macOS 15 and macOS 26 (`https://github.com/Driedsandwich/codex-pet-limit-rings/actions/runs/30689482025`).
- Unit tests covered normal and contracted pet voice controls, strict redacted-name fallback, normalized interaction targets, circular mouse-through rings, drag mismatch, lifecycle visibility, size tracking, and multi-display positioning; live observation confirmed both normal and contracted control geometry and button access.
- The published artifact smoke test passed checksum, archive allowlisting, local-path sanitization, signature, architecture, version, deployment-target, English/Japanese resources, preview-execution, and privacy-safe diagnostic checks:

```bash
EXPECTED_MIN_OS=15.0 \
EXPECTED_SHA256=7bb566878c8fa4e841ea504b4d09d5bdd551faeb7809a2ca68042706a161d439 \
  tools/smoke-release-artifact.sh 1.0.11
```

### Published v1.0.10 Evidence

- Release commit and target: `6a95bf462acd4c8acb0cf26d5b2dad273e0a4439`.
- Tag and Release: [`v1.0.10`](https://github.com/Driedsandwich/codex-pet-limit-rings/releases/tag/v1.0.10).
- Release ZIP SHA-256: `ad4c87912b085695eeda10bba6e911b235e1077d11059d6002fb6d1838a0d3df`.
- Packaged architecture: Apple silicon `arm64`.
- Packaged minimum OS: macOS `15.0` in both `LSMinimumSystemVersion` and the Mach-O build command.
- Signing status: ad-hoc signed and not notarized.
- Merge-commit CI passed on macOS 15 and macOS 26 (`https://github.com/Driedsandwich/codex-pet-limit-rings/actions/runs/30369168881`).
- A 926-second installed-candidate soak retained pet alignment, completed manual refresh, recovered from a forced app-server reconnect, exercised the 120-second watchdog, and ended with current rate-limit and usage data while notifications remained off.
- The published artifact smoke test passed checksum, archive allowlisting, local-path sanitization, signature, architecture, version, deployment-target, English/Japanese resources, preview-execution, and privacy-safe diagnostic checks:

```bash
EXPECTED_MIN_OS=15.0 \
EXPECTED_SHA256=ad4c87912b085695eeda10bba6e911b235e1077d11059d6002fb6d1838a0d3df \
  tools/smoke-release-artifact.sh 1.0.10
```

### Published v1.0.9 Evidence

- Release commit and target: `a69411f78cfefa77d0ed955524fbb829dbbe3f5f`.
- Tag and Release: [`v1.0.9`](https://github.com/Driedsandwich/codex-pet-limit-rings/releases/tag/v1.0.9).
- Release ZIP SHA-256: `e085c5ee47e9a8ebafbc8cb6d2788d673b26c85ab1b520792bbe5da8b42aa273`.
- Packaged architecture: Apple silicon `arm64`.
- Packaged minimum OS: macOS `15.0` in both `LSMinimumSystemVersion` and the Mach-O build command.
- Signing status: ad-hoc signed and not notarized.
- Merge-commit CI passed on macOS 15 and macOS 26 (`https://github.com/Driedsandwich/codex-pet-limit-rings/actions/runs/29894494890`).
- Installed-candidate checks covered healthy manual refresh, forced child-process recovery, an overdue watchdog reconnect, notifications off, and privacy-safe diagnostics; unit tests separately cover initialization-stall recovery.
- The published artifact smoke test passed checksum, local-path sanitization, signature, architecture, version, deployment-target, English/Japanese resources, preview-execution, and privacy-safe diagnostic checks:

```bash
EXPECTED_MIN_OS=15.0 \
EXPECTED_SHA256=e085c5ee47e9a8ebafbc8cb6d2788d673b26c85ab1b520792bbe5da8b42aa273 \
  tools/smoke-release-artifact.sh 1.0.9
```

### Published v1.0.8 Evidence

- Release commit and target: `cf40d0f6d608ced1da1ca3279d7d5751643b856d`.
- Tag and Release: [`v1.0.8`](https://github.com/Driedsandwich/codex-pet-limit-rings/releases/tag/v1.0.8).
- Release ZIP SHA-256: `aa22968d32f82884c45098210e343c6c2ad13aeabdee8b4ff5f3e542894ddd31`.
- Packaged architecture: Apple silicon `arm64`.
- Packaged minimum OS: macOS `15.0` in both `LSMinimumSystemVersion` and the Mach-O build command.
- Signing status: ad-hoc signed and not notarized.
- Merge-commit CI passed on macOS 15 and macOS 26 (`https://github.com/Driedsandwich/codex-pet-limit-rings/actions/runs/29623842615`).
- Installed-candidate checks covered in-place ChatGPT application replacement and relaunch recovery, ring alignment, notifications off, and privacy-safe diagnostics.
- The published artifact smoke test passed checksum, local-path sanitization, signature, architecture, version, deployment-target, English/Japanese resources, preview-execution, and privacy-safe diagnostic checks:

```bash
EXPECTED_MIN_OS=15.0 tools/smoke-release-artifact.sh 1.0.8
```

### Published v1.0.7 Evidence

- Release commit and target: `96f16fc75c17426c5a752eafa2647ddfed21477c`.
- Tag and Release: [`v1.0.7`](https://github.com/Driedsandwich/codex-pet-limit-rings/releases/tag/v1.0.7).
- Release ZIP SHA-256: `5ea1d303b438c8243bec68f22d475a072085e1c08d7b7548421e04b186a78c0e`.
- Packaged architecture: Apple silicon `arm64`.
- Packaged minimum OS: macOS `15.0` in both `LSMinimumSystemVersion` and the Mach-O build command.
- Signing status: ad-hoc signed and not notarized.
- Merge-commit CI passed on macOS 15 and macOS 26 (`https://github.com/Driedsandwich/codex-pet-limit-rings/actions/runs/29591638335`).
- Installed-candidate checks covered the full pet-size slider range, including a 319-by-319 ring panel at the maximum setting, plus ring alignment, notifications off, and privacy-safe diagnostics.
- The published artifact smoke test passed checksum, local-path sanitization, signature, architecture, version, deployment-target, English/Japanese resources, preview-execution, and privacy-safe diagnostic checks:

```bash
EXPECTED_MIN_OS=15.0 tools/smoke-release-artifact.sh 1.0.7
```

### Published v1.0.6 Evidence

- Release commit and target: `5ada6aaf67caa6198908f6a062eca766a2503a61`.
- Tag and Release: [`v1.0.6`](https://github.com/Driedsandwich/codex-pet-limit-rings/releases/tag/v1.0.6).
- Release ZIP SHA-256: `e2d82096c47795ec33b557d6260ed37f4353cd39b210740ee79a7730a8292e3b`.
- Packaged architecture: Apple silicon `arm64`.
- Packaged minimum OS: macOS `15.0` in both `LSMinimumSystemVersion` and the Mach-O build command.
- Signing status: ad-hoc signed and not notarized.
- Merge-commit CI passed on macOS 15 and macOS 26 (`https://github.com/Driedsandwich/codex-pet-limit-rings/actions/runs/29559887038`).
- Installed-candidate checks covered current ChatGPT pet-surface recovery, official-process binding, ring alignment, notifications off, and privacy-safe diagnostics.
- The published artifact smoke test passed checksum, local-path sanitization, signature, architecture, version, deployment-target, English/Japanese resources, preview-execution, and privacy-safe diagnostic checks:

```bash
EXPECTED_MIN_OS=15.0 tools/smoke-release-artifact.sh 1.0.6
```

### Published v1.0.5 Evidence

- Release commit and target: `84e8daab1fae9182708067c348d94d8d877cb985`.
- Tag and Release: [`v1.0.5`](https://github.com/Driedsandwich/codex-pet-limit-rings/releases/tag/v1.0.5).
- Release ZIP SHA-256: `eaaa32c870542990429fe2586224c225795f87ebd9ab39259ba8c4c60740e7bb`.
- Packaged architecture: Apple silicon `arm64`.
- Packaged minimum OS: macOS `15.0` in both `LSMinimumSystemVersion` and the Mach-O build command.
- Signing status: ad-hoc signed and not notarized.
- Merge-commit CI passed on macOS 15 and macOS 26 (`https://github.com/Driedsandwich/codex-pet-limit-rings/actions/runs/29374761072`).
- Installed-candidate checks covered the persistent watchdog, a scheduled full sync after more than 120 seconds, reconnect recovery, alignment, notifications off, and privacy-safe diagnostics.
- The published artifact smoke test passed checksum, local-path sanitization, signature, architecture, version, deployment-target, English/Japanese resources, preview-execution, and privacy-safe diagnostic checks:

```bash
EXPECTED_MIN_OS=15.0 tools/smoke-release-artifact.sh 1.0.5
```

### Published v1.0.4 Evidence

- Release commit and target: `f4e60ef0e3aa099f64846eca0c45e9deb5322c28`.
- Tag and Release: [`v1.0.4`](https://github.com/Driedsandwich/codex-pet-limit-rings/releases/tag/v1.0.4).
- Release ZIP SHA-256: `e7bbe9ea1e9687c4bf3163f4841ae70bd37ae5561f972c28c957f19fb6c05598`.
- Packaged architecture: Apple silicon `arm64`.
- Packaged minimum OS: macOS `15.0` in both `LSMinimumSystemVersion` and the Mach-O build command.
- Signing status: ad-hoc signed and not notarized.
- Merge-commit CI passed on macOS 15 and macOS 26 (`https://github.com/Driedsandwich/codex-pet-limit-rings/actions/runs/29214710222`).
- Installed-candidate checks covered live pet disappearance and restoration, alignment, notifications off, and privacy-safe diagnostics.
- The published artifact smoke test passed checksum, signature, architecture, version, deployment-target, English/Japanese resources, preview-execution, and privacy-safe diagnostic checks:

```bash
EXPECTED_MIN_OS=15.0 tools/smoke-release-artifact.sh 1.0.4
```

- A separate public-asset re-download scan confirmed that the ZIP-contained binary has no local build-machine path; the release verifier independently checks both its direct binary and a re-extracted packaged app binary.

### Published v1.0.3 Evidence

- Release commit and target: `a7293a5490ce84a982bf047af4454d926c9c27db`.
- Tag and Release: [`v1.0.3`](https://github.com/Driedsandwich/codex-pet-limit-rings/releases/tag/v1.0.3).
- Release ZIP SHA-256: `9a11a29a2828dff36f1e033236b75c4a9c7940319b3ff10aa11e42a0c72ebd6c`.
- Packaged architecture: Apple silicon `arm64`.
- Packaged minimum OS: macOS `15.0` in both `LSMinimumSystemVersion` and the Mach-O build command.
- Signing status: ad-hoc signed and not notarized.
- Merge-commit CI passed on macOS 15 and macOS 26 (`https://github.com/Driedsandwich/codex-pet-limit-rings/actions/runs/29204238395`).
- A privacy-safe live read and packaged diagnostics confirmed the short window absent and weekly window present.
- The published artifact smoke test passed checksum, signature, architecture, version, deployment-target, English/Japanese resources, preview-execution, and privacy-safe diagnostic checks:

```bash
EXPECTED_MIN_OS=15.0 tools/smoke-release-artifact.sh 1.0.3
```

### Published v1.0.2 Evidence

- Release commit and target: `d88eabb77b7265928c74b9d51b69e5739bb632a8`.
- Tag and Release: [`v1.0.2`](https://github.com/Driedsandwich/codex-pet-limit-rings/releases/tag/v1.0.2).
- Release ZIP SHA-256: `46b0b8eda6ce48fbb46192f321edab4580571cd309f2ec09769482e942238e93`.
- Packaged architecture: Apple silicon `arm64`.
- Packaged minimum OS: macOS `15.0` in both `LSMinimumSystemVersion` and the Mach-O build command.
- Signing status: ad-hoc signed and not notarized.
- Merge-commit CI passed on macOS 15 and macOS 26 (`https://github.com/Driedsandwich/codex-pet-limit-rings/actions/runs/29184418110`).
- The published artifact smoke test passed checksum, signature, architecture, version, deployment-target, English/Japanese resources, preview-execution, and privacy-safe diagnostic checks:

```bash
EXPECTED_MIN_OS=15.0 tools/smoke-release-artifact.sh 1.0.2
```

### Published v1.0.1 Evidence

- Release commit and target: `586dfc6fa74cf8f5d0fcc4149011e2f5664f08d4`.
- Tag and Release: [`v1.0.1`](https://github.com/Driedsandwich/codex-pet-limit-rings/releases/tag/v1.0.1).
- Release ZIP SHA-256: `d450b7e9d64f001663e4ef82af3f2517bb434918676c6531337f937a12be9705`.
- Packaged architecture: Apple silicon `arm64`.
- Packaged minimum OS: macOS `15.0` in both `LSMinimumSystemVersion` and the Mach-O build command.
- Signing status: ad-hoc signed and not notarized.
- Merge-commit CI passed on macOS 15 and macOS 26 (`https://github.com/Driedsandwich/codex-pet-limit-rings/actions/runs/29140056357`).
- The published artifact smoke test passed checksum, signature, architecture, version, deployment-target, English/Japanese resources, preview-execution, and privacy-safe diagnostic checks:

```bash
EXPECTED_MIN_OS=15.0 tools/smoke-release-artifact.sh 1.0.1
```

### Published v1.0.0 Evidence

- Release commit and target: `84f4f4273a671f05ae0d0908b58d6e0cb8c2cd15`.
- Tag and Release: [`v1.0.0`](https://github.com/Driedsandwich/codex-pet-limit-rings/releases/tag/v1.0.0).
- Release ZIP SHA-256: `21d1eb306b3b3211c1911636e6cf3544bf94064af160b6f061949595b369229a`.
- Packaged architecture: Apple silicon `arm64`.
- Packaged minimum OS: macOS `15.0` in both `LSMinimumSystemVersion` and the Mach-O build command.
- Signing status: ad-hoc signed and not notarized.
- Merge-commit CI passed on macOS 15 and macOS 26 (`https://github.com/Driedsandwich/codex-pet-limit-rings/actions/runs/29135867267`).
- The published artifact smoke test passed checksum, signature, architecture, version, deployment-target, English/Japanese resources, preview-execution, and privacy-safe diagnostic checks:

```bash
EXPECTED_MIN_OS=15.0 tools/smoke-release-artifact.sh 1.0.0
```

### Published v0.9.0 Evidence

- Release commit and target: `8d3a6e7fcbe59a39ff65a43282a7ebfc1ae2c532`.
- Tag and Release: [`v0.9.0`](https://github.com/Driedsandwich/codex-pet-limit-rings/releases/tag/v0.9.0).
- Release ZIP SHA-256: `6226d5b1fce48c00267fd783ec58fabe7c5ae6a705a09fae00e24ec48611167a`.
- Packaged architecture: Apple silicon `arm64`.
- Packaged minimum OS: macOS `15.0` in both `LSMinimumSystemVersion` and the Mach-O build command.
- Signing status: ad-hoc signed and not notarized.
- Merge-commit CI passed on macOS 15 and macOS 26 (`https://github.com/Driedsandwich/codex-pet-limit-rings/actions/runs/29132575449`).
- The published artifact smoke test passed checksum, signature, architecture, version, deployment-target, preview-execution, and privacy-safe diagnostic checks:

```bash
EXPECTED_MIN_OS=15.0 tools/smoke-release-artifact.sh 0.9.0
```

### Published v0.8.0 Evidence

- Release commit and target: `660dc7bf43470d62829779216f76dc29ed7d8f4f`.
- Tag and Release: [`v0.8.0`](https://github.com/Driedsandwich/codex-pet-limit-rings/releases/tag/v0.8.0).
- Release ZIP SHA-256: `5020ba77564f0792414b3bd1c59e452d0431eb92cf3ef6ede0f70a417c473358`.
- Packaged architecture: Apple silicon `arm64`.
- Packaged minimum OS: macOS `15.0` in both `LSMinimumSystemVersion` and the Mach-O build command.
- Signing status: ad-hoc signed and not notarized.
- Merge-commit CI passed on macOS 15 and macOS 26 (`https://github.com/Driedsandwich/codex-pet-limit-rings/actions/runs/29128292859`).
- The published artifact smoke test passed checksum, signature, architecture, version, deployment-target, preview-execution, and privacy-safe diagnostic checks:

```bash
EXPECTED_MIN_OS=15.0 tools/smoke-release-artifact.sh 0.8.0
```

### Published v0.7.0 Evidence

- Release commit and target: `4929225a494e3f9f83ad138a54a9c663111cefea`.
- Tag and Release: [`v0.7.0`](https://github.com/Driedsandwich/codex-pet-limit-rings/releases/tag/v0.7.0).
- Release ZIP SHA-256: `70d56a43ea95b6dbc4b594d0d0695c2f6eb874e145aabd0496341bc60fd606cf`.
- Packaged architecture: Apple silicon `arm64`.
- Packaged minimum OS: macOS `15.0` in both `LSMinimumSystemVersion` and the Mach-O build command.
- Signing status: ad-hoc signed and not notarized.
- Merge-commit CI passed on macOS 15 and macOS 26 (`https://github.com/Driedsandwich/codex-pet-limit-rings/actions/runs/29122478649`).
- The published artifact smoke test passed checksum, signature, architecture, version, deployment-target, preview-execution, and privacy-safe diagnostic checks:

```bash
EXPECTED_MIN_OS=15.0 tools/smoke-release-artifact.sh 0.7.0
```

### Published v0.6.0 Evidence

- Release commit: `e479011e7dd18da64d59f5e3417f68b4d4405ce7`.
- Tag and Release: [`v0.6.0`](https://github.com/Driedsandwich/codex-pet-limit-rings/releases/tag/v0.6.0).
- Release ZIP SHA-256: `3230a6e83a02703bdc51f24737c5275d83baebd971abf84b7bde42ebf54764d1`.
- Packaged architecture: Apple silicon `arm64`.
- Packaged minimum OS: macOS `15.0` in both `LSMinimumSystemVersion` and the Mach-O build command.
- Signing status: ad-hoc signed and not notarized.
- Final pull-request and push CI passed on macOS 15 and macOS 26.
- Merge-commit CI passed on macOS 15 and macOS 26.
- The published artifact smoke test passed checksum, signature, architecture, version, deployment-target, and preview-execution checks:

```bash
EXPECTED_MIN_OS=15.0 tools/smoke-release-artifact.sh 0.6.0
```

## Rollback

Follow [rollback.md](rollback.md) and verify the restored app before considering cleanup.
