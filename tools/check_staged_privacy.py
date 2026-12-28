"""Inspect staged blobs locally. Report categories only, never paths or matches."""
from pathlib import PurePosixPath
import re
import subprocess
import sys

# New binaries and exports require a separate review before changing this policy.
PRIVATE_SUFFIXES = frozenset("""
.arw .cr2 .cr3 .nef .dng .orf .raf .rw2 .pef .srw .raw .xmp .jpg .jpeg
.heic .heif .tif .tiff .png .webp .db .sqlite .sqlite3 .log .jsonl .csv
.zip .7z .rar .pem .pfx .key
""".split())
PATTERNS = {
    "local-path": r"(?i)(?:[a-z]:[\\/]+users[\\/]+|(?<![\w/])/(?:home|users)/)[^/\\\s]+",
    "camera-name": r"(?i)(?<!\w)_?(?:dsc|img|dscf|mg)[_-]?\d{4,}",
    "private-link": r"(?i)https?://(?:drive\.google\.com|docs\.google\.com|chatgpt\.com/c|claude\.ai/chat)/",
    "contact": r"(?i)[\w.+-]{1,64}@(?!example\.(?:invalid|org|com)\b)[\w.-]{1,128}\.[a-z]{2,}",
    "record-id": r"(?i)\b[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}\b|"
                 r"""(?:\b(?:run|asset|session|job|folder)[_-]?id['"\s:=]+[0-9a-f]{8,}\b)""",
    "credential": r"gh[pousr]_[\w]{20,}|github_pat_[\w]{20,}|sk-[\w-]{20,}|"
                  r"AKIA[A-Z0-9]{16}|-----BEGIN (?:\w+ )?PRIVATE KEY-----",
}
RULES = {label: re.compile(pattern) for label, pattern in PATTERNS.items()}
MAX_BYTES = 4 * 1024 * 1024


def git(*args):
    return subprocess.check_output(["git", *args], stderr=subprocess.DEVNULL, timeout=30)


def risks(name, data):
    path = PurePosixPath(name.casefold())
    if (path.suffix in PRIVATE_SUFFIXES or path.name == ".env"
            or (path.name.startswith(".env.") and path.name != ".env.example")
            or re.search(r"\.(?:db|sqlite3?)-(?:wal|shm|journal)$", path.name)):
        return {"private-file"}
    if len(data) > MAX_BYTES or b"\0" in data or data.startswith(b"version https://git-lfs.github.com/spec/"):
        return {"binary-or-large"}
    try:
        text = data.decode("utf-8")
    except UnicodeError:
        return {"unknown-encoding"}
    return {label for label, rule in RULES.items() if rule.search(name) or rule.search(text)}


def check():
    # Raw records identify the index blob even if the working copy has changed.
    raw = git("diff", "--cached", "--raw", "-z", "--no-abbrev", "--no-renames",
              "--no-ext-diff", "--no-textconv", "--diff-filter=d")
    fields = raw.split(b"\0")
    if fields.pop() or len(fields) % 2:
        raise ValueError("invalid index records")
    blocked = 0
    for i in range(0, len(fields), 2):
        _, mode, _, oid, status = fields[i].split()
        name = fields[i + 1].decode("utf-8")
        if status not in (b"A", b"M", b"T") or mode not in (b"100644", b"100755"):
            flags = {"unresolved-or-special"}
        elif int(git("cat-file", "-s", oid.decode())) > MAX_BYTES:
            flags = {"binary-or-large"}
        else:
            flags = risks(name, git("cat-file", "blob", oid.decode()))
        if flags:
            blocked += 1
            print(f"Staged file #{i // 2 + 1}: {', '.join(sorted(flags))}")
    print(f"Privacy scan: {len(fields) // 2} staged files, {blocked} flagged. Review manually.")
    return int(bool(blocked))


if __name__ == "__main__":
    try:
        sys.exit(check())
    except (ValueError, OSError, subprocess.SubprocessError):
        print("Privacy scan incomplete. Check the repository and index.", file=sys.stderr)
        sys.exit(2)
