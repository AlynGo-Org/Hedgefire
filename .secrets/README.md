# Secrets inventory

Documents what each sensitive value is and where it is used. Never put a value here.

| Key | File | Purpose | Used by | Owner |
| --- | --- | --- | --- | --- |
| Identity terms | `identity-terms.txt` | Personal and machine identifiers that must never appear in a tracked file, the Git history, the deployed mod or a release. One term per line; `#` starts a comment; matching ignores case and covers UTF-8 and UTF-16LE. | `scripts/check-identity.py`, `scripts/manage.py check`, `scripts/release.py` | Project owner |

The expected shape is in `identity-terms.example.txt`. Only this README and `*.example.*` files are
tracked; everything else in this folder is git-ignored.
