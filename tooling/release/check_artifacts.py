"""Assert that a release includes runtime assets and excludes private pilot data."""
import argparse
import codecs
import hashlib
import os
from pathlib import Path
import re
import subprocess
import tarfile
import tempfile
import zipfile


PUBLIC_SKILLS = (
    ".agents/skills/landsat-grits-download/SKILL.md",
    ".agent/skills/landsat-grits-download/SKILL.md",
)


def public_email(address):
    user, _, domain = address.lower().rpartition("@")
    return bool(user) and "@" not in user and (
        domain == "users.noreply.github.com"
        or (user, domain) in {("git", "github.com"), ("noreply", "github.com")}
        or ("." + domain).endswith((".example.com", ".example.org", ".example.net", ".invalid", ".test"))
    )


def check_public_text(name, data):
    encoding = "utf-16" if data.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)) else "utf-8"
    text = data.decode(encoding, errors="replace")
    private = re.search(
        r"""(?i)(?:(?<![\w.+-])[A-Z]:[\\/]+(?=[^\\/\s"'<>{}|])|"""
        r"(?:file:/+|(?<![\w./-])/)(?:home|Users)/[^/\s]+/)",
        text,
    )
    credential = re.search(
        r"(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{30,}|"
        r"(?:AKIA|ASIA)[A-Z0-9]{16}|-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----|"
        r"""(?i:aws_secret_access_key)["']?\s*[:=]\s*["']?[A-Za-z0-9/+=]{40}(?![A-Za-z0-9/+=])|"""
        r"(?i:[?&#]x-amz-signature=[a-f0-9]{64}\b)|"
        r"(?i:[?&#]sig=)(?:[A-Za-z0-9+/]|%[0-9A-Fa-f]{2}){43}(?:=|%3[Dd]))",
        text,
    )
    emails = re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
    personal_email = any(not public_email(email) for email in emails)
    assert not (private or credential or personal_email), f"Review private content in {name}"


def check_public_path(name):
    check_public_text("file name", name.encode())
    name = name.rstrip("/")
    if name.split("/", 1)[0] in {".agent", ".agents"}:
        assert any(name == skill or skill.startswith(name + "/") for skill in PUBLIC_SKILLS), (
            "Review private agent file in public tree"
        )
    name = name.lower()
    parts = name.split("/")
    filename = parts[-1]
    local = name.startswith(("outputs/", "data/", "archives/", "source_scenes/", "logs/",
                             "private/", "docs/_work/", "docs/evidence/", "config/pilots/",
                             "tooling/diagnostics/", ".venv/", ".test-tmp/"))
    generated = (any(part.endswith((".zarr", ".zarr.provenance")) for part in parts)
                 or filename.endswith((".zarr.commits.json", ".zarr.lock", ".json.lock"))
                 or re.fullmatch(r"receipt-.{16}\.json", filename))
    credential_file = (
        any(part in {".aws", ".ssh"} for part in parts)
        or filename in {".netrc", "_netrc", ".pypirc", ".git-credentials", ".env"}
        or (filename.startswith(".env.") and filename != ".env.example")
        or filename.endswith((".pem", ".key", ".local.yaml", ".local.yml", ".local.json", ".local.toml"))
    )
    assert not (local or generated or credential_file or filename.endswith(".log")
                or filename == "github-support-request.txt"), "Review private file in public tree"


def check_index(root):
    git = ["git", "-C", str(root)]
    # The staged ignore policy and staged blobs are what the next commit will publish.
    rules = subprocess.check_output([*git, "show", ":.gitignore"]).decode().splitlines()
    excludes = [f"--exclude={rule}" for rule in rules if rule and not rule.startswith("#")]
    ignored = subprocess.check_output([*git, "ls-files", "-ci", "-z", *excludes])
    assert not ignored, "Remove ignored local files from the Git index before publishing"
    entries = subprocess.check_output([*git, "ls-files", "--stage", "-z"])
    for entry in entries.split(b"\0")[:-1]:
        metadata, path = entry.split(b"\t", 1)
        _, oid, stage = metadata.split()
        assert stage == b"0", "Resolve unmerged index entries before publishing"
        name = os.fsdecode(path)
        check_public_path(name)
        content = subprocess.check_output([*git, "cat-file", "blob", oid.decode("ascii")])
        check_public_text(name, content)
    print("Staged Git content checks passed")


# Only this maintainer's approved public address may appear as a GitHub merge author.
MERGE_AUTHOR_SHA256 = "718715615d98b7069ae4a8e744e30533d02bded332d4e9be41da0d419d15d1b6"
WEB_FLOW_SIGNER = b"968479A1AFF927E37D1A566BB5690EEEBB952194"


