import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "resolve-release.sh"


class ResolveReleaseTests(unittest.TestCase):
    def resolve(self, *, version="", ref="refs/heads/main", event="schedule",
                latest="v0.72.0", go_mod="module frp\n\ngo 1.26.0\n",
                default_branch="main", api_status=0, download_status=0):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name, body in {
                "gh": 'printf "%s\\n" "$FAKE_RELEASE"; exit "$FAKE_API_STATUS"',
                "curl": 'printf "%s\\n" "$FAKE_GO_MOD"; exit "$FAKE_DOWNLOAD_STATUS"',
            }.items():
                command = root / name
                command.write_text("#!/bin/sh\n" + body + "\n")
                command.chmod(0o755)
            output = root / "output"
            env = {
                **os.environ,
                "PATH": str(root) + os.pathsep + os.environ["PATH"],
                "FRP_VERSION_INPUT": version,
                "GITHUB_REF": ref,
                "GITHUB_EVENT_NAME": event,
                "DEFAULT_BRANCH": default_branch,
                "GITHUB_OUTPUT": str(output),
                "FAKE_RELEASE": json.dumps({"tag_name": latest}),
                "FAKE_GO_MOD": go_mod,
                "FAKE_API_STATUS": str(api_status),
                "FAKE_DOWNLOAD_STATUS": str(download_status),
            }
            result = subprocess.run(["bash", str(SCRIPT)], env=env,
                                    capture_output=True, text=True)
            values = dict(line.split("=", 1) for line in output.read_text().splitlines()) if output.exists() else {}
            return result, values

    def test_schedule_updates_default_and_version_tags(self):
        result, values = self.resolve()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(values, {"version": "0.72.0", "minor": "0.72",
                                  "go_version": "1.26", "moving_tags": "true", "publish": "true"})

    def test_manual_old_version_does_not_replace_stable_aliases(self):
        result, values = self.resolve(version="v0.69.1", event="workflow_dispatch",
                                      go_mod="module frp\n\ngo 1.25.0\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(values["version"], "0.69.1")
        self.assertEqual(values["go_version"], "1.25")
        self.assertEqual(values["moving_tags"], "false")
        self.assertEqual(values["publish"], "true")

    def test_release_tag_selects_its_version(self):
        for tag in ["v0.69.1", "0.69.1"]:
            with self.subTest(tag=tag):
                result, values = self.resolve(ref="refs/tags/" + tag, event="push")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(values["version"], "0.69.1")
                self.assertEqual(values["moving_tags"], "false")

    def test_untrusted_or_development_runs_do_not_publish(self):
        for event, ref in [("pull_request", "refs/pull/1/merge"),
                           ("pull_request", "refs/heads/main"),
                           ("push", "refs/heads/dev"),
                           ("push", "refs/heads/fix/build"),
                           ("workflow_dispatch", "refs/heads/dev")]:
            with self.subTest(event=event, ref=ref):
                result, values = self.resolve(ref=ref, event=event)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(values["publish"], "false")

    def test_default_branch_is_not_hardcoded_in_release_logic(self):
        result, values = self.resolve(ref="refs/heads/master", default_branch="master")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(values["publish"], "true")

    def test_invalid_or_prerelease_versions_are_rejected(self):
        for version in ["main", "0.72.0-rc.1", "0.72", "../main", "$(touch invalid)"]:
            with self.subTest(version=version):
                result, values = self.resolve(version=version)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(values, {})

    def test_missing_release_or_go_directive_fails_before_build(self):
        for options in [{"latest": ""}, {"latest": None}, {"go_mod": "module frp\n"},
                        {"api_status": 1}, {"download_status": 22}]:
            with self.subTest(options=options):
                result, values = self.resolve(**options)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(values, {})


if __name__ == "__main__":
    unittest.main()
