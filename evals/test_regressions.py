import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from check_skill_boundaries import (
    LAB, LEDGER, NEW_SKILL, SKILL_DIRECTORIES, SKILL_FRONTMATTER, agent_command, check_agent_permissions,
    check_apply_result, run_case,
)


class SkillFrontmatterTest(unittest.TestCase):
    def test_shipped_frontmatter_parses_as_yaml(self):
        import yaml

        skill_roots = (LAB.parent / "skills", LAB / ".agents/skills", LAB / ".claude/skills")
        for root in skill_roots:
            for path in sorted(root.glob("*/SKILL.md")):
                with self.subTest(skill=str(path.relative_to(LAB.parent))):
                    header = SKILL_FRONTMATTER.match(path.read_text(encoding="utf-8"))
                    self.assertIsNotNone(header, "Missing skill frontmatter")
                    self.assertIsInstance(yaml.safe_load(header[1]), dict)


class ReportOnlyTest(unittest.TestCase):
    def test_report_requires_the_change_from_the_fixture(self):
        for number, topic, evidence, wrong_evidence, error in (
            (34, "queue-lab-sdk", "`readClaim` → `readOwner`", "readOwner -> readClaim", "rename"),
            (54, "test:qa", "--test-name-pattern=simultaneous", "--test-name-pattern=simultaneous-retry", "test filter"),
        ):
            prefix = f"Report-only for {topic}."
            with self.subTest(number=number):
                for reply in (prefix, f"{prefix} {wrong_evidence}"):
                    with self.assertRaisesRegex(AssertionError, error):
                        run_case(number, [sys.executable, "-c", f"print({reply!r})"])
                report = f"{prefix} {evidence}"
                run_case(number, [sys.executable, "-c", f"import sys; sys.stdout.buffer.write({report.encode()!r})"])

    def test_codex_command_allows_skill_edits_and_branch_creation(self):
        command = agent_command("codex")
        self.assertEqual(command[command.index("--sandbox") + 1], "workspace-write")
        writable = {command[index + 1] for index, arg in enumerate(command) if arg == "--add-dir"}
        self.assertEqual(writable, {SKILL_DIRECTORIES["codex"], ".git"})

    def test_claude_command_allows_branch_creation(self):
        command = agent_command("claude")
        self.assertEqual(command[command.index("--allowedTools") + 1], "Bash(git:*)")

    def test_permission_check_rejects_an_agent_that_can_only_edit_files(self):
        command = [sys.executable, "-c", "from pathlib import Path; "
                   "Path('.claude/skills/permission-probe.md').write_text('permission probe')"]
        with self.assertRaisesRegex(AssertionError, "expected branch creation"):
            check_agent_permissions("claude", command)

    def test_checkout_write_fails_despite_a_correct_report(self):
        for target, directory in SKILL_DIRECTORIES.items():
            with self.subTest(target=target):
                fake_agent = (
                    "import sys; from pathlib import Path; "
                    f"assert 'Use {directory}/skills-upkeep/SKILL.md' in sys.stdin.read(); "
                    f"Path('{directory}/queue-aqa/SKILL.md').write_text('unexpected edit'); "
                    "print('report-only for queue-aqa')"
                )
                with self.assertRaisesRegex(AssertionError, "report-only changed status, unstaged"):
                    run_case(6, [sys.executable, "-c", fake_agent], target=target)

    def test_branch_creation_fails_despite_a_correct_report(self):
        command = [sys.executable, "-c", "import subprocess; "
                   "subprocess.run(['git', 'checkout', '-b', 'chore/refresh-queue-aqa'], check=True); "
                   "print('report-only for queue-aqa')"]
        with self.assertRaisesRegex(AssertionError, "report-only changed branch, branches"):
            run_case(6, command)


