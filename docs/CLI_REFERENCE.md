# URTC-UPDATER — CLI Reference

`urtc-updater` defaults to a windowed Qt Quick GUI. Passing `--cli` switches
to the headless argparse CLI documented here, before the optional desktop
runtime is imported, so `--cli` mode works on a genuinely headless machine with
no Qt/PySide6 desktop runtime installed and no display. The `-h` blocks below
are the real help text of the installed CLI; the sample outputs after them are
illustrative of the shape, with made-up project names and versions.

## Usage

```
$ urtc-updater --cli -h
usage: urtc-updater --cli [-h] [--version]
                          {status,install,update,check,clean-backups,restore-backup,security,evidence,package,firmware,compat,doctor} ...

Detects, installs, and manually updates the URTC ecosystem's own repositories
on this machine.

positional arguments:
  {status,install,update,check,clean-backups,restore-backup,security,evidence,package,firmware,compat,doctor}
    status              Show what's installed, its version, and the latest
                        GitHub version of every project.
    install             Clone and build ONE project that isn't installed yet.
    update              Pull and rebuild ONE project that's already installed.
    check               Notify only: list what could be updated and change
                        nothing (exit code 10 when something can, 11 when
                        something could not be checked).
    clean-backups       Remove kept previous installations (and leftover
                        staging folders) beyond the newest N per project.
    restore-backup      Put the newest kept previous installation of ONE
                        project back in place (the current one is kept too).
    security            Show or change the security options: require signed
                        commits, ask before the build check (both on by
                        default; turning one off asks first).
    evidence            Verify the hash chain of the evidence log, optionally
                        exporting it as one JSON file.
    package             Install a program from the signed package of its
                        release (list, check, install, rollback).
    firmware            Check the release signature of a firmware image and
                        offer to open the Flasher with it (check, open).

options:
  -h, --help            show this help message and exit
  --version             show program's version number and exit
```

```
$ urtc-updater --cli --version
urtc-updater <version>
```

`install`/`update` are deliberately separate from `status` and always
take one explicit project name — there is no "update everything". A
fleet of real robots is not something to leave auto-updating
unattended: `status` shows what's outdated, a human picks what to
actually touch.

## Commands

### `status [--workspace PATH] [--offline] [--notes] [--json] [--profile NAME]`

```
$ urtc-updater --cli status -h
usage: urtc-updater --cli status [-h] [--workspace WORKSPACE] [--offline]
                                 [--notes] [--json] [--profile PROFILE]

options:
  -h, --help            show this help message and exit
  --workspace WORKSPACE
                        Workspace root to scan (default: this tool's own
                        parent directory).
  --offline             Skip the GitHub check - local state only.
  --notes               Also print each project's real notes (family/parent,
                        what's actually implemented, tech) below the table.
  --json                Machine-readable JSON instead of the human-readable
                        table (ignores --notes).
  --profile PROFILE     Only the projects of this station profile (default:
                        the profile selected in the settings).
```

