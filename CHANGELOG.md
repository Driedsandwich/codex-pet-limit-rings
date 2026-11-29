# Changelog

Notable changes to `codex-pet-limit-rings` are recorded here.

## Unreleased

### Release-Check Hardening

- Pin the CI checkout action to a full commit SHA.
- Require an explicit version and a pinned `EXPECTED_SHA256` before the published-artifact smoke test downloads anything.
- `--diagnose` reports whether reset credits are available instead of how many.
- weather-pets experiment: remove control characters from names and labels it prints or saves, bound saved and fetched weather values, cap HTTP response size, reject malformed weather API responses with a clear error, and check atlas dimensions before decoding pixels.

## 1.0.18 - 2026-10-10

### ChatGPT 26.1007 Multiple-Display Compatibility

- Recognize the display-sized native pet panel used by current ChatGPT on Macs with multiple displays. Match the entire current display rectangle, the official on-screen process, and the existing pet visibility and size settings.
- Place rings from the saved pet origin and bounded canvas size. Never use the display-sized panel as the ring center or mouse target, and retain the earlier pet-panel profiles.
- Hide rings when the desktop pet visibility setting is false. Reject missing or stale display evidence and unrelated windows without requesting new permissions.

## 1.0.17 - 2026-10-08

### Release Checks And Update Guidance

- Check this fork's public releases at startup and every 24 hours, with a manual check and a default-on automatic-check toggle.
- Show a shape-based menu-bar update indicator and a link to the validated release page. Keep installation under the user's control, without automatic downloads or new notification permissions.
- Use anonymous, ephemeral, bounded requests; validate stable versions, release URLs, and both distribution assets. Reject redirects, invalid metadata, and late callbacks after checks are disabled. Keep previews and diagnostics offline for this feature.

## 1.0.16 - 2026-10-08

### ChatGPT 26.1002 Pet Surface Compatibility

- Recognize the updated native pet drawing panel using a separate paired width/offset profile: 1132 pixels wide and centered 166 pixels left of the saved pet center. Retain the previous 1128/164 profile.
- Keep the official-process, on-screen, layer, configured pet size, display, and tight alignment checks; the panel remains identity evidence only, with pet-sized rings and mouse tracking.

## 1.0.15 - 2026-09-27

### Bundled CLI Discovery

- Find the `codex-cli/bin/codex` entrypoint used by ChatGPT 26.924 while retaining the previous `Resources/codex` layout. Apply the same lookup to system and user installations of ChatGPT.app and Codex.app.
- Preserve explicit CLI overrides and Homebrew/PATH fallbacks; keep pet geometry, account access, and recovery behavior unchanged.

## 1.0.14 - 2026-09-23

### ChatGPT 26.917 Pet Surface Compatibility

- Recognize the asymmetric native pet drawing panel by its verified width and saved-pet-relative position, including when the transparent panel crosses a display edge. Keep the configured pet canvas as the ring and drag target.
- Require redacted compact windows to align with the saved pet when the current desktop pet-size setting is available, and prefer a verified drawing panel over compact controls.
- Keep the previous centered-panel and legacy compact-pet profiles, on-screen and official-process gates, read-only account access, and permission-free operation.

### Specification Audit And Reliability

- Isolate sparse rate-limit updates by bucket ID and prevent newly discovered buckets from inheriting Codex metadata.
- Frame stdio messages as bytes before UTF-8 decoding so split multibyte characters cannot discard a response.
- Use throwing pipe writes so a closed transport returns a recoverable error instead of an uncaught Objective-C exception.
- Avoid unchanged-hover redraws, reject drags that began outside the pet, and defer asynchronous detail-menu structure updates while tracking.
- Build and verify a staged replacement before stopping the installed app; preserve complete rollback inputs, including Skill presence, without treating older incomplete backups as proof of absence.
- Create a LaunchServices-owned login agent for fresh ZIP installations, validate every shell script, and compare bundle and binary minimum OS in artifact checks.
- Remove duplicate CI verification while retaining the complete package gate and pinned historical artifact checks.
- Execute package previews and diagnostics against an offline synthetic app-server fixture and isolated state, with an explicit ready/version assertion. Keep real installed-app diagnostics as a separate compatibility check.

See [the specification audit](docs/specification-audit-v1.0.14.md) for preserved contracts, evidence, and unmeasured optimization opportunities.

## 1.0.13 - 2026-08-29

