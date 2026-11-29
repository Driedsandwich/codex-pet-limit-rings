"""Release-input contract tests.

Run from the repository root:

    python3 -m unittest discover -s tests -v

These tests use only the standard library and never touch the network: the
smoke-test checks put a stand-in ``curl`` first on ``PATH`` that records that it
was called and then fails.
"""

from __future__ import annotations

import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SMOKE = ROOT / "tools" / "smoke-release-artifact.sh"
APP_SOURCE = ROOT / "tools" / "codex-pet-limit-rings.swift"
# Any well-formed lowercase digest works here: the stand-in curl fails before
# the digest is compared, so the test only checks whether the download starts.
SAMPLE_DIGEST = "0" * 64


def workflow_files() -> list[Path]:
    return sorted((ROOT / ".github" / "workflows").glob("*.y*ml"))


def workflow_action_references() -> list[tuple[Path, str]]:
    references: list[tuple[Path, str]] = []
    for path in workflow_files():
        for line in path.read_text().splitlines():
            stripped = line.strip()
            if stripped.startswith("#"):
                continue
            match = re.match(r"-?\s*uses:\s*([^\s#]+)", stripped)
            if match:
                references.append((path, match.group(1)))
    return references


class WorkflowActionPinTests(unittest.TestCase):
    def test_workflows_exist(self) -> None:
        self.assertTrue(workflow_files(), "no workflow files found")

    def test_every_action_reference_is_a_full_commit_sha(self) -> None:
        references = workflow_action_references()
        self.assertTrue(references, "no workflow action references found")
        for path, reference in references:
            if reference.startswith("./"):
                continue  # local actions live in this repository
            with self.subTest(workflow=path.name, reference=reference):
                self.assertRegex(reference, r"^[^@\s]+@[0-9a-f]{40}$")

    def test_pinned_actions_name_their_release(self) -> None:
        # A bare SHA is hard to review; keep the human-readable release next to it.
        for path in workflow_files():
            for line in path.read_text().splitlines():
                if re.search(r"uses:\s*[^\s#]+@[0-9a-f]{40}", line):
                    with self.subTest(workflow=path.name, line=line.strip()):
                        self.assertRegex(line, r"#\s*v\d+(\.\d+)*\s*$")


class SmokeArtifactPinTests(unittest.TestCase):
    def run_smoke(self, args: list[str], digest: str | None) -> tuple[subprocess.CompletedProcess[str], bool]:
        temporary_root = ROOT / "tmp"
        temporary_root.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=temporary_root) as temporary:
            fake_bin = Path(temporary) / "bin"
            fake_bin.mkdir()
            marker = Path(temporary) / "curl-called"
            fake_curl = fake_bin / "curl"
            fake_curl.write_text('#!/bin/sh\n: > "$CURL_MARKER"\nexit 22\n')
            fake_curl.chmod(0o755)

            environment = dict(os.environ)
            for name in ("EXPECTED_SHA256", "EXPECTED_MIN_OS", "ALLOW_LEGACY_LOCAL_PATHS", "RELEASE_REPOSITORY"):
                environment.pop(name, None)
            if digest is not None:
                environment["EXPECTED_SHA256"] = digest
            environment["CURL_MARKER"] = str(marker)
            environment["PATH"] = f"{fake_bin}:{environment.get('PATH', '')}"

            result = subprocess.run(
                [str(SMOKE), *args],
                cwd=ROOT,
                env=environment,
                capture_output=True,
                text=True,
                timeout=60,
            )
            return result, marker.exists()

    def test_missing_digest_is_rejected_before_download_in_inspect_mode(self) -> None:
        result, downloaded = self.run_smoke(["1.0.18", "--inspect-only"], digest=None)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(downloaded, "download started without a pinned digest")

    def test_missing_digest_is_rejected_before_download_in_run_mode(self) -> None:
        result, downloaded = self.run_smoke(["1.0.18"], digest=None)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(downloaded, "download started without a pinned digest")

    def test_empty_digest_is_rejected_before_download(self) -> None:
        result, downloaded = self.run_smoke(["1.0.18", "--inspect-only"], digest="")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(downloaded, "download started with an empty digest")

    def test_missing_version_is_rejected_before_download(self) -> None:
        result, downloaded = self.run_smoke([], digest=SAMPLE_DIGEST)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(downloaded, "download started without an explicit version")

    def test_malformed_digest_is_rejected_before_download(self) -> None:
        result, downloaded = self.run_smoke(["1.0.18", "--inspect-only"], digest="ABC")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(downloaded)

    def test_pinned_digest_and_version_reach_the_download(self) -> None:
        # Positive control: a pinned call must still try to download.
        result, downloaded = self.run_smoke(["1.0.18", "--inspect-only"], digest=SAMPLE_DIGEST)
        self.assertTrue(downloaded, f"pinned call never reached the download: {result.stderr}")
        self.assertNotEqual(result.returncode, 0, "the stand-in curl fails, so the script must fail")

    def test_usage_message_names_the_digest_requirement(self) -> None:
        result, _ = self.run_smoke(["1.0.18", "--inspect-only"], digest=None)
        self.assertIn("EXPECTED_SHA256", result.stderr)


class DiagnosticsContractTests(unittest.TestCase):
    def diagnostics_struct(self) -> str:
        source = APP_SOURCE.read_text()
        match = re.search(r"private struct CompatibilityDiagnostics: Encodable \{\n(.*?)\n\}", source, re.DOTALL)
        self.assertIsNotNone(match, "diagnostics struct not found")
        assert match is not None
        return match.group(1)

    def test_reset_credit_field_reports_availability_only(self) -> None:
        body = self.diagnostics_struct()
        self.assertRegex(body, r"(?m)^\s*var resetCreditsAvailable: Bool\s*$")

    def test_diagnostics_struct_has_no_integer_count_of_reset_credits(self) -> None:
        body = self.diagnostics_struct()
        for line in body.splitlines():
            if "resetCredit" in line:
                with self.subTest(line=line.strip()):
                    self.assertNotRegex(line, r"Int(8|16|32|64)?\??\b|String|Double|Float")


if __name__ == "__main__":
    unittest.main()
