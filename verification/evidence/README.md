# Evidence

Copy `TEMPLATE.md` to a file ending in `.local.md` in this directory, for example `phase-01.local.md`.

Those local files are gitignored. If you paste a secret by mistake, it stays out of `git status` as long as you did not force-add it. Do not commit evidence that contains passwords, tokens, or agent secrets.

A redacted note you intentionally commit belongs in a path you add yourself, not in a rename that sneaks past the ignore rule. Prefer keeping notes local.