### Oversized Pet Alignment

- Align the modern oversized avatar surface from the saved pet origin plus ChatGPT's bounded desktop pet-width setting and current 192-by-208 pet canvas ratio, instead of assuming the giant transparent surface shares the visible pet center.
- Cache the read-only desktop size setting by device, inode, size, and nanosecond modification time, and retain the v1.0.12 live-center reconstruction when the setting is absent or invalid.
- Keep the oversized window as identity evidence only while preserving strict surface rejection, pet-only mouse and drag hit testing, lifecycle visibility, controls, multiple displays, and permission-free privacy boundaries.

## 1.0.12 - 2026-08-29

### Performance And Current Pet Surface Compatibility

- Recognize both the compact layer-three pet and the modern oversized transparent avatar panel only when the official process, on-screen state, saved open state, current display, strict geometry, and pet-center alignment agree; reject ordinary ChatGPT windows, voice controls, Activity Stack, notifications, and unrelated processes.
- Cache the read-only pet-state snapshot by device, inode, size, and nanosecond modification time, parse changed snapshots off the main thread, and coalesce overlapping refresh requests.
- Gate global mouse-down refreshes with cached pet geometry so unrelated desktop clicks no longer trigger pet-state parsing or live-window enumeration.
- Reduce the breathing animation from 30 to 10 frames per second, use monotonic time, and destroy the animation timer whenever the rings, live pet, or panel are not effectively visible.
- Preserve the experimental app-server contract, account and privacy boundaries, complete circular rings, pet controls, drag tracking, lifecycle behavior, and multi-display placement.

## 1.0.11 - 2026-08-01

### Pet Controls Clearance

- Detect both the normal and contracted forms of ChatGPT's bottom pet control using the official process, exact window name, layer, and tightly bounded geometry only; keep the redacted-name fallback on its stricter normal-size bounds.
- Normalize a contracted control around its live center to a bounded minimum interaction target while keeping the visual rings circular on the click-through accessory panel, relocating hover readouts, and keeping control clicks out of pet-drag tracking.
- Preserve permission-free operation, size tracking, lifecycle visibility, drag following, and multi-display behavior.

## 1.0.10 - 2026-07-28

### Runtime And Release Trust

- Preserve the newest valid in-memory app-server snapshot across a transient connection failure and compare it with the local SQLite fallback by observation time.
- Separate the app-server initialization deadline from the five-second read deadline so a slow current CLI startup does not cause a false timeout or reconnect loop.
- Give account-usage reads a single-in-flight gate, unique request IDs, a five-second timeout, and stale-generation rejection so scheduled and manual refreshes cannot pile up.
- Launch the packaged GUI app through LaunchServices while keeping the LaunchAgent alive, avoiding initialization loops caused by executing the inner app binary directly from launchd.
- Stop rebuilding the Connection Health menu on every watchdog tick and defer structural updates while AppKit is tracking the menu.
- Pin both the long-term v1.0.0 provenance baseline and published v1.0.9 compatibility baseline by SHA-256 in CI, with current bundle, resource, privacy, and archive checks.
- Reject dangerous app output paths, fail closed on signing errors, validate localization format contracts, and document complete app, LaunchAgent, preferences, and Skill rollback.
- Keep the product focused on the pet-attached ambient display without adding account mutation, thread access, telemetry, permissions, or durable usage storage.

## 1.0.9 - 2026-07-22

### Reset Refresh Recovery

- Make `Refresh Now` reuse a healthy connection and its single in-flight read, but replace a disconnected, stale, or timed-out app-server connection.
- Invalidate old connection generations and scheduled reconnect callbacks before a manual or watchdog recovery starts.
- Escalate an overdue 120-second full-snapshot read to a fresh app-server connection after the existing five-second timeout, while retaining bounded reconnect backoff.
- Mark stale ring values with a non-color `!` indicator, dashed rings, and localized stale readouts instead of presenting old percentages as live.
- Keep the last connection failure and manual refresh path in memory only, without adding account mutation, reset consumption, durable diagnostics, permissions, or thread access.

## 1.0.8 - 2026-07-18

### ChatGPT Update Recovery

- Refresh pet-window visibility when the official ChatGPT application launches, terminates, hides, unhides, or activates.
- Replace the pet-frame main-run-loop timer with a persistent two-second dispatch watchdog.
- Restore rings after an in-place ChatGPT update replaces the application process without weakening the live-window or privacy gates.

