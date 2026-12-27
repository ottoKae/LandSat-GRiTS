"""Exercise the release checker against real archive members, without private data."""
import hashlib
import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import zipfile

import pytest


spec = importlib.util.spec_from_file_location(
    "check_artifacts", Path(__file__).parents[1] / "tooling/release/check_artifacts.py"
)
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


@pytest.mark.parametrize("content", [
    "C:/" + "Users/example/private",
    "C:" + "\\\\" + "Users" + "\\\\" + "example" + "\\\\" + "private",
    "D:" + "/Project/example/run",
    "E:" + "/private-field-team/archive",
    "/home/" + "example/private",
    "ghp_" + "A" * 36,
    "ASIA" + "B" * 16,
    "AWS_SECRET_ACCESS_KEY=" + "B" * 40,
    "?sig=" + "Z" * 42 + "%2B%3D",
    "?sv=2022-11-02&sig=" + "Z" * 43 + "=",
    "?X-Amz-Signature=" + "a" * 64,
    "file:///" + "Users/example/private",
    "private.person" + "@mail.example.edu",
])
def test_release_text_rejects_private_content(content):
    with pytest.raises(AssertionError, match="Review private content"):
        checker.check_public_text("example.txt", content.encode())


def test_release_text_accepts_public_examples():
    checker.check_public_text(
        "example.txt",
        b"user@example.org user@docs.example.net ottoKae@users.noreply.github.com "
        b"git@github.com:owner/repo https://api.github.com/users/public/repos "
        b"https://example.org?sig=fake http://localhost:8765",
    )


def test_release_text_rejects_utf16_private_content():
    with pytest.raises(AssertionError, match="Review private content"):
        checker.check_public_text("export.txt", ("private.person" + "@mail.example.edu").encode("utf-16"))


def test_public_paths_exclude_local_archives_and_agent_settings():
    for path in (
        "source_scenes/scene.tif", "archives/manifest.json", "custom/30m.zarr/zarr.json",
        "custom/30m.zarr.provenance/scene.json", "custom/30m.zarr.commits.json",
        "custom/30m.zarr.lock", "custom/plan.json.lock", "custom/receipt-0123456789abcdef.json",
        ".agents/skills/landsat-grits-download/draft.json", ".agent/settings.json",
        "tests/.aws/credentials", "tests/.netrc",
    ):
        with pytest.raises(AssertionError, match="Review private"):
            checker.check_public_path(path)
    for path in (
        "uv.lock", "examples/receipt-manual.json", "docs/README.md", ".agents/skills/",
        ".agent/skills/landsat-grits-download/SKILL.md", ".agents/skills/landsat-grits-download/SKILL.md",
    ):
        checker.check_public_path(path)


def test_cli_rejects_disabled_assertions():
    run = subprocess.run([sys.executable, "-O", checker.__file__, "--git-index", "."],
                         capture_output=True, text=True)
    assert run.returncode != 0 and "without Python optimization" in run.stderr


def test_git_check_scans_staged_blobs_and_staged_ignore_rules(tmp_path):
    git = ["git", "-C", str(tmp_path)]
    subprocess.run([*git, "init", "-q"], check=True)
    rules = tmp_path / ".gitignore"
    rules.write_text("*.md\n!README.md\n", encoding="utf-8")
    readme = tmp_path / "README.md"
    readme.write_text("user@example.org", encoding="utf-8")
    subprocess.run([*git, "add", "--", ".gitignore", "README.md"], check=True)
    checker.check_index(tmp_path)

    readme.write_text("private.person" + "@mail.example.edu", encoding="utf-8")
    subprocess.run([*git, "add", "README.md"], check=True)
    readme.write_text("user@example.org", encoding="utf-8")
    with pytest.raises(AssertionError, match="Review private content in README.md"):
        checker.check_index(tmp_path)
    subprocess.run([*git, "add", "README.md"], check=True)

    (tmp_path / "notes.md").write_text("working notes", encoding="utf-8")
    subprocess.run([*git, "add", "-f", "notes.md"], check=True)
    rules.write_text("!notes.md\n", encoding="utf-8")
    with pytest.raises(AssertionError, match="ignored local files"):
        checker.check_index(tmp_path)


@pytest.mark.parametrize(("role", "message"), [
    ("author", "Review Git commit author email"),
    ("committer", "Review Git commit committer email"),
    ("tagger", "Review Git annotated tag tagger email"),
])
def test_history_checks_raw_emails_on_branches_and_tags(tmp_path, role, message):
    git = ["git", "-C", str(tmp_path), "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false"]
    identity = dict(os.environ, GIT_AUTHOR_NAME="Public Author", GIT_AUTHOR_EMAIL="user@example.org",
                    GIT_COMMITTER_NAME="Public Committer", GIT_COMMITTER_EMAIL="noreply@github.com")
    private = "researcher" + "@sensitive.example.edu"
    subprocess.run([*git, "init", "-q", "-b", "main"], check=True)
    (tmp_path / "README.md").write_text("public", encoding="utf-8")
    subprocess.run([*git, "add", "README.md"], check=True)
    subprocess.run([*git, "commit", "-qm", "Initial"], env=identity, check=True)
    subprocess.run([*git, "tag", "lightweight"], env=identity, check=True)
    if role == "tagger":
        subprocess.run([*git, "tag", "-a", "candidate", "-m", "Candidate"],
                       env=dict(identity, GIT_COMMITTER_EMAIL=private), check=True)
    else:
        subprocess.run([*git, "switch", "-qc", "candidate"], check=True)
        # Mailmaps change presentation, while the original email remains in the public commit.
        (tmp_path / ".mailmap").write_text(f"Public <user@example.org> <{private}>\n", encoding="utf-8")
        subprocess.run([*git, "commit", "-q", "--allow-empty", "-m", "Candidate"],
                       env={**identity, f"GIT_{role.upper()}_EMAIL": private}, check=True)
        subprocess.run([*git, "switch", "-q", "main"], check=True)
    run = subprocess.run([sys.executable, checker.__file__, "--git-history", str(tmp_path)],
                         capture_output=True, text=True)
    assert run.returncode == 1 and run.stderr.strip() == message
    remove_ref = ["tag", "-d"] if role == "tagger" else ["branch", "-D"]
    subprocess.run([*git, *remove_ref, "candidate"], check=True, capture_output=True)
    checker.check_history(tmp_path)