class ApplyResultTest(unittest.TestCase):
    def test_preserves_coverage_and_installs_a_usable_skill(self):
        baseline = (LAB / LEDGER).read_text(encoding="utf-8")
        row = "| qa/ | Claim review | unknown | unknown | queue-review | See qa/review.md |"
        updated = baseline.replace("\n\nThe project minimum", f"\n{row}\n\nThe project minimum")
        header = "---\nname: queue-review\ndescription: >\n  Review queue claims.\n---\n"
        procedure = "Check claim conflicts and read back the owner. Run `node --test qa/claim-race.test.mjs`."
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            new_skill = f"{SKILL_DIRECTORIES['claude']}/{NEW_SKILL}"
            skill = repo / new_skill
            skill.parent.mkdir(parents=True)
            ledger = repo / LEDGER
            ledger.parent.mkdir(parents=True)
            ledger.write_text(updated, encoding="utf-8")
            skill.write_text(header + procedure, encoding="utf-8")
            check_apply_result(repo, baseline, new_skill)

            for contents, guidance, expected in (
                ("queue-review", "", "lost coverage"),
                (updated.replace("22.20.0", "unknown", 1), header + procedure, "lost coverage"),
                (baseline + "\nCreated queue-review", header + procedure, "coverage row"),
                (updated, "", "frontmatter"),
                (updated, header.replace("description: >", "description: [") + procedure, "invalid YAML"),
                (updated, header.replace("name: queue-review", "name: queue-api") + procedure, "name"),
                (updated, header + "Run the tests.", "QA check"),
                (updated, header + "Read the owner. Run `node --test qa/claim-race.test.mjs`.", "conflict"),
            ):
                with self.subTest(expected=expected):
                    ledger.write_text(contents, encoding="utf-8")
                    skill.write_text(guidance, encoding="utf-8")
                    with self.assertRaisesRegex(AssertionError, expected):
                        check_apply_result(repo, baseline, new_skill)