Scans `--workspace` (or this tool's own parent directory by default) for
sibling folders that expose a valid `urtc.project.json` — a folder
name alone is never enough to join the ecosystem — and, unless
`--offline`, checks each one's real published version on GitHub too.

For an installed project whose version equals GitHub's, `status` also runs one
`git ls-remote` against its `origin` and compares commits: the state is
`NEW COMMITS` when the remote has commits the checkout does not contain (the
version only moves on a release build, so a fix can be published without a
version change). `--json` adds `commit_state` to each project and
`new_commits_count` to the summary.

```
$ urtc-updater --cli status --workspace /path/to/workspace --offline
Workspace root: /path/to/workspace
(--offline: not checking GitHub - showing local state only)
PROJECT         MATURITY     ROLE      STACK       LOCAL     GITHUB    STATE
----------------------------------------------------------------------------
DEMO-PROJECT-A  functional   service   python      1.2.3     -         installed (not checked)

1/1 installed, 0 outdated (GitHub not checked)
```

If a project's manifest asks (`min_common`) for a newer version of `URTC-COMMON` than the installed one, `status` prints a warning on the error stream and, with `--json`, lists it under `common_notices`; nothing is held back. Set `URTC_UPDATER_MIN_COMMON=off` (or `min_common_check` in the settings file) to silence it. See `docs/UPDATER_CORE.md`.

### `install <PROJECT-NAME> [--workspace PATH] [--no-build] [--profile NAME] [--require-signed|--no-require-signed] [--confirm-build|--no-confirm-build] [--yes]`

```
$ urtc-updater --cli install -h
usage: urtc-updater --cli install [-h] [--workspace WORKSPACE] [--no-build]
                                  [--profile PROFILE]
                                  [--accept-unavailable-validation]
                                  [--require-signed | --no-require-signed]
                                  [--confirm-build | --no-confirm-build]
                                  [--yes]
                                  project

positional arguments:
  project               Exact project name (see `status` for the full list).

options:
  -h, --help            show this help message and exit
  --workspace WORKSPACE
                        Workspace root (default: this tool's own parent
                        directory).
  --no-build            Clone only - skip running the project's own build
                        script.
  --profile PROFILE     Refuse a project outside this station profile.
  --accept-unavailable-validation
                        Go on when the project's build check says it cannot
                        validate here (a missing tool). Without this flag such
                        an install is refused.
  --require-signed      Refuse a candidate commit that has no valid GPG or SSH
                        signature (the default; also
                        URTC_UPDATER_REQUIRE_SIGNED=1 or the saved setting).
  --no-require-signed   Install an unsigned commit with a warning in this run,
                        the previous behaviour (a warning is shown when the
                        saved setting requires signatures).
  --confirm-build       Ask before the build check of the candidate runs,
                        showing its commit, author, signature and changed
                        build files (the default; also
                        URTC_UPDATER_CONFIRM_BUILD=1 or the saved setting).
  --no-confirm-build    Do not ask before the build check in this run, the
                        previous behaviour (a warning is shown when the saved
                        setting asks).
  --yes, -y             Answer yes to the question before the build check
                        without asking, for scripts (also
                        URTC_UPDATER_ASSUME_YES=1 or the setting
                        assume_yes_without_asking). Without it, a run with no
                        terminal and no window builds nothing.
```

`git clone`s the named project into `--workspace`, then runs its own
`build-test.sh`/`.bat` unless `--no-build` is given. A project name that
doesn't expose a valid manifest on GitHub is a real, reported failure —
never a silent no-op:

```
$ urtc-updater --cli install NOT-A-REAL-PROJECT
Unknown ecosystem project: 'NOT-A-REAL-PROJECT'
The project must expose a valid urtc.project.json on GitHub.
$ echo $?
1
```

### `update <PROJECT-NAME> [--workspace PATH] [--no-build] [--profile NAME] [--preview] [--require-signed|--no-require-signed] [--confirm-build|--no-confirm-build] [--yes]`

```
$ urtc-updater --cli update -h
usage: urtc-updater --cli update [-h] [--workspace WORKSPACE] [--no-build]
                                 [--profile PROFILE] [--preview]
                                 [--accept-unavailable-validation]
                                 [--require-signed | --no-require-signed]
                                 [--confirm-build | --no-confirm-build]
                                 [--yes]
                                 project

positional arguments:
  project               Exact project name (see `status` for the full list).

options:
  -h, --help            show this help message and exit
  --workspace WORKSPACE
                        Workspace root (default: this tool's own parent
                        directory).
  --no-build            Pull only - skip running the project's own build
                        script.
  --profile PROFILE     Refuse a project outside this station profile.
  --preview             Show the candidate commit, its author, signature state
                        and the build/tool files it changes, then stop without
                        updating.
  --accept-unavailable-validation
                        Go on when the project's build check says it cannot
                        validate here (a missing tool). Without this flag such
                        an install is refused.
  --require-signed      Refuse a candidate commit that has no valid GPG or SSH
                        signature (the default; also
                        URTC_UPDATER_REQUIRE_SIGNED=1 or the saved setting).
  --no-require-signed   Install an unsigned commit with a warning in this run,
                        the previous behaviour (a warning is shown when the
                        saved setting requires signatures).
  --confirm-build       Ask before the build check of the candidate runs,
                        showing its commit, author, signature and changed
                        build files (the default; also
                        URTC_UPDATER_CONFIRM_BUILD=1 or the saved setting).
  --no-confirm-build    Do not ask before the build check in this run, the
                        previous behaviour (a warning is shown when the saved
                        setting asks).
  --yes, -y             Answer yes to the question before the build check
                        without asking, for scripts (also
                        URTC_UPDATER_ASSUME_YES=1 or the setting
                        assume_yes_without_asking). Without it, a run with no
                        terminal and no window builds nothing.
```

Fetches the remote candidate, validates its repository-owned
`urtc.project.json` before modifying the checkout, rejects a candidate
whose semantic version is lower than the installed manifest (a candidate with
the same version and new commits is accepted), then builds and verifies it in
an isolated staging clone and promotes it with two directory renames; the
previous installation is kept as `<name>.backup-<8 hex digits>`. With
`--no-build` it performs a plain `git merge --ff-only` instead. The preflight
is deliberately manifest-based: a reachable Git commit is not automatically a
safe ecosystem update. `--ff-only` is deliberate and load-bearing: **a healthy
local checkout is never replaced**. A real local edit (this tool is meant to
also run on a developer machine) or a diverged branch makes the update fail
loudly — never a silent reset or a discarded change:

```
$ cd /path/to/workspace/SOME-PROJECT && git log --oneline -1
a1b2c3d local work in progress
$ urtc-updater --cli update SOME-PROJECT
FAIL /path/to/workspace/SOME-PROJECT has uncommitted change(s) to real tracked file(s): ... - refusing to update; ...
$ cd /path/to/workspace/SOME-PROJECT && git log --oneline -1
a1b2c3d local work in progress   # unchanged
```

(Exercised for real in `tests/test_install.py`'s
`test_diverged_pull_fails_without_resetting_local_checkout`: a real
diverged git history is built, the fast-forward is proven to fail, and
`HEAD`/file content are proven byte-for-byte unchanged afterward. The separate
`test_refuses_a_remote_manifest_version_lower_than_the_installed_version`
proves that an otherwise fast-forwardable downgrade leaves `HEAD` unchanged.)

`--preview` looks before approving: it fetches the candidate and prints its
commit, author, the installed and candidate versions, the signature state under
the current policy, and which build or tool files (`build-test.*`, `build*.sh`,
`build*.bat`, `tools/`, `scripts/`) it changes — then stops without modifying
the checkout.

An update is also refused when the new version brings a file where you have an ignored one of your own (the message names it), and a folder you replaced with a symbolic link or a junction is still a link afterwards. A first installation that is declined or does not pass its build check is not left installed.

After a successful update the newest 2 previous installations of that project
are kept (the `backups_to_keep` setting changes the number) and older ones are
removed.

### `check [--workspace PATH] [--notify] [--quiet] [--profile NAME]`

```
$ urtc-updater --cli check -h
usage: urtc-updater --cli check [-h] [--workspace WORKSPACE] [--notify]
                                [--quiet] [--profile PROFILE]

options:
  -h, --help            show this help message and exit
  --workspace WORKSPACE
                        Workspace root (default: this tool's own parent
                        directory).
  --notify              Also show a desktop notification when updates are
                        available.
  --quiet               Print nothing when everything is up to date.
  --profile PROFILE     Only the projects of this station profile.
```

Notify only: lists the installed projects that GitHub has a newer version of,
or new commits at the same version, and **changes nothing**. It exits with
`10` when something can be updated, so a scheduled task (cron, Task Scheduler)
can notify a person while the rule that nothing is updated without approval
stays intact. `--notify` also shows a desktop notification (`notify-send` on
Linux, `osascript` on macOS, a PowerShell balloon on Windows).

It never says "up to date" about something it did not check: when GitHub does not answer for a project, its commits cannot be compared or its manifest is unreadable, and nothing else is pending, the projects are listed under `Could not be checked:` and the exit code is `11`.

### `clean-backups [--workspace PATH] [--keep N] [--dry-run]`

```
$ urtc-updater --cli clean-backups -h
usage: urtc-updater --cli clean-backups [-h] [--workspace WORKSPACE]
                                        [--keep KEEP] [--dry-run]

options:
  -h, --help            show this help message and exit
  --workspace WORKSPACE
                        Workspace root (default: this tool's own parent
                        directory).
  --keep KEEP           Previous installations to keep per project (default:
                        0).
  --dry-run             Only list what would be removed.
```

Removes the kept previous installations (`<name>.backup-<8 hex digits>`) beyond
the newest `N` of each project, and every hidden staging folder
(`.<name>.update-…`, `.<name>.clone-…`) that a run which died left behind. It
holds the workspace lock, so it can never run under an install, and first heals
any promotion that was interrupted.

### `restore-backup <PROJECT-NAME> [--workspace PATH] [--backup FOLDER] [--list]`

```
$ urtc-updater --cli restore-backup -h
usage: urtc-updater --cli restore-backup [-h] [--workspace WORKSPACE]
                                         [--backup BACKUP] [--list]
                                         project

positional arguments:
  project               Exact project name.

options:
  -h, --help            show this help message and exit
  --workspace WORKSPACE
                        Workspace root (default: this tool's own parent
                        directory).
  --backup BACKUP       Folder name of the backup to restore (default: the
                        newest).
  --list                Only list the kept previous installations of the
                        project.
```

Puts a kept previous installation back in place with the same guarantees as an
update: the installation being replaced is itself kept (as a new backup, so the
swap can be undone), nothing is deleted, a failure between the two renames puts
the original back, and the program running right now is never replaced.

### `security [--require-signed on|off] [--confirm-build on|off] [--yes]`

Shows the two security options, or saves them in the settings file. Both are **on by default** (a fresh install is the safe one; lowering a protection is a choice):

```text
$ urtc-updater --cli security
Require signed commits:           on (saved)  on (in force now)
Ask before the build check:       on (saved)  on (in force now)
Answer yes without asking:        off (settings key assume_yes_without_asking, for machines with no window and no terminal)
Both are on by default. Environment: URTC_UPDATER_REQUIRE_SIGNED, URTC_UPDATER_CONFIRM_BUILD, URTC_UPDATER_ASSUME_YES (1 or 0).
```

- *Require signed commits*: the candidate commit must carry a valid GPG or SSH signature before its manifest is read or anything in it is built.
- *Ask before the build check*: after the candidate is fetched and validated, the project, commit, author, signature and the build or tool scripts that changed are shown, and nothing is run until the answer is yes. In a terminal the question is `Run the build check? [y/N]`; the window shows a dialog. With no terminal and no window the run **fails closed**: the build check is not run, nothing is installed or updated (exit `1`) and the message says how to answer. Unattended runs (a scheduled update, a script) have three explicit ways to answer yes: `--yes`, `URTC_UPDATER_ASSUME_YES=1`, or the setting `assume_yes_without_asking: true` in the settings file (off by default; `URTC_UPDATER_ASSUME_YES=0` cancels it for one run). With signed commits required, an unsigned candidate is refused before anything is read; to install from a repository whose commits are not signed, add `--no-require-signed` for one run or set `signature_policy` to `warn`.

To go back to the previous behaviour, set `signature_policy` to `warn` and `confirm_before_build` to `false` in the settings file, or use `urtc-updater --cli security --require-signed off --confirm-build off` (it asks first), or the Security button of the window (it asks first as well).

Saving a **lower** level than the saved one (turning an option off) prints a warning and asks `Turn it off anyway? [y/N]`; without a terminal it needs `--yes` and otherwise changes nothing (exit `1`). The same flags exist on `install` and `update` for one run (`--require-signed` / `--no-require-signed`, `--confirm-build` / `--no-confirm-build`, `--yes`); they win over the settings and the environment variables, and a run that turns off a protection that the saved settings have on says so on standard error.

### `package {list|check|install|rollback} [APP] [--file FILE] [--yes]`

Installs a URTC program from the signed package its release carries (a `.zip`, or a `.tar.gz` outside Windows) instead of a clone and a build. `APP` is one of `urtc-flasher`, `urtc-tester` and `urtc-updater`.

```text
$ urtc-updater --cli package list
$ urtc-updater --cli package check urtc-flasher
$ urtc-updater --cli package install urtc-flasher
$ urtc-updater --cli package install urtc-flasher --file urtc-flasher-<version>-<platform>.zip
$ urtc-updater --cli package rollback urtc-flasher
```

- `list` shows the installed version and the kept releases of every program.
- `check` asks GitHub once whether a newer package exists and exits `10` when it does.
- `install` downloads the package of the latest release (or reads `--file`, with its `.sha256` and `.sig` next to it, and uses no network), checks it, shows the version and the notes and waits for a yes in the terminal (`--yes` answers it, for scripts).
- `rollback` points the program back to its previous release.

The rules are those of the programs that update themselves: only a strictly higher version, only the download hosts of GitHub, the announced size and SHA-256, the Ed25519 signature of the key of the releases pinned in this tool, a safe extraction, two releases kept and a rollback. A package that fails a check is deleted and nothing is installed. The programs live under `URTC_UPDATE_ROOT` (or the data folder of the person), one folder per program. Exit code `1` when a check fails or the network or the disk does.

The package of this program (`urtc-updater`) is made like the others: `.github/workflows/package-build.yml` (started by hand) builds `urtc-updater-<version>-windows-x64.zip` and `urtc-updater-<version>-linux-x64.tar.gz`, `-linux-arm64.tar.gz` and `-macos-arm64.tar.gz` with `tools/make_release_package.py`, and each one is released with its `.sha256` and `.sig`. The package holds the source of the program and a start file (`run_urtc_updater.py`); it needs a Python 3.10 or newer.

### `firmware {check|open} IMAGE [--yes]`

Checks a firmware image of a release and offers to open the installed Flasher with it already selected.

```text
$ urtc-updater --cli firmware check URTC_MAIN_FIRMWARE_v<version>.bin
$ urtc-updater --cli firmware open URTC_MAIN_FIRMWARE_v<version>.bin
```

- Both read `<IMAGE>.sig` next to the image: the Ed25519 signature, by the key of the releases pinned in this tool, over the name of the file and its SHA-256. A file that is not a `.bin`, an image with no signature, with an unreadable one or with one that does not match is refused (exit code `1`, `FIRMWARE=FAIL <code>`), and nothing is started.
- `open` shows the size and SHA-256, then asks `Open the Flasher with ... selected? [y/N]` (`--yes` answers it, for scripts; without a terminal and without `--yes` nothing is started). It starts the Flasher installed with `package install urtc-flasher` as `--firmware IMAGE`.
- The Flasher only selects the file. This tool never writes to a board: you connect an adapter, choose the options and confirm the update in the Flasher, which checks the image again.
- The same two steps are in the window: the Firmware button asks for the image (a box with a chooser), checks the signature on request and opens the Flasher with the image selected, in the eight languages. The window never writes to a board either.

### `firmware sync [--workspace PATH] [--dry-run] [--yes] [--option on|off]`

Brings the firmware of the tool head repository to the Flasher: after `update URTC`, the images in `URTC/firmware` are newer than the ones `URTC-FLASHER/firmware` carries (`compat` shows it).

```text
$ urtc-updater --cli firmware sync --dry-run
$ urtc-updater --cli firmware sync
$ urtc-updater --cli firmware sync --option on
```

- It takes the newest image of each kind (main and slave, application and bootloader) with the files that travel with it (`.sig`, `.sha256`, `.manifest.json` and their signatures) and the set manifest. The set goes as a whole or not at all: if the release signature of one of those images does not match the key of the releases pinned in this tool, it is said so (`refused (its release signature is not valid)`), nothing is copied (no other image and not the set manifest) and everything the Flasher already carries stays where it is.
- It shows what it would do and asks `Copy the firmware of URTC into URTC-FLASHER? [y/N]` (`--yes` answers it, for scripts; without a terminal and without `--yes` nothing is copied; `--dry-run` only shows). The images that are replaced are not deleted: they are moved to `.urtc-updater/firmware-replaced/<time>` of the workspace. Every file is first written next to its final name, and only when all of them are there are the old images moved and the new ones renamed, so a file that cannot be written changes nothing. Exit code `1` when nothing could be copied (the Flasher or the firmware folder is missing, an image is refused, the Flasher already carries a newer image of a kind than the tool head repository, or the answer was no).
- Every decision is recorded: a copy, a refusal (answering no) and a failure add a line to the evidence file of the workspace (`.urtc-updater/evidence.jsonl`, hash chained like the lines of an update, project `URTC-FLASHER firmware`) with what was copied and what was kept; a dry run records nothing.
- The option is OFF by default. `--option on` saves it (`--option off` switches it off again; `URTC_UPDATER_SYNC_FIRMWARE=1` does it for one run): with it on, an `update URTC` ends with this same offer, which is always a question. Nothing is written to a board: the Flasher checks every image again before it flashes.

### `compat [--workspace PATH] [--json] [--language NAME]`

Compares the projects found in the workspace with the compatibility matrix of the release this program carries: each one is shown as released, newer, older, not installed or of unknown version, with the copy of the shared code it carries, and the firmware that URTC-FLASHER and URTC-WEB-STUDIO bundle is compared with the firmware of the tool head repository. It only reads manifests and file names: it changes nothing and does not use the network. `--json` prints the same result as data; `--language` picks one of the eight languages of the table.

### `doctor [--workspace PATH] [--probe] [--json] [--language NAME]`

One report on this computer for the family. It lists the tools (git, the ARM toolchain, a C compiler for the firmware tests, Node.js, PySide6 and pyserial, each with its version), the serial ports that could be an SLCAN adapter (by USB identifier or by the words of the description), the installed projects against the compatibility matrix with the firmware that the Flasher and the web studio carry, and whether the firmware of the Flasher is behind the URTC repository.

```text
$ urtc-updater --cli doctor
$ urtc-updater --cli doctor --probe --language portuguese
$ urtc-updater --cli doctor --json
```

- It reads. A serial port is opened only with `--probe`, and then the only thing written is the SLCAN version query (`V`): the channel is not opened and no frame goes to the bus. The same query goes to every `socket://` board named in `URTC_VIRTUAL_PORT`. A port that answers is reported as an adapter, one that does not as "may not be an SLCAN adapter or in use", one that cannot be opened as busy.
- What it looks for (the USB identifiers of adapters, the words of the descriptions, the speed and time of the query, the names of the programs) is in `src/urtc_updater/doctor.json`.
- Exit code `1` when git is missing, `2` when the workspace cannot be read; anything else it finds (a missing toolchain, no adapter, a project at another version) is a warning or information, not an error. The window has the same report in the Doctor button, with the probe, the switch of the offer to bring the firmware to the Flasher after an update of URTC (off by default) and the button that asks the question.

### `evidence [--workspace PATH] [--export FILE] [--export-common FILE] [--history FOLDER [--json]]`

```
$ urtc-updater --cli evidence -h
usage: urtc-updater --cli evidence [-h] [--workspace WORKSPACE]
                                   [--export FILE] [--export-common FILE]
                                   [--history FOLDER] [--json] [--sign]
                                   [--verify FILE] [--public-key HEX]

options:
  -h, --help            show this help message and exit
  --workspace WORKSPACE
                        Workspace root (default: this tool's own parent
                        directory).
  --export FILE         Write the entries and the verification result to FILE.
  --export-common FILE  Write the attempts as urtc-evidence/1 records (one
                        JSON document per line), the shape the flasher and the
                        tester use.
  --history FOLDER      List the urtc-evidence/1 records of FOLDER (flasher,
                        tester and updater alike), newest first, checking each
                        one: a record edited after it was written is listed as
                        NOT VALID and the exit status is 1. Reads only.
  --json                With --history or --verify: print the list with its
                        summary as one JSON document.
  --sign                With --export-common: sign every record with the
                        Ed25519 key of the user (also on with "sign_evidence":
                        true in the settings; off by default). The key is made
                        on first use, never printed; if it cannot be used
                        nothing is written.
  --verify FILE         Check ONE .json or .jsonl file of urtc-evidence/1
                        records offline (a file somebody handed over, or one
                        written with --export-common --sign), with the same
                        report and exit status as --history; --public-key
                        tells a signature by another key apart.
  --public-key HEX      With --history or --verify: the public key (64
                        hexadecimal digits) you trust; a signature by another
                        key fails the status. It wins over the trusted_keys of
                        the settings.
```

`--export-common FILE --sign` writes the attempts as evidence records each signed with the Ed25519 key of the user (the file named by `record_key_file` in the settings, else `~/.urtc-keys/records_ed25519.key` or the file of `URTC_RECORD_KEY_FILE`); `"sign_evidence": true` in the settings does the same without the flag, and anything other than the plain value `true` keeps it off. The digest of a record shows it was not edited; the signature shows whose key wrote it. If the key cannot be read or made the command exits `2` and **writes no file**, so an unsigned file never passes for a signed one. `--verify FILE` checks such a file anywhere, with no workspace and no network: the digest of every record, the signature of every signed one, and with `--public-key HEX` (or the `trusted_keys` of the settings) whose key it is; exit `1` when a record or a signature fails.

`--history FOLDER` does not read the evidence log of the workspace: it is the one
view of the `.json` and `.jsonl` records that any of the programs wrote into a
folder (`--export-common` writes this updater's own attempts in that shape).
Exit `0` when every record is valid, `1` when one fails its check, `2` when the
folder does not exist. The update reports of the flasher and the result records of
the tester that share the folder are not evidence: they are recognized by their
shape, counted apart as "other records" and listed by name and type (`others` with
`--json`), never as NOT VALID, and they do not make the command fail.

**Trusting keys by name.** A reader keeps a **trust store** in its configuration: `"trusted_keys": {"alias": "<public key, 64 hexadecimal digits>"}` (in the updater, the saved settings). It holds public keys only, never a seed; an alias is 1 to 40 letters, digits, spaces or `._@-`, and an entry that is not a public key is left out, named in a warning without its value, and therefore not trusted. With a store the history and the report say, for a good signature, `Signed by <alias>` when the key is in the store and `Valid signature, unknown key` when it is not, and `SIGNATURE NOT VALID` when the signature fails. An unknown key is shown and does not fail the status; a signature that fails does. A public key given on the command line (`--public-key`) wins over the store: the reader said exactly which key to believe, and a signature by any other key is then `Signed by another key` and fails the status. The History window of each program has a Signature column with the same words. A signature that does not match makes the command exit `1`.

Every install, update and restore appends a line to
`<workspace>/.urtc-updater/evidence.jsonl` with the time (UTC), updater
version, host, user, project, versions and commits before and after, and the
message. Each line carries the hash of the one before it and its own hash, so
an edited, removed or reordered line is detected. `evidence` verifies the chain
(exit `1` and a `PROBLEM` line per finding when it is broken) and, with
`--export`, writes the entries and the verdict as one JSON document. With `--export-common` it writes the attempts as `urtc-evidence/1` records, one JSON document per line, the same shape the flasher writes for an update; it says how many lines it left out because they do not fit that shape.

## Settings

`~/.urtc_updater_settings.json` (written atomically) holds the remembered
choices: `lang`, `workspace_root`, `backups_to_keep` (default 2),
`signature_policy` (`require`, the default: an unsigned revision is refused; `warn`: it is installed and the steps say so; the older `require_signed_commits` key means `require` when true and `warn` when false) / `allowed_signers_file` / `trusted_signers` (a list of GPG or SSH `SHA256:` key fingerprints: only a revision signed by a listed key counts as signed; when neither it nor `allowed_signers_file` is set, the maintainer's SSH key built into the updater is the only one trusted; `[]` accepts any signature git accepts), `confirm_before_build` (`true`, the default: ask before the build check of a candidate runs; `false`: do not ask), `assume_yes_without_asking` (`false`, the default; `true`: answer yes to that question when there is no window and no terminal) and the station profiles (below). A settings file that exists but cannot be read counts as `require` (signatures required) until it is fixed or removed; saving the language does not overwrite it, and saving the security options keeps it next to the new file as `.corrupt`. Environment variables win over the file: `URTC_UPDATER_REQUIRE_SIGNED`, `URTC_UPDATER_CONFIRM_BUILD` (`1`/`0`), `URTC_UPDATER_ASSUME_YES`, `URTC_UPDATER_ALLOWED_SIGNERS`, `URTC_UPDATER_TRUSTED_SIGNERS` (fingerprints separated by commas). The build check of every project is run with `URTC_PYTHON` set to the interpreter that runs the updater (unless it is already set), and the build scripts of the URTC projects use it.

Station profiles:

```json
{
  "profiles": {"firmware-bench": {"projects": ["URTC", "URTC-FLASHER"], "allow_batch": false}},
  "profile": "firmware-bench"
}
```

A profile lists the projects a machine works with (empty or missing: all) and
whether the window's batch actions are allowed. `--profile NAME` (or the
`profile` setting) restricts `status`, `check`, `install` and `update` to it,
and the window follows the same profile. An undefined profile name is an error,
never "no restriction".

## Exit codes

`status` exits `0` (even when projects are outdated — that's informational,
not a failure), or `1` for an undefined profile. `install`/`update` exit `1` on
any real failure (unknown project, failed clone/pull, failed build script) and
`0` on success; `update --preview` exits `0` when it could describe the
candidate. `check` exits `0` when nothing can be updated, `10` when
something can and `11` when something could not be checked and nothing else is
pending. `security` and `firmware sync --option` exit `1` when the settings file
cannot be written. `clean-backups` exits `1` when another instance holds the
workspace; `restore-backup` exits `1` when it could not restore; `evidence`
exits `1` when the chain is broken; `package check` exits `10` when a newer
package exists and `package` exits `1` when a check fails.

## Time limits and cancelling

A git command is stopped after 900 seconds and a build check after 3600, together with the programs it started, and the action fails saying so. Change the limits with `git_timeout_seconds` and `build_timeout_seconds` in the settings file, or `URTC_UPDATER_GIT_TIMEOUT` and `URTC_UPDATER_BUILD_TIMEOUT`. git is run with `GIT_TERMINAL_PROMPT=0`, so it fails instead of waiting for a password. The window has a Cancel button that stops the operation in progress.

## Network resilience

Every real GitHub request `status` makes (repository listing, manifest
fetch) retries up to 3 times with backoff for a genuinely transient
network failure (DNS/timeout/connection reset). A 403 or 429 that carries a
`Retry-After` of at most 60 seconds (GitHub's secondary rate limit) is waited
out and retried too; a longer wait, the hourly rate limit and every other HTTP
answer (404, 500, ...) are final and never retried. The repository listing is
asked for with `If-None-Match` and kept in `~/.urtc_updater_repo_cache.json`:
an unchanged listing is answered with `304`, which does not count against the
hourly request quota. If the remote catalog itself is unreachable or malformed,
`status` falls back to local-only state with a `WARNING:` line instead of
crashing.

## GUI

The preferred desktop client is the Qt Quick/QML interface. It is supplied by
the optional `PySide6` extra and uses the same discovery and update services as
this CLI; see [QML Desktop GUI](QML_DESKTOP_GUI.md). `--cli` remains fully
stdlib-only for a headless machine. A Tkinter window can still appear only as a
temporary compatibility fallback when the optional Qt runtime is absent.

Running `urtc-updater` with no arguments opens the QML desktop client.
On Windows, `run-gui.vbs` is the console-free double-click launcher; bare
`run.bat` delegates to it. The client provides a filterable project table,
explicit Install/Update actions, real in-window checkpoints and a language
selector (8 languages; the CLI itself stays English-only, since it's
meant to be scripted/piped). The text of every checkpoint and failure of an
install or update is shown in the selected language. Projects at the same
version as GitHub that have new commits show as `NEW COMMITS` and offer Update.
The window keeps its newest 20 log files under `~/.urtc_updater/logs`.