def github_signed(git, oid):
    """Check a GitHub web-flow signature offline, outside the user's keyring."""
    git_dir = subprocess.check_output([*git, "rev-parse", "--absolute-git-dir"]).strip()
    key = Path(__file__).with_name("github-web-flow.gpg")
    with tempfile.TemporaryDirectory() as home:
        Path(home, "pubring.gpg").write_bytes(key.read_bytes())
        Path(home, "gpg.conf").write_text("no-autostart\nno-auto-key-retrieve\n", encoding="ascii")
        # A relative GPG home also works with Git for Windows' bundled GnuPG.
        result = subprocess.run(
            ["git", "--no-replace-objects", "--git-dir", os.fsdecode(git_dir),
             "-c", "gpg.openpgp.program=gpg", "verify-commit", "--raw", oid],
            cwd=home, env=dict(os.environ, GNUPGHOME="."), capture_output=True,
        )
    marker = b"[GNUPG:] VALIDSIG " + WEB_FLOW_SIGNER + b" "
    return result.returncode == 0 and any(row.startswith(marker) for row in result.stderr.splitlines())


def approved_merge(git, oid, parents, name, author, committer_name, committer):
    return (
        len(parents.split()) == 2
        and name == "ottoKae"
        and (committer_name, committer) == ("GitHub", "noreply@github.com")
        and hashlib.sha256(author.encode()).hexdigest() == MERGE_AUTHOR_SHA256
        and github_signed(git, oid)
    )


def check_history(root):
    git = ["git", "--no-replace-objects", "-C", str(root)]
    if subprocess.check_output([*git, "rev-parse", "--is-shallow-repository"]).strip() == b"true":
        raise ValueError("Fetch full Git history before checking author and tagger emails")
    refs = ["--branches", "--tags"]
    # A pull-request checkout can be detached from all local branch and tag refs.
    if subprocess.run([*git, "symbolic-ref", "--quiet", "HEAD"], stdout=subprocess.DEVNULL).returncode == 1:
        refs.append("HEAD")
    fields = "%H%x00%P%x00%an%x00%ae%x00%cn%x00%ce"
    commits = subprocess.check_output([*git, "log", "--no-show-signature", f"--format={fields}", *refs])
    for row in commits.decode(errors="replace").splitlines():
        oid, parents, name, author, committer_name, committer = row.split("\0")
        assert public_email(author) or approved_merge(
            git, oid, parents, name, author, committer_name, committer
        ), "Review Git commit author email"
        assert public_email(committer), "Review Git commit committer email"
    taggers = subprocess.check_output([*git, "for-each-ref", "--format=%(taggeremail:trim)", "refs/tags"])
    for email in taggers.decode(errors="replace").splitlines():
        if email:
            assert public_email(email), "Review Git annotated tag tagger email"
    print("Reachable Git identity email checks passed")


def check(root):
    wheels, sources = list(root.glob("*.whl")), list(root.glob("*.tar.gz"))
    assert len(wheels) == len(sources) == 1, "Use a directory containing exactly one release"
    with zipfile.ZipFile(wheels[0]) as archive:
        names = archive.namelist()
        assert all(f"landsat_grits/web/{name}" in names for name in ("app.js", "style.css", "index.html"))
        assert any(name.endswith("/licenses/LICENSE") for name in names)
        assert "landsat_grits/grid_source.py" in names
        for name in names:
            check_public_path(name.removeprefix("landsat_grits/"))
            check_public_text(name, archive.read(name))
    with tarfile.open(sources[0]) as archive:
        names = [name.split("/", 1)[-1] for name in archive.getnames()]
        for required in ("LICENSE", "NOTICE.md", "README.md", "README.zh-CN.md", "assets/logo.svg",
                         *PUBLIC_SKILLS, "tooling/release/github-web-flow.gpg",
                         "examples/offline_demo.py",
                         "tests/test_offline_demo.py", "tooling/release/smoke_installed.py",
                         "docs/USAGE.md", "tooling/validation/download.py",
                         "tooling/validation/prepare_pilot.py",
                         "tooling/validation/verify_full_tile.py",
                         "tooling/validation/append_second_path.py"):
            assert required in names, required
        for member in archive.getmembers():
            check_public_path(member.name.split("/", 1)[-1])
            if member.isfile():
                check_public_text(member.name, archive.extractfile(member).read())
            elif member.issym() or member.islnk():
                check_public_text("sdist link target", member.linkname.encode())
    print("Release content checks passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, nargs="?", help="Directory with one wheel and one sdist")
    parser.add_argument("--git-index", type=Path, help="Scan the staged public source tree and its ignore policy")
    parser.add_argument("--git-history", type=Path, help="Check raw author, committer and annotated tagger emails")
    args = parser.parse_args()
    if not __debug__:
        parser.error("run release checks without Python optimization; the checks use assertions")
    if args.directory is None and args.git_index is None and args.git_history is None:
        parser.error("provide a distribution directory, --git-index or --git-history")
    try:
        if args.git_index is not None:
            check_index(args.git_index)
        if args.git_history is not None:
            check_history(args.git_history)
        if args.directory is not None:
            check(args.directory)
    except (AssertionError, ValueError) as error:
        parser.exit(1, f"{error}\n")
