---
name: codex-pet-limit-rings
description: Install, run, customize, package, or debug the Codex Pet Limit Rings macOS companion app for Codex pets. Use when the user asks for Codex pet usage-limit rings, a menu-bar toggle, launch-at-login packaging, live/cached Codex limit visualization, or open-source distribution of the rings overlay.
---

# Codex Pet Limit Rings

## Core Rule

Keep the Codex desktop app unpatched by default. Ship and modify the rings as a companion macOS app that reads local Codex state and exposes its own menu-bar icon. Only discuss direct Codex app menu patching as a brittle optional route, because it requires `app.asar` patching, Electron integrity updates, and re-signing after Codex updates.

The rings are pet-agnostic. Do not add pet-specific setup unless a user explicitly asks for a custom visual treatment; by default the overlay follows whatever Codex pet is currently active.

## Locate The Project

If this skill is bundled in the repository, the project root is two directories above this `SKILL.md`. Otherwise find or ask for a checkout containing:

```text
tools/codex-pet-limit-rings.swift
tools/install-limit-rings.sh
tools/run-limit-rings.sh
```

Use that checkout as the working directory. Read `AGENTS.md` first if it exists.

## Common Tasks

Install or enable the rings for a user:

```bash
tools/install-limit-rings.sh
```

Run a development build without installing a login item:

```bash
tools/run-limit-rings.sh
```

Uninstall:

```bash
tools/uninstall-limit-rings.sh
```

Install this skill into local Codex:

```bash
tools/install-codex-skill.sh
```

Verify the live app:

```bash
pgrep -fl CodexPetLimitRings
launchctl print "gui/$(id -u)/com.codex-pet.limit-rings" >/dev/null
```

## Data Contract

The rings read:

OpenAI documents `codex app-server` as experimental and subject to change without notice. Treat the methods below as the currently tested compatibility contract, not as permanently stable APIs.

- One long-lived `codex app-server --stdio` connection using `account/rateLimits/read` plus sparse `account/rateLimits/updated` notifications for primary usage-limit data. A persistent monotonic watchdog reconciles 120 seconds after the last successful full snapshot; sparse notifications must not postpone that deadline. One five-second full read is allowed, sparse updates received in flight must be reapplied afterward, and an unresolved overdue read must invalidate the old connection generation before recreating the connection through bounded backoff. `Refresh Now` reuses a healthy, current connection and coalesces with its single in-flight read, but creates a fresh connection while disconnected, stale, or timed out.
- The `account/usage/read` method every 15 minutes for a memory-only, last-14-days daily usage view.
- `~/.codex/.codex-global-state.json` for `electron-avatar-overlay-open`, saved pet coordinates, and legacy `electron-avatar-overlay-bounds.mascot` metadata when present. Current ChatGPT builds may omit the top-level mascot size. Keep this file read-only, cache snapshots by device, inode, size, and nanosecond modification time, parse changed snapshots off the main thread, and use cached pet geometry to reject unrelated global clicks before any live refresh.
- `~/.codex/config.toml` for only the bounded `[desktop] avatar-overlay-mascot-width-px` setting when the modern oversized surface omits pet dimensions. Keep it read-only, cache it by the same file identity contract, ignore every other setting, and combine the width with the currently verified 192-by-208 pet canvas ratio.
- The newest existing `~/.codex/sqlite/logs_2.sqlite` or legacy `~/.codex/logs_2.sqlite` for fallback to the newest current `codex.rate_limits` event when app-server fails.

The app must not read `auth.json` or call the undocumented `backend-api/wham/usage` endpoint. The outer ring is the short-window remaining percentage. The inner ring is the weekly remaining percentage. The menu summary distinguishes `App Server`, `Cached`, and `Local` sources and must not show expired values as current. Sparse notifications must preserve nullable metadata from the latest full snapshot. The details submenu may show multiple limit buckets, credits, monthly spend control, reached reasons, and reset-credit availability, but must never consume a reset credit or mutate the account.

Notifications are local, off by default, and request permission only after the user enables them. Cached, stale, or SQLite fallback values must not trigger notifications. Daily usage, aggregate milestones, live/full/value-change cadence observations, the last safe connection failure, and the manual refresh path must not be written to preferences, SQLite, JSONL, or another durable store. Connection health may use only the selected CLI's bounded version output, existing in-memory connection flag, fallback source, safe failure category, refresh path, and rate-limit/usage observation times. Full-snapshot metadata freshness must remain distinct from sparse live-value freshness, and overdue full metadata must be labelled stale rather than live in both the ring and Connection Health using a non-color marker. Do not expose CLI paths or raw process output. Do not subscribe to `thread/tokenUsage/updated`, resume or fork threads, or retain thread or turn identifiers.

Honor Reduced Motion, Increase Contrast, and Differentiate Without Color. Keep English and Japanese localization resources in the app bundle.

Run `CodexPetLimitRings --diagnose` for a privacy-safe JSON compatibility check. It must not print tokens, raw account identifiers, or user-specific paths.

