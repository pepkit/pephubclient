<h1 align="center">PEPHubClient</h1>

> [!WARNING]
> **`pephubclient` has moved into [`peppy`](https://github.com/pepkit/peppy). Version 0.7.0 is the last release of this package.**
>
> Install peppy 0.50 or newer (`pip install "peppy>=0.50.0"`) and change:
>
> | Before | Now |
> |---|---|
> | `from pephubclient import PEPHubClient` | `from peppy.pephubclient import PEPHubClient` |
> | `from pephubclient.helpers import ...` | `from peppy.pephubclient.helpers import ...` |
> | `phc login`, `phc pull`, `phc push` | `peppy phc login`, `peppy phc pull`, `peppy phc push` |
>
> Both use the same sign-in file, so you do not need to sign in again.
> Please report issues in the [peppy repository](https://github.com/pepkit/peppy/issues).

[![PEP compatible](https://pepkit.github.io/img/PEP-compatible-green.svg)](https://pepkit.github.io)
![Run pytests](https://github.com/pepkit/pephubclient/workflows/Run%20pytests/badge.svg)
[![pypi-badge](https://img.shields.io/pypi/v/pephubclient?color=%2334D058)](https://pypi.org/project/pephubclient)
[![pypi-version](https://img.shields.io/pypi/pyversions/pephubclient.svg?color=%2334D058)](https://pypi.org/project/pephubclient)
[![Coverage](https://coverage-badge.samuelcolvin.workers.dev/pepkit/pephubclient.svg)](https://coverage-badge.samuelcolvin.workers.dev/redirect/pepkit/pephubclient)
[![Github badge](https://img.shields.io/badge/source-github-354a75?logo=github)](https://github.com/pepkit/pephubclient)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)


`PEPHubClient` is a tool to provide Python API and CLI for [PEPhub](https://pephub.databio.org).


---

**Documentation**: <a href="https://pep.databio.org/" target="_blank">https://pep.databio.org</a>

**Source Code**: <a href="https://github.com/pepkit/pephubclient" target="_blank">https://github.com/pepkit/pephubclient</a>

---

## Installation
To install `pephubclient` use this command: 
```
pip install pephubclient
```
or install the latest version from the GitHub repository:
```
pip install git+https://github.com/pepkit/pephubclient.git
```

---

### `pephubclient` features: 
1) `push` (upload) projects)
2) `pull` (download projects)

Additionally, our client supports pephub authorization.
The authorization process is based on pephub device authorization protocol.
To upload projects or to download private projects, user must be authorized through pephub.

If you want to use your own pephub instance, you can specify it by setting the `PEPHUB_BASE_URL` environment variable.
e.g. `export PEPHUB_BASE_URL=https://pephub.databio.org/` (This is the original pephub instance)

To login, use the `login` argument; to logout, use `logout`.

`login` accepts two optional arguments:
- `--token` — register a JWT token directly, skipping the browser device-code flow.
- `--url` — base URL of the pephub instance to authenticate against (overrides `PEPHUB_BASE_URL` for this login).

e.g. `phc login --token <JWT> --url https://pephub.databio.org/`

Credentials are cached in `$PH_HOME/jwt.toml`, which stores the token, its refresh token and its base URL.
`PH_HOME` defaults to `~/.pephubclient/`; set the `PH_HOME` environment variable to use a different directory.
When the token expires, pephubclient renews it with the refresh token. If that fails, run `phc login` again.
`phc logout` revokes the sign-in and deletes the file.

## Limits

PEPhub limits how many API calls one caller can make.
pephubclient works without signing in, but anonymous calls are limited per IP address.
`phc login` raises your limits and gives access to your namespace.

pephubclient paces itself to stay under the per-minute limits: about 50 calls a minute, or 250 when signed in. A longer loop slows down instead of failing.
It cannot see calls from your other jobs, so you can still reach a limit.

When you reach a limit, PEPhub answers `429 Too Many Requests` and says how many seconds to wait.
If the wait is a minute or less, pephubclient waits and tries again, up to three times.
Otherwise it stops with a `RateLimitError` that carries PEPhub's message and `retry_after` (seconds); the `phc` commands print the message.

See [PEPhub API limits](https://pep.databio.org/pephub/user/limits/) for the numbers.

----
```text
$ phc --help
                                                                                                                   
 Usage: pephubclient [OPTIONS] COMMAND [ARGS]...                                                                   
                                                                                                                   
╭─ Options ───────────────────────────────────────────────────────────────────────────────────────────────────────╮
│ --version             -v                                                                                        │
│ --install-completion            Install completion for the current shell.                                       │
│ --show-completion               Show completion for the current shell, to copy it or customize the              │
│                                 installation.                                                                   │
│ --help                          Show this message and exit.                                                     │
╰─────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
╭─ Commands ──────────────────────────────────────────────────────────────────────────────────────────────────────╮
│ login               Login to PEPhub                                                                             │
│ logout              Logout                                                                                      │
│ pull                Download and save project locally.                                                          │
│ push                Upload/update project in PEPhub                                                             │
╰─────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
```

```text
$ phc pull --help
                                                                                                                   
 Usage: pephubclient pull [OPTIONS] PROJECT_REGISTRY_PATH                                                          
                                                                                                                   
 Download and save project locally.                                                                                
                                                                                                                   
╭─ Arguments ─────────────────────────────────────────────────────────────────────────────────────────────────────╮
│ *    project_registry_path      TEXT  [default: None] [required]                                                │
╰─────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
╭─ Options ───────────────────────────────────────────────────────────────────────────────────────────────────────╮
│ --force    --no-force      Overwrite project if it exists. [default: no-force]                                  │
│ --help                     Show this message and exit.                                                          │
╰─────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
```

```text
$ phc push --help
                                                                                                                   
 Usage: pephubclient push [OPTIONS] CFG                                                                            
                                                                                                                   
 Upload/update project in PEPhub                                                                                   
                                                                                                                   
╭─ Arguments ─────────────────────────────────────────────────────────────────────────────────────────────────────╮
│ *    cfg      TEXT  Project config file (YAML) or sample table (CSV/TSV)with one row per sample to constitute   │
│                     project                                                                                     │
│                     [default: None]                                                                             │
│                     [required]                                                                                  │
╰─────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
╭─ Options ───────────────────────────────────────────────────────────────────────────────────────────────────────╮
│ *  --namespace                        TEXT  Project namespace [default: None] [required]                        │
│ *  --name                             TEXT  Project name [default: None] [required]                             │
│    --tag                              TEXT  Project tag [default: None]                                         │
│    --force         --no-force               Force push to the database. Use it to update, or upload project.    │
│                                             [default: no-force]                                                 │
│    --is-private    --no-is-private          Upload project as private. [default: no-is-private]                 │
│    --help                                   Show this message and exit.                                         │
╰─────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯

```