## 1.0.7 - 2026-07-17

### Pet Size Tracking

- Resize and recenter the rings when the current ChatGPT pet-size slider changes.
- Use the live mascot-effect center plus the current saved pet origin instead of forcing older historical dimensions.
- Accept the larger permission-free pet-effect geometry used at the maximum slider setting.
- Retain historical size only for missing or impossible live geometry, preserving drag, lifecycle, and multi-display safety.

## 1.0.6 - 2026-07-17

### Modern Pet Surface Compatibility

- Restore ring placement for current ChatGPT pet state that omits top-level mascot dimensions.
- Bind live pet matching to the official `com.openai.codex` process and prefer the named `Codex Pet Mascot Effect` surface when available.
- Use a permission-free, bounded pet-relative fallback when macOS redacts the pet-effect window name.
- Reject generic ChatGPT windows, third-party wrappers, and Stage Manager thumbnails as pet evidence.
- Preserve legacy overlay matching, two-second visibility recovery, drag following, multi-display support, and the existing read-only privacy boundary.

## 1.0.5 - 2026-07-15

### Full Snapshot Watchdog

- Replace the one-shot main-run-loop reconcile timer with a persistent monotonic watchdog.
- Reissue an overdue full snapshot read without letting sparse notifications move the deadline.
- Keep the single in-flight gate, five-second timeout, manual coalescing, sparse/full merge, and bounded reconnect behavior.
- Label overdue full-snapshot metadata as stale rather than live, including the last success time and acquisition path in English and Japanese.
- Keep cadence diagnostics memory-only and exclude stale app-server metadata from notification decisions.

## 1.0.4 - 2026-07-13

### Pet Lifecycle Visibility

- Require a live, on-screen Codex pet overlay before showing the rings instead of trusting stale persisted bounds.
- Hide the rings when Codex exits, the pet closes, or its overlay is minimized or on another Space.
- Restore the rings automatically when the live pet overlay returns, while preserving drag tracking and multi-display coordinates.

### Release Hardening

- Compile release binaries from a relative source path with Swift file-prefix mapping so build-machine paths are not embedded.
- Verify both the direct release-check binary and the app binary re-extracted from a ZIP, failing if a local absolute path or packaged binary is missing.

## 1.0.3 - 2026-07-13

### Optional Short-Window Compatibility

- Treat the short-window bucket as optional when Codex temporarily stops reporting it.
- Classify short and weekly windows by duration when a weekly-only response is returned in the `primary` field.
- Let a full snapshot remove stale short-window values and notification history while preserving weekly and additional limits.
- Restore the short-window ring automatically if Codex reports it again.
- Distinguish reported usage from enforcement status without claiming an unlimited plan or permanent policy change.

## 1.0.2 - 2026-07-12

### Full Snapshot Deadline

- Anchor the connected 120-second full-snapshot reconcile to the last successful full read instead of any sparse live observation.
- Keep sparse notifications from postponing snapshot metadata refreshes across a rate-limit window rollover.
- Show full-snapshot metadata freshness separately from live value freshness in Connection Health.
- Preserve the single in-flight request gate, five-second timeout, sparse/full race merge, and bounded reconnect backoff.

## 1.0.1 - 2026-07-11

### Live Update Cadence

- Reconcile the full read-only rate-limit snapshot after 120 seconds without a successful live observation while app-server remains connected.
- Coalesce manual and scheduled full reads behind one five-second in-flight request gate.
- Buffer sparse live notifications received during a full read and reapply them to the returned snapshot, preserving the newest value without losing nullable metadata.
- Show the last live notification, full sync, and displayed-value change time and path in Connection Health, in memory only.
- Continue excluding durable diagnostics, IPC, new permissions or notification types, account mutation, thread APIs, and experimental APIs.

## 1.0.0 - 2026-07-11

### Compatibility & Data Trust

- Show the active Codex CLI version and explicit live, cached, local, or reconnecting source state.
- Show separate rate-limit and usage observation times with current, stale, or waiting labels.
- Classify connection failures into privacy-safe localized reasons without exposing process output or local paths.
- Tolerate unknown response fields, unknown reached-reason strings, and missing optional values through fixture coverage.
- Continue excluding thread/turn identifiers, per-thread usage, durable usage storage, reset consumption, account mutation, experimental APIs, and new notifications.
- Release CI now smoke-tests the published v0.9.0 artifact on macOS 15 and macOS 26.