Pet wakeups, size changes, and moves are driven by a filesystem watcher on `~/.codex/.codex-global-state.json`, official `com.openai.codex` application lifecycle notifications, and a persistent two-second dispatch watchdog for missed events. The fallback must not depend on a main-run-loop `Timer`, so an in-place ChatGPT update that replaces the process can hide stale rings and rediscover the new pet window without restarting the companion app. A matching on-screen Codex pet overlay is required before displaying rings; persisted open state and bounds are only a positioning reference. Legacy builds use the saved overlay geometry. Current builds that omit top-level mascot dimensions may use the exact on-screen `Codex Pet Mascot Effect` window, a small redacted layer-three direct pet surface, or the modern oversized transparent avatar panel owned by the running `com.openai.codex` process. The direct surface is valid only with tightly bounded size, aspect ratio, current-display containment, layer, on-screen state, and official process. The oversized panel additionally requires saved open state, screen-exceeding geometry, same-display containment, and tight saved-pet reference alignment; accept its exact generic `ChatGPT` title or permission-free redaction only with every other invariant, never as evidence alone. Reject normal ChatGPT windows, voice controls, Activity Stack, notifications, and unrelated processes. Named effect surfaces may derive current mascot size from the live surface and saved origin. The oversized panel is identity evidence only: align its pet frame from the saved origin plus the bounded desktop pet-width setting and current 192-by-208 canvas ratio, falling back to the bounded live-center reconstruction only when the setting is unavailable or invalid. Use the resulting pet bounds rather than an oversized panel for click and drag hit testing, and use historical size only when live geometry is missing or impossible. If macOS redacts the named effect window, require the official process, on-screen pet-effect layer, and bounded pet-relative geometry that still admits the maximum slider effect surface, without requesting a new permission. Do not treat generic `ChatGPT`, third-party wrapper, or Stage Manager windows as pet evidence. If ChatGPT exposes its bottom voice control, accept the normal surface or the exact named compact surface only when the official process, layer, centered position, and bounded geometry agree; keep a redacted-name fallback on the stricter normal-size minimum. Normalize a contracted surface around its live center to a bounded minimum interaction target, keep the visual rings circular on the click-through accessory panel, relocate readouts, and exclude only that target from drag tracking without capturing pixels or requesting a new permission. Hide the rings when Codex exits, the pet closes, or its overlay is minimized or on another Space, and restore them when the live overlay returns. Animate the effectively visible panel at a monotonic 10 frames per second and destroy the timer when the rings, live pet, or panel are not visible or Reduced Motion is enabled. Keep that live-window gate, event-driven path, size tracking, control exclusion, and drag mismatch protection intact when changing frame-following behavior.

For packaged launch-at-login installs, keep the LaunchAgent waiting on
`/usr/bin/open -W CodexPetLimitRings.app`. Do not execute the inner GUI binary
directly from launchd; current macOS and ChatGPT builds can leave that path in
an app-server initialization loop even though a LaunchServices-owned launch is
healthy.

ChatGPT 26.917 also uses a separate asymmetric native drawing panel. Require its
verified 1128px width, saved-pet-relative center (164px left, within 2px), official
on-screen layer-three process, bounded configured pet size, and a pet center on a
known display. Its transparent bounds may cross a display edge. Do not reconstruct
the pet size from this panel; without valid desktop size settings, reject this
profile before selecting another candidate. Prefer verified drawing panels over
compact controls, and require compact redacted candidates to align with the saved
pet when configured size is available. See `docs/limit-rings.md` for the distinct
legacy and current profile contracts.

Keep sparse updates isolated by limit ID, with no main-bucket metadata inherited
by a newly discovered bucket. Frame stdio as newline-delimited bytes before UTF-8
decoding so a split multibyte character cannot discard a response. Unchanged hover
state must not request redraws, unrelated drags must not start pet tracking, and
menu structure updates must wait until menu tracking ends.

Use throwing writes for the app-server pipe. Package previews and artifact
diagnostics use the bundled offline fixture plus isolated state, not real account
data. They assert the fixture CLI version and a ready result. Run a separate
installed-app diagnostic for actual desktop/CLI compatibility; do not present
fixture execution as proof of live service compatibility.

## Editing Workflow

When changing behavior or visuals:

1. Edit `tools/codex-pet-limit-rings.swift`.
2. Keep packaging scripts in `tools/` and update `docs/limit-rings.md` when the user-facing contract changes.
3. Run:

```bash
for script in tools/*.sh; do bash -n "$script"; done
deployment_target="$(plutil -extract LSMinimumSystemVersion raw tools/CodexPetLimitRings-Info.plist)"
swiftc -parse-as-library -target "arm64-apple-macosx$deployment_target" tools/codex-pet-limit-rings.swift -o tmp/codex-pet-limit-rings -framework AppKit -framework UserNotifications -lsqlite3
tools/test-limit-rings.sh
bash tools/test-release-safety.sh
python3 -m unittest discover -s tests
tools/verify-release.sh
EXPECTED_MIN_OS=15.0 EXPECTED_SHA256=21d1eb306b3b3211c1911636e6cf3544bf94064af160b6f061949595b369229a ALLOW_LEGACY_LOCAL_PATHS=1 tools/smoke-release-artifact.sh 1.0.0
EXPECTED_MIN_OS=15.0 EXPECTED_SHA256=e085c5ee47e9a8ebafbc8cb6d2788d673b26c85ab1b520792bbe5da8b42aa273 tools/smoke-release-artifact.sh 1.0.9
source tools/release-safety.sh
run_release_fixture "$PWD/tmp/codex-pet-limit-rings" "$PWD/tmp/preview-home" --preview tmp/limit-rings-preview.png --size 164
```

The verifier accepts `ALLOW_LEGACY_LOCAL_PATHS=1` only for v1.0.0 at the fixed
SHA-256 shown above. That provenance artifact predates release-path sanitization.
Current and future artifacts must pass the local-path check, and locally
packaged candidates must pass the same core artifact verifier as downloaded
releases.

4. Relaunch with `tools/run-limit-rings.sh` for development or `tools/install-limit-rings.sh` for the packaged login-item flow.

## Open-Source Hygiene

Keep the app privacy-preserving, source-buildable, and uninstallable. Do not commit local `tmp/` builds, logs, derived pet spritesheets, or user-specific Codex data. Preserve the MIT license and document any new local files or permissions in `docs/limit-rings.md`.