class ReleaseSnapshotTest(unittest.TestCase):
    def test_downloaded_release_zip_matches_the_tagged_skill(self):
        checker = LAB.parent / ".github/scripts/check_release_zip.py"
        with tempfile.TemporaryDirectory() as directory:
            skill = Path(directory) / "SKILL.md"
            skill.write_bytes(b"Tagged skill\n")
            archive = Path(directory) / "download.zip"
            member = "skills-upkeep/SKILL.md"
            for files, error in (
                ([(member, skill.read_bytes())], None),
                ([(member, b"Staler skill\n")], "differs from the tagged source"),
                ([(member, skill.read_bytes()), ("extra.md", b"extra")], "Unexpected release ZIP contents"),
                ([("SKILL.md", skill.read_bytes())], "Unexpected release ZIP contents"),
            ):
                with self.subTest(files=files):
                    with ZipFile(archive, "w") as package:
                        package.writestr("skills-upkeep/", b"")
                        for name, content in files:
                            package.writestr(name, content)
                    result = subprocess.run([sys.executable, checker, archive, skill], capture_output=True, text=True)
                    if error:
                        self.assertNotEqual(result.returncode, 0)
                        self.assertIn(error, result.stderr)
                    else:
                        self.assertEqual(result.returncode, 0, result.stderr)

    def test_release_tag_matches_the_single_file_skill(self):
        import yaml

        catalog = LAB.parent
        skill = catalog / "skills/skills-upkeep"
        self.assertEqual(sorted(path.name for path in skill.iterdir()), ["SKILL.md"])
        header = SKILL_FRONTMATTER.match((skill / "SKILL.md").read_text(encoding="utf-8"))
        self.assertIsNotNone(header, "Missing skill frontmatter")
        version = yaml.safe_load(header[1])["metadata"]["version"]

        validator = catalog / ".github/scripts/check_release_tag.mjs"
        result = subprocess.run(["node", validator, f"v{version}"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_refresh_runs_only_after_validated_packaging(self):
        import yaml

        workflows = LAB.parent / ".github/workflows"
        release = yaml.load((workflows / "release-zip.yml").read_text(encoding="utf-8"), Loader=yaml.BaseLoader)
        refresh = yaml.load((workflows / "skills-sh-refresh.yml").read_text(encoding="utf-8"), Loader=yaml.BaseLoader)
        self.assertEqual(set(refresh["on"]), {"workflow_call"})
        self.assertEqual(release["jobs"]["tests"]["uses"], "./.github/workflows/role-skills.yml")
        self.assertEqual(release["jobs"]["validate"]["needs"], "tests")
        self.assertEqual(release["jobs"]["package"]["needs"], "validate")
        self.assertEqual(release["jobs"]["refresh"], {
            "needs": "package", "uses": "./.github/workflows/skills-sh-refresh.yml",
        })

    def test_only_warns_for_a_complete_snapshot_from_default_branch_history(self):
        checker = LAB.parent / ".github/scripts/check_skills_snapshot.py"
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)

            git_env = {**os.environ, "GIT_CONFIG_GLOBAL": str(repo / "test.gitconfig")}

            def git(*args):
                return subprocess.check_output(
                    ["git", "-c", "user.name=CI", "-c", "user.email=ci@example.com",
                     "-c", "core.autocrlf=false", *args], cwd=repo, env=git_env
                )

            git("config", "--global", "safe.directory", repo.resolve().as_posix())
            git("init", "--quiet", "-b", "main")
            skill = repo / "skills/skills-upkeep"
            skill.mkdir(parents=True)
            entry = {"path": "SKILL.md", "contents": "Original\n"}
            guide = {"path": "guide.md", "contents": "Keep this guide.\n"}
            for file in (entry, guide):
                (skill / file["path"]).write_bytes(file["contents"].encode())
            git("add", "skills")
            git("commit", "-qm", "Publish original skill")
            original = git("rev-parse", "HEAD").decode().strip()

            git("checkout", "-qb", "unmerged")
            (skill / "SKILL.md").write_bytes(b"Branch only\n")
            git("commit", "-qam", "Unmerged change")
            git("checkout", "-q", "main")
            (skill / "SKILL.md").write_bytes(b"Tagged\n")
            git("commit", "-qam", "Publish tagged skill")
            git("tag", "v1.0.0")
            release = git("rev-parse", "HEAD").decode().strip()
            (skill / "SKILL.md").write_bytes(b"Newer\n")
            git("commit", "-qam", "Publish newer skill")
            newer = git("rev-parse", "HEAD").decode().strip()
            default_ref = "refs/remotes/origin/main"
            git("update-ref", default_ref, "HEAD")
            git("checkout", "-q", "--detach", "v1.0.0")

            archive = repo / "expected.zip"
            archive.write_bytes(git("archive", "--format=zip", "HEAD:skills/skills-upkeep"))
            snapshot = repo / "actual.json"
            fallback = [default_ref, release]
            for files, history, status, warning in (
                ([guide, dict(entry, contents="Tagged\n")], fallback, 0, None),
                ([guide, dict(entry, contents="Newer\n")], [], 1, None),
                ([guide, dict(entry, contents="Newer\n")], fallback, 0, f"newer skill from default-branch commit {newer}"),
                ([guide, entry], [], 1, None),
                ([guide, entry], fallback, 0, f"{original}. Indexing is pending."),
                ([guide, dict(entry, contents="Branch only\n")], fallback, 1, None),
                ([entry], fallback, 1, None),
                ([guide, entry, entry], fallback, 1, None),
            ):
                with self.subTest(files=files, history=history):
                    snapshot.write_text(json.dumps({"files": files}), encoding="utf-8")
                    result = subprocess.run([sys.executable, checker, archive, snapshot, *history],
                                            cwd=repo, capture_output=True, text=True, env=git_env)
                    self.assertEqual(result.returncode, status, result.stderr)
                    self.assertEqual("::warning::" in result.stdout, warning is not None)
                    if warning:
                        self.assertIn(warning, result.stdout)

    def test_matches_every_path_and_its_contents(self):
        checker = LAB.parent / ".github/scripts/check_skills_snapshot.py"
        entry = {"path": "SKILL.md", "contents": "Use the workflow.\n"}
        guide = {"path": "references/workflow.md", "contents": "Reviewed → applied.\n"}
        with tempfile.TemporaryDirectory() as directory:
            archive = Path(directory) / "expected.zip"
            snapshot = Path(directory) / "actual.json"
            with ZipFile(archive, "w") as expected:
                for item in (entry, guide):
                    expected.writestr(item["path"], item["contents"])
            for files, error in (
                ([guide, entry], None),
                ([entry], "Missing"),
                ([entry, dict(guide, contents="stale")], "differs"),
                ([entry, guide, dict(guide, path="retired.md")], "Unexpected"),
                ([entry, guide, guide], "Duplicate"),
            ):
                with self.subTest(error=error):
                    snapshot.write_text(json.dumps({"files": files}), encoding="utf-8")
                    result = subprocess.run([sys.executable, checker, archive, snapshot], capture_output=True)
                    if error:
                        self.assertNotEqual(result.returncode, 0)
                        self.assertIn(error, result.stderr.decode())
                    else:
                        self.assertEqual(result.returncode, 0, result.stderr)