## 0.9.0 - 2026-07-11

### Usage Milestones & Connection Health

- Show longest streak and longest running turn from the existing memory-only aggregate usage summary.
- Show explicit live, reconnecting, or poll-fallback connection state plus the last in-memory usage update time.
- Keep connection states distinguishable without color and localize the new rows in English and Japanese.
- Continue excluding thread/turn identifiers, per-thread usage, durable usage storage, reset consumption, account mutation, experimental APIs, and new notifications.
- Release CI now smoke-tests the published v0.8.0 artifact on macOS 15 and macOS 26.

## 0.8.0 - 2026-07-11

### Live Limit Updates & Usage Summary

- Keep one long-lived app-server stdio connection for rate-limit and account-usage reads.
- Apply sparse `account/rateLimits/updated` notifications without clearing nullable metadata from the latest full snapshot.
- Reconnect with bounded exponential backoff and use the 20-second local fallback poll only while disconnected.
- Show current streak, peak daily tokens, and lifetime tokens from the read-only account-usage summary.
- Continue excluding thread identifiers, thread resume/fork, durable usage storage, reset consumption, and experimental API methods.
- Release CI now smoke-tests the published v0.7.0 artifact on macOS 15 and macOS 26.

## 0.7.0 - 2026-07-11

### Daily Usage Insights

- Add a read-only Daily Usage submenu using stable app-server `account/usage/read`, refreshed every 15 minutes and retained only in memory.
- Show the latest 14 daily buckets as localized textual bar rows, including explicit loading, empty, and unsupported states.
- Keep the view accessible through motion-free updates, system contrast, and bars that remain distinguishable without color.
- Continue excluding thread usage, thread identifiers, transcript parsing, durable usage storage, notifications, experimental APIs, and account mutation.
- Release CI now smoke-tests the published v0.6.0 artifact on macOS 15 and macOS 26.

## 0.6.0 - 2026-07-11

### Limit Intelligence & Accessibility

- The menu now exposes read-only details for every rate-limit bucket, credit balance, monthly spend control, limit-reached reason, and available reset credits returned by Codex app-server.
- Optional local notifications cover 25% remaining, 10% remaining, and recovery. Notifications default to off, request permission only when enabled, and ignore cached or local fallback values.
- Reduced Motion removes animated pulse and glint effects. Increase Contrast and Differentiate Without Color receive stronger tracks, dashed secondary arcs, and alternate additional-limit markers.
- Menu and notification text are localized in English and Japanese.
- Diagnostics now report additional-limit count, feature availability, notification opt-in, and active accessibility display preferences without exposing balances, account identifiers, or paths.
- Release CI now smoke-tests the published v0.5.1 artifact on both macOS 15 and macOS 26.

## 0.5.1 - 2026-07-11

### Compatibility

- v0.5.1 source and package builds now use the `LSMinimumSystemVersion` value as an explicit Swift deployment target, producing an arm64 binary that runs on macOS 15 and newer instead of inheriting the build host's macOS 26 target.

## 0.5.0 - 2026-07-10

### Added

- Hover readouts now show a subtle reset countdown beneath the remaining percentage when reset data is available.
- A privacy-safe `--diagnose` command reports Codex app, CLI, app-server, pet-state, and limit availability without printing tokens or user paths.
- Regression tests cover current `ChatGPT.app` CLI discovery, app-server decoding, transient caching, cache expiry, and SQLite path selection.

### Changed

- Reset countdown text uses compact proportional styling so hour/minute labels stay readable without making the capsule feel busy.
- Rings now follow pet drags from the live Codex overlay window at drag-time, reducing visible lag when moving the pet.
- Rate limits now come from the stable `codex app-server` protocol first; direct `auth.json` and undocumented `wham/usage` access have been removed from the normal data path.
- The newest root or `sqlite/` Codex log database is selected for local fallback, and recent successful app-server data survives transient failures for up to 30 minutes while still current.

### Fixed

- Cross-display pet drags bridge brief live-overlay coordinate gaps from the mouse-to-pet offset instead of waiting for persisted pet state to catch up.
- Live pet-window tracking now identifies Codex by its `com.openai.codex` bundle identifier, so current builds whose visible application name is `ChatGPT` remain compatible while older `Codex`-named builds continue to work.