def test_public_merge_author_is_scoped(monkeypatch):
    address = "maintainer" + "@sensitive.example.edu"
    monkeypatch.setattr(checker, "MERGE_AUTHOR_SHA256", hashlib.sha256(address.encode()).hexdigest())
    monkeypatch.setattr(checker, "github_signed", lambda git, oid: oid == "verified")
    fields = dict(git=[], oid="verified", parents="base head", name="ottoKae", author=address,
                  committer_name="GitHub", committer="noreply@github.com")
    assert checker.approved_merge(**fields)
    for change in (
        {"parents": ""}, {"parents": "base"}, {"parents": "a b c"}, {"oid": "unsigned"},
        {"author": "other" + "@sensitive.example.edu"}, {"name": "another-user"},
        {"committer_name": "local"}, {"committer": address},
    ):
        assert not checker.approved_merge(**(fields | change))
    assert not checker.public_email(address)
    with pytest.raises(AssertionError, match="Review private content"):
        checker.check_public_text("README.md", address.encode())


def test_unsigned_merge_cannot_impersonate_github(tmp_path, monkeypatch):
    git = ["git", "-C", str(tmp_path), "-c", "commit.gpgsign=false"]
    address = "maintainer" + "@sensitive.example.edu"
    monkeypatch.setattr(checker, "MERGE_AUTHOR_SHA256", hashlib.sha256(address.encode()).hexdigest())
    identity = dict(os.environ, GIT_AUTHOR_NAME="ottoKae", GIT_AUTHOR_EMAIL="author@example.org",
                    GIT_COMMITTER_NAME="GitHub", GIT_COMMITTER_EMAIL="noreply@github.com")
    subprocess.run([*git, "init", "-q", "-b", "main"], check=True)
    subprocess.run([*git, "commit", "-q", "--allow-empty", "-m", "Initial"], env=identity, check=True)
    subprocess.run([*git, "switch", "-qc", "feature"], check=True)
    subprocess.run([*git, "commit", "-q", "--allow-empty", "-m", "Feature"], env=identity, check=True)
    subprocess.run([*git, "switch", "-q", "main"], check=True)
    subprocess.run([*git, "merge", "--no-ff", "-qm", "Merge", "feature"], check=True,
                   env=dict(identity, GIT_AUTHOR_EMAIL=address))
    with pytest.raises(AssertionError, match="Review Git commit author email"):
        checker.check_history(tmp_path)


@pytest.mark.parametrize("kind", ["wheel", "sdist", "wheel-name", "sdist-name"])
def test_artifact_checker_reads_member_contents(tmp_path, kind):
    source = Path(__file__).parents[1]
    wheel = tmp_path / "example.whl"
    with zipfile.ZipFile(wheel, "w") as archive:
        for name in ("web/app.js", "web/style.css", "web/index.html", "grid_source.py"):
            archive.writestr("landsat_grits/" + name, "public fixture")
        archive.writestr("example.dist-info/licenses/LICENSE", "public fixture")
        if kind == "wheel":
            archive.writestr("landsat_grits/private.txt", "C:/" + "Users/example/private")
        if kind == "wheel-name":
            archive.writestr("landsat_grits/.env.local", "fixture")
    with tarfile.open(tmp_path / "example.tar.gz", "w:gz") as archive:
        for name in (
            "LICENSE", "NOTICE.md", "README.md", "README.zh-CN.md", "assets/logo.svg",
            ".agents/skills/landsat-grits-download/SKILL.md",
            ".agent/skills/landsat-grits-download/SKILL.md",
            "examples/offline_demo.py", "tests/test_offline_demo.py",
            "tooling/release/smoke_installed.py", "docs/USAGE.md", "tooling/validation/download.py",
            "tooling/validation/prepare_pilot.py", "tooling/validation/verify_full_tile.py",
            "tooling/validation/append_second_path.py", "tooling/release/github-web-flow.gpg",
        ):
            archive.add(source / name, arcname="example/" + name)
        if kind.startswith("sdist"):
            private = tmp_path / "private.txt"
            private.write_text("C:/" + "Users/example/private" if kind == "sdist" else "fixture",
                               encoding="utf-8")
            arcname = "example/docs/private.txt" if kind == "sdist" else "example/archives/run.json"
            archive.add(private, arcname=arcname)
    with pytest.raises(AssertionError, match="Review private"):
        checker.check(tmp_path)
