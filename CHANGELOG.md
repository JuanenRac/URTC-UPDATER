# Changelog

All notable changes to this project are documented here.

## [Unreleased]

## [0.4.2] - Honest install results, safer first installation and current shared tools

- The copies of the shared tools of URTC-DEVTOOLS are current: a check that did not run is not a pass (`build-test` ends with 75), a git that never answers no longer hangs the check of the translations, and the manifest facts read the CI workflows better.
- - The shared code and texts copied from URTC-COMMON are up to date with its latest changes.

### Added

- **Time limits and a Cancel button.** A git command is stopped after 900 seconds and a build check after 3600 (`git_timeout_seconds`, `build_timeout_seconds`, or `URTC_UPDATER_GIT_TIMEOUT` and `URTC_UPDATER_BUILD_TIMEOUT`), together with the programs it started. The window can cancel the operation in progress, and git is never left waiting for a password.

### Fixed

- **A first installation that is declined or does not pass its check is not left installed.**
- **`check` no longer says "up to date" about what it could not check:** it names the projects and exits with code 11. The window and `status` show "same version, commits not checked".
- **A folder whose manifest is damaged is listed** as installed with its manifest unreadable, with the reason, instead of disappearing.
- **"Saved" is said only when the settings were written** (security options, language, the firmware option): otherwise an error, and a non-zero exit code on the command line.
- **The window offers the firmware after updating URTC**, also when it was part of a batch; the release notes follow the selected project; a batch keeps the folder it was approved for and does the shared contracts first.
- **The fallback window can install:** it asks before the build check, shows the errors from GitHub and the new commits.
- **Opening the window from the source folder no longer clears the pending first start** of a newly installed package.
- **Accepting an update or an installation no longer depends on the version of the shared repository next to it.**
- **An update never writes over an ignored local file** that the new version brings as its own: it is refused and the file is named.
- **A folder replaced by a symbolic link or a junction is still a link after an update.**
- **The documentation and the help describe the factory values as they are:** both protections are on.

## [0.4.1] - Local work kept on update and signed releases installed

### Fixed

- **The README explains how signed releases and local work are treated on an update**, in the eight languages, and states the current number of tests (1034).

- **An update keeps your local work:** `dist/`, git settings and hooks are carried to the new copy; a checkout with stashes, unpushed commits or linked working copies is not updated.
- **Signed releases install with the default settings:** when the newest commit is not signed by a trusted key, the signed tag of the latest release is used.
- **A build check that says it was skipped is reported as unavailable**, not as failed.
- **A swap cut between the two renames is undone at the next start**, and cleaning copies never removes the only copy of a project.
- **A running program is not updated**, and what it wrote while the new copy was checked is carried too.

### Changed

- **The pictures of the window are taken again:** they showed an earlier version of the program; they are drawn by the capture tool of the repository with made-up data.

## [0.4.0] - Strict version and folder-name checks, self-update edge tests and refreshed shared modules

- **The shared copies are those of URTC-COMMON 0.3.9:** the compatibility table in `docs/` and its data in `urtc_pkg/compat.json` are copied again with the tool.

- **The README states the current number of tests:** the At a glance row and the text of the eight README files say 1022, the number the suite collects.

- **The shared evidence and update modules are refreshed:** `src/urtc_updater/urtc_pkg/evidence.py` and `src/urtc_updater/urtc_pkg/update_service.py` are copied again from URTC-COMMON with the tool, so the time, the version and the package name of an evidence record are read as plain ASCII with no trailing line break. The lock file is rewritten with them; no hand edits.

- **A version text takes plain ASCII digits only:** `Version.from_string` read each part with `int()`, which also accepts underscores (`1_0` was 10), a sign, blanks and digits of other scripts, so a text that is not a version was read as one. A part is now ASCII digits or the text is refused with the same error as before. Tests in `tests/test_version_strictness.py`, which also cover the header patterns (fewer than three groups, the optional fourth group, one line per field, the first match winning).

- **The `min_common` reader only accepts ASCII digits:** the shared `common_gate.py` matched versions with `\d`, which also takes Arabic-Indic and fullwidth digits, so a `min_common` written with them was read as a version. It now uses `[0-9]` and ends with `\Z`; the same change is in every copy of the file and the digest in the tests is updated. Test in `tests/test_common_gate.py`.

- **Discovery no longer skips a folder whose name only ends like a backup plus a line break:** the check for the updater's own `NAME.backup-<8 hex>` folders ended in `$`, which also accepts a final line break, so a real project folder named that way was left out of the workspace. It now ends in `\Z`. Test in `tests/test_workspace_safety.py`.

- **A folder name that ends in a line break is no longer taken for a kept installation or a staging folder:** the patterns that recognise `NAME.backup-<8 hex>` and `.NAME.update-<32 hex>` / `.NAME.clone-<32 hex>` ended in `$`, which also accepts a final line break, so such a folder could be listed, pruned, cleaned or restored as if the updater had made it. They now end in `\Z`. Test in `tests/test_backups.py`.

- **The shared update module is refreshed:** `urtc_pkg/self_update.py` is copied again from URTC-COMMON with the tool, so the stricter version pattern (anchored at the end of the text) and the size check (a boolean is not a size) reach this tool. The lock file is rewritten with it; no hand edits.

- **The steps of the self-update are tested at their edges:** the options and where they come from (settings, environment), the folder of the releases on each system, a listing that is cut, too big or not JSON, a download that is cut, a package that fails the check (deleted and noted), a package taken from a file with a wrong name, platform or version or without its checksum and signature, the confirmation, the first start of a new release and a pending file that cannot be removed. 40 new tests; the README says 998.

### Changed

- The copy of the compatibility table (`compat.json` and `docs/COMPATIBILITY.md`) is synced again with URTC-COMMON, so the copy check passes again.

- **The test launchers carry the licence line:** `test.sh` and `test.bat` are taken again from the shared tools, with the same header as in the other family; `tools/devtools.lock.json` holds the new hashes.

- The README now starts with the name and e-mail of the author.

- **The copies of the table of versions are current:** taken again from the shared code after the latest releases.

- **The copies of the table of versions are current:** taken again from the shared code after the latest releases.

- **The copies of the table of versions are current:** taken again from the shared code after the latest releases.

## [0.3.9] - A release installed while the Updater runs keeps its first-start protection

- **An update installed while the program runs keeps its first-start protection:** the launcher judged the pending first start when the *old* release ended, so closing it normally dropped the protection of the new one, and ending it with an error rolled back a release that had never been started. It now judges only the release it ran, and a release rolled back before its first start no longer rolls back the working one as well. The copy of the shared launcher is taken again from URTC-COMMON.

- **Every source file names its author and contact address:** the header of the source files, scripts and workflows carries `Copyright (C) 2026 JuanenRac (Electro Hobby 3D)` with the address (only that line changes; code of other makers, generated files and the copies of the shared code are left as they are), and `tools/ci_validate.py` runs the new `tools/_file_headers.py`, which fails when a file lacks it (`--fix` writes it). Tests in `tests/test_file_headers.py`.

- **The copy of the compatibility table is current:** `docs/COMPATIBILITY.md` and `src/urtc_updater/urtc_pkg/compat.json` are refreshed from URTC-COMMON 0.3.7, so they name the next tool head firmware and this version of the Updater, and the comparison with the shared code passes again.

- **The copies of the shared code are taken from URTC-COMMON 0.3.8:** the compatibility table and the files of `src/urtc_updater/urtc_pkg/` are current.

- **The copies of the shared table and launcher follow URTC-COMMON again:** taken once more after the table was refreshed there, so the comparison with the shared code passes.
- **The README says that trusting other signing keys is optional:** the sentence about the keys of signed commits now says so, in the eight languages, so the nightly check of claims across the family accepts it.

## [0.3.8] - Current test count, shared-tool lock and a check for paths into user folders

- **Current copies of the shared code:** they are those of version 0.3.7 of the shared code, with its table of versions.

- **The README states the current number of tests:** the At a glance row and the Testing sentence of the eight README files say 953, the number the suite collects.

- **The lock of the shared development tools lists the profile path check:** the header of `tools/_profile_paths.py` names this repository, and `tools/devtools.lock.json` carries the line of the file, now one of the shared files, so the check of the shared tools finds an edited copy of it.

- **A versioned file can no longer name the home folder of a person:** `tools/ci_validate.py` runs the new `tools/_profile_paths.py` (the same check as URTC, URTC-FLASHER and URTC-TESTER), which fails when a versioned text file holds a path such as `C:/Users/<name>/...` (with backslashes, or seen from WSL); placeholders such as `x` or `<workspace-root>` are fine. Tests in `tests/test_profile_paths.py`.

- **The lock of the shared development tools follows URTC-DEVTOOLS 0.1.1:** `tools/devtools.lock.json` names the new version and no longer lists `dashboard-dispatch.yml`, which is not a shared file any more.

- **The copy of the compatibility table is current:** `docs/COMPATIBILITY.md` (and `compat.json` where the repository carries it) is refreshed from URTC-COMMON, so it lists the present versions of the tools.

- **No workflow runs on a timer any more:** the scheduled triggers (and the notice sent to the central dashboard, where there was one) are removed, so GitHub Actions only works on the software of this repository when it changes or when a person starts it.

## [0.3.7] - The signer key trusted by default and current shared code

- **Current copies of the shared code:** they are those of version 0.3.6 of the shared code.

- **Current copy of the compatibility table:** it names the shared code the firmware and the gateway now carry.

- **The maintainer's signing key is trusted by default, and only it:** the public half of the SSH key that signs the commits of these projects is built into the updater, so a signed revision verifies with nothing to configure and a revision signed by any other key is refused. A `trusted_signers` list or an `allowed_signers_file` of your own replaces the default, and `"trusted_signers": []` accepts any signature git accepts, as before.

- **The compatibility table names the shared code each program really runs:** the Shared

code column of the copy in `docs/` now follows the copy of the protocol code of each project.

- **The check that the copies of the shared code are current now runs in the CI:** it was skipped on every run because the shared repository was not checked out there. Every job that runs the tests fetches it first, and on a runner its absence is a failure.

- **Current copies of the compatibility table and of the release notes tool:** the notes of a release are now refused when the table names another version of this project than the one released.

- **A history file that cannot be written no longer turns a finished update step into an error:** the shared update code is current again.

## [0.3.6] - Damaged files no longer stop the updater

- **The copy of the shared code takes damaged files and odd values without a traceback:** a deeply nested release listing, update history or application description, a release listing whose assets are not a list, and an evidence record with a value of the wrong type or half of a Unicode pair are refused or skipped by the package, update and evidence code.

- **Damaged files no longer stop the updater:** a line of the evidence log that is not an object, is nested too deeply or holds a damaged character is named by the chain check and left out of the lists, and the next attempt is still recorded (one such line made every later record fail); a settings file with an enormous number or deep nesting is taken as corrupt; a project manifest of that kind, or with a version too long to be a number, is refused as an invalid manifest. Tests added.

- **The status table of the READMEs states the same test count as the rest of the page:** the table said 774 tests in the eight languages while the test section and the summary data say 779.

- **The copy of the compatibility table is current again:** the copy in `docs/` and the one inside the program follow the table of versions of the shared code, with the current version of the updater, the smart rack and the vision tool.

- **The copy of the shared update and evidence code is tested where it ships, and the coverage floor goes from 71 to 78 percent (measured 78.5):** the evidence report, the evidence history and its other records, the record signing, the self-update, the first start of the launcher and the compatibility and evidence modules are run against the copy inside this program (before, only the shared package tested them).

## [0.3.5] - Copies of the shared code are current

- **Copies of the shared code are current:** The copies of the compatibility table and of the shared update code are current again (shared code 0.3.2).

- **The copies of the shared code and of the compatibility table are current again:** the package modules and the table of versions follow the shared source. No behaviour changes.

- **The table of threats no longer says every package comes from GitHub:** a package given with `--file` is read from disk and checked against its `.sha256` and `.sig`; only a downloaded one comes from the download hosts of GitHub. The eight languages follow.

- **An update that finds nothing new no longer pushes the previous version out of the kept ones:** it still swaps in a freshly verified copy and keeps the old one, so a few of those used up the newest kept installations with copies of the same commit and the version that was really replaced was removed. Copies of the installed commit now count last when the oldest are removed, and `restore-backup` without a name brings back the previous version, not a copy of the current one.

- **The firmware copy to the Flasher never rolls the firmware back:** when the Flasher already carries a newer image of a kind than the tool head repository (which was not updated yet), `firmware sync` says so and copies and moves nothing; before, the newer image was moved away and the older one copied over it.

- **The README says that a short wait asked by GitHub is retried:** a 403 or 429 with `Retry-After` is tried again; other HTTP answers are not.

- **The compatibility table is current:** `docs/COMPATIBILITY.md` is the current copy of URTC-COMMON, and so is the table of versions that the program compares the installed ones with.

- **The README lists every case of the retry:** besides a connection that got no answer, a 403 or 429 with a `Retry-After` of at most 60 seconds is waited out and tried again; any other HTTP answer, a longer wait and the hourly rate limit are final.

## [0.3.4] - Cut downloads, damaged files and an all-or-nothing firmware copy

- **The firmware copy to the Flasher is all or nothing:** when the release signature of one image was refused, `firmware sync` still copied the other images and the set manifest, which then described images the Flasher did not have. Now nothing is copied or moved and the reason is said (also by `doctor` and the Firmware window); a file that cannot be written leaves the folder of the Flasher as it was.
- **The Windows notification keeps typographic quotes:** PowerShell ends a quoted text at them as well as at the apostrophe, so a title or message with one broke the notification command.

- **A check or a download of an update cut in the middle is reported:** an incomplete answer ended the worker with an error nobody handled and the window stayed busy. A damaged `current.txt` or history of the updates no longer raises (the copy of the common library follows).
- **Local files with names outside ASCII are no longer left behind by an update on Windows:** the names git reports were read with the code page of the console, so a file such as `configuración.json` or one with a Japanese name was not found and the updated installation was missing it (the kept previous installation still had it). Everything git writes is now read as UTF-8, which also lets a manifest or an author name with such characters through.
- **A download cut in the middle is asked again and then reported:** it used to end the scan of the whole family, or the listing, with an error nobody handled.
- **A settings file, a manifest or an installed state that is damaged or saved in another encoding no longer stops the program:** it counts as unreadable (the security options stay on) and is left as it is; a byte-order mark is accepted.

## [0.3.3] - Pinned revision signers, evidence record in manifests and window layout fixes

- **The update column and the registry headings fit a window of the starting size:** the Safe Update column scrolls when the window is not tall enough for it, and the columns of the project registry shrink and cut their text with dots instead of writing over each other.

- **The pictures of the window are taken again** in the eight languages, on the current window.

- **The menu buttons are all inside the window:** side by side with the title they did not fit even on a full screen, so the last ones (Help and About among them) were out of sight. They are a row of their own that wraps, and a headless test loads the window in the eight languages and fails when a control is cut off.

- **The picture tool writes where it is told:** a relative `--out` of `tools/capture_screens.py` was read inside the temporary folder of the run, so the run passed and the folder of the caller stayed empty.

- **The signer of a revision can be pinned:** the optional setting `trusted_signers` (or the variable `URTC_UPDATER_TRUSTED_SIGNERS`) is a list of GPG or SSH key fingerprints. With a list, a revision is accepted as signed only when `git verify-commit` accepts it and the key that signed it is listed; in `warn` mode the steps say so. An entry that is not a fingerprint matches nothing. The default is an empty list: any signature that git accepts, as before.

- **The project manifest reader accepts the optional `evidence_record` field:** the free text in which a maintainer records what was tried on real hardware no longer makes the closed list of fields reject the manifest; an empty one is refused.

## [0.3.2] - A rollback that checks its target, an optional minimum first start and a first-installation build check list

- **The copy of the shared update module refuses a rollback to a damaged release:** going back to the previous version first checks that release (its `app_info.json` and the file it names to run); a missing or unusable one is refused with a clear message, in the eight languages, and nothing is changed.
- **The launcher can require a minimum duration of a first start:** the copy of the shared launcher is brought up to date; with `URTC_UPDATE_FIRST_START_MIN_S` set to a number of seconds above zero, a newly installed release that ends with code 0 before that time is not taken as a good first start. Zero (the default) keeps the behaviour as it was.

- **The question before the build check lists the scripts on a first installation too:** a new installation used to show "none" because there was nothing to compare with; now it lists every build and tool file of the candidate that will run (`build-test.*`, `build*.sh`, `build*.bat`, `tools`, `scripts`) and says it is a first installation, in the window (eight languages) and in the terminal. `BuildRequest` has a new field `first_install` (false by default). Tested with a new installation, an update, the selection of the files and the text in every language.

- **The security note of the README describes the Ed25519 bootloader:** the main bootloader checks the image against a table of public keys and holds no secret, official releases are signed with the release image-signing key and bench builds trust the public development key; the note no longer speaks of a shared-key HMAC. The eight languages follow.

- **The comments of the signature policy match what the updater does:** a fresh install requires signed commits (the module no longer says warn is the default), and the comment says that a GPG signature counts when it is good for any key in the user's keyring, while SSH signatures can be limited with an allowed signers file. Comment-only change.

## [0.3.1] - The packages of the release are built by a workflow and the release carries them again

- **The release files are attached again: 0.3.0 was published without them.** The updater of the URTC programs looks in the latest release for `urtc-updater-<version>-<system>-<arch>.zip` (Windows) or `.tar.gz` (Linux and macOS) with its `.sha256` and its `.sig`, and a release that has none answers "the release has no file called ..." and cannot update. This repository had no workflow that made the package, so a release was published with no file.

- **A manual workflow builds the four packages of a release:** `package-build.yml` (started by hand, only by the owner, with `dry_run` on by default and the `ref` it must build) builds the commit it was started from, which must be in main, and uploads `urtc-updater-<version>-windows-x64.zip`, `-linux-x64.tar.gz`, `-linux-arm64.tar.gz` and `-macos-arm64.tar.gz` with `SHA256SUMS` and a build manifest as one artifact with a build-provenance attestation. It holds no key and signs nothing: the `.sha256` and the Ed25519 `.sig` (`urtc-pkg/1`) of each package are made later on the maintainer's computer over the very bytes of the artifact. With `dry_run` off a draft release with the unsigned files is also prepared, after the approval of the owner.

- **`tools/make_release_package.py` makes the packages and checks them:** `build` packs the program (`src/urtc_updater`, the licence, the readme and a small start file named as the entry in `app_info.json`) once for each system with the same bytes on every run (the gzip header holds no time), `reproduce` proves that two builds are identical, and `check` verifies the four names, the kind of archive of each system, `app_info.json`, a safe extraction, that nothing compiled travels in the package and that the program of this system starts from its package and reports its version. A job on Windows starts the program from the Windows package in the workflow.

- **`tools/make_update_package.py` is the packing and signing tool of URTC-COMMON reading the update modules this program carries:** only its import block differs, so it signs the packages that Actions made (`sign PACKAGE`) and verifies a package against the pinned key.

- **13 new tests** check the names the updater looks for for every system, the contents of each package, the checks of the tool (a missing package, a wrong version, a stranger among the files), the reproducible bytes, the sums, a signature with a test key that the verifier of the program accepts, that the update code finds the package of a release with the three files, and that the workflow is manual, holds no key and attests its artifact.

## [0.3.0] - Protocol version 2 in the compatibility table, doctor and evidence chain tests, and README readings

- **The Spanish, German, French and European Portuguese README were read sentence by sentence:** English words left in the sentences (checkout, staging, runtime, regex, fixture, backoff, build) are worded in the language of the page, headings are no longer in capitals and the articles of the words that changed agree with them.

- **The Spanish, German, French and European Portuguese README were read for register and wording:** the programs are called the same way in every language (tester, updater, Web Studio), calques, straight quotes and words of another language were corrected, and the Related Projects section follows the shared texts.

- **The doctor is tested at the edges of its inputs with every system call replaced by a fake:** a program that is missing, fails, hangs or answers nothing, a module that is not installed, a port that is busy, silent or answers, the first program of a group that counts, the way a report is drawn in the eight languages and the exit status; the coverage floor of the continuous check is raised to the value that is measured.

- **The Chinese texts write the firmware image as "镜像" everywhere:** five texts of the program and the Chinese README said "映像" where the rest of the shared catalog says "镜像".

- **The compatibility table carries the protocol version 2:** the copy of `compat.json` is refreshed from the shared repository, so the window that compares the installed programs says the protocol version that declares the bus speed in the identity frame of the heads.

- **The evidence chain is tested over generated histories with a fixed seed:** an intact history of any length verifies and chains every line to the one before, and removing a line, editing any field of any line, swapping two neighbouring lines, adding a line with a made-up chain and lines that are not JSON are always found, while lines written before the chain existed are still accepted.

- **The desktop notification and the station profiles are tested at their edges:** quotes and backslashes in the text on every system, a system with no notification tool, a tool that fails to start or hangs, and every shape a profile in the settings file can have (a name that is not defined is an error, a list with entries that are not text, only a real false turns the batches off).

- **The shared document policy check is refreshed:** `tools/_doc_policy.py` and `tools/ci_validate.py` are the current copies, which also fail when a build script changes a version and when a script switches into a virtual environment instead of running its python directly. The run script runs the python of the virtual environment directly.

- **The fallback test of the durable journal checks the fallback and not the machine:** the test that proves that recovering interrupted promotions does nothing without the optional SDK now forces that state, so it gives the same result on a computer that has the SDK installed.

## [0.2.9] - The Spanish texts say "grabar" and "velocidad de bus": the calques "flashear", "flasheo" and "bitrate" are replaced in the window, the guide, the Spanish README and the shared sections, with the gender of the sentence... (and 6 more changes)

- **The Spanish texts say "grabar" and "velocidad de bus":** the calques "flashear", "flasheo" and "bitrate" are replaced in the window, the guide, the Spanish README and the shared sections, with the gender of the sentence corrected, so the README names what the window shows.

- **The manifest says which version of the shared contracts it needs:** `min_common` in `urtc.project.json` is the oldest version of URTC-COMMON among the copies this repository carries, the value the updater compares with what is installed (a warning only). `tools/min_common.py` of URTC-COMMON checks it and a new copy brings it up to date.

- **The Security window has a switch for the shared-contracts warning:** the notice shown when a project asks for newer shared contracts than the installed ones can now be turned off and on from the window (saved as `min_common_check`, on by default, still only a warning), with its text in the eight languages and a test of the bridge.
- **The Italian texts say "area di lavoro" everywhere:** the screenshot caption and the help of the main window said "spazio di lavoro" while the window itself says "area di lavoro".

- **The copy of the firmware file names is refreshed:** the files that travel with an image now include the signature record (`.imgsig`). 27 new tests check the list, that nothing that travels with an image is taken for an image, every board, kind and version shape, the names that are refused and the case. The count is 609.
- **The repository check compares the manifest with what can be computed:** `tools/ci_validate.py` now also runs the shared `tools/sync_manifests.py` offline, which compares the shipped version, the newest released heading of this changelog, the presence of tests and the claimed level of evidence with the manifest. It is part of the shared set of tools, so the copy is pinned by the lock.

- **The simulated GitHub scenarios run as a named step of the CI:** the install, update, refusal, backup and rollback tests that work against a local fake remote and a fake GitHub client now run as their own step, so the manifest's claim of simulator evidence is backed by a job that can be seen.

## [0.2.8] - status warns when a project asks for newer shared contracts than the installed ones: the mincommon of a project is compared with the installed version of URTC-COMMON and a warning is printed on the error stream (and listed... (and 4 more changes)

- **`status` warns when a project asks for newer shared contracts than the installed ones:** the `min_common` of a project is compared with the installed version of `URTC-COMMON` and a warning is printed on the error stream (and listed under `common_notices` in the `--json` output). It only warns: no update is held back. The switch is `min_common_check` in `~/.urtc_updater_settings.json` or `URTC_UPDATER_MIN_COMMON` (`warn`, the default, or `off`). The reading lives in `common_gate.py`, the same file in every updater, pinned by a digest in the tests.
- **The updaters are tested against one contract of manifest fields:** the same test in every updater pins the required and optional fields and the attributes of the reader's result, and compares them with the readers of the other updaters when they sit next to this repository. The contract is written down in `docs/UPDATER_CORE.md`.
- **The manifest reader accepts `hardware_bound`:** the field that says a project has no hardware at all was refused as unknown by this updater, although the manifest of this updater itself carries it.
- **The runtime entry carries `min_common`:** `ProjectEntry.min_common` holds the value read from the manifest (None when absent or not a version) so the second phase can use it; nothing reads it yet and no output changes. The second phase of the field (the key in the list output, the publication in the manifests and the schema, holding an update back) is described in `docs/UPDATER_CORE.md`.
- **The manifest may carry the optional `min_common`:** the oldest version of the shared contracts a project works with is accepted and read (`ProjectManifest.min_common`); a value that is not a version is ignored and never refuses the manifest, and nothing is decided by it yet. A misspelled name of the field is still refused. The publication of the field by the projects is described in `docs/UPDATER_CORE.md` as the second phase.

## [0.2.7] - The full build check compiles only on CI or when allowed: tools/buildtest.py prints BUILDTEST=SKIPPED (exit status 2) for the stacks that compile unless it runs on a CI runner or ALLOWLOCALBUILD=1 says so; the light check is... (and 6 more changes)

- **The full build check compiles only on CI or when allowed:** `tools/build_test.py` prints `BUILD_TEST=SKIPPED` (exit status 2) for the stacks that compile unless it runs on a CI runner or `ALLOW_LOCAL_BUILD=1` says so; the light check is not locked.

- **The names of the family come from a profile:** the GitHub client, the settings, the evidence file, the installer, the signature policy and the window take the user agent, the environment variables, the hidden file names, the state folder and the manifest file from the profile of `updater_core.py`, with the values this updater has always used (`docs/UPDATER_CORE.md`). The worker threads of the GitHub client are named after this family.
- **The profile class is one file shared by the updaters of the families:** `EcosystemProfile` lives in `updater_profile.py`, which is the same file in the HYDRA-UMC, URTC and A.R.M.O.R. updaters; `tests/test_updater_profile_copy.py` pins its digest and compares the copies next to this repository, so a copy edited in one place only fails the tests.
- **The build check of the repository is one text for the whole family, with a light mode that CI runs:** `tools/build_test.py` is the same file in every repository of the family (taken from the shared set); what used to differ between its seven variants is data in an optional `tools/build_test.json`. `python tools/build_test.py --check` looks at the manifest, the stack and the files the full check needs and compiles the Python sources, builds and runs nothing, and the baseline step of the workflow now runs it.
- **The copy of the shared code is refreshed:** the lock files follow URTC-COMMON again, which now describes the signed rollback counter of the expansion slave bootloader. The updater does not talk to the bus and sends none of the new frames.
- **The test count in the "At a glance" table of the README is the real one:** the number was counted by collecting the tests of the suite and written into the eight READMEs.
- **The screenshots of the README are listed in `docs/screenshots.json`:** each picture has a short name and a caption in the eight languages, the README section is written from that file, and `tools/capture_screenshots.py` takes the pictures again without opening a window on the desktop.

## [0.2.6] - A doctor for this computer reports the tools, the ports that may be a CAN adapter and the firmware of the flasher, and bringing the firmware to the flasher is recorded and has a switch in the window

- **A doctor for this computer:** `urtc-updater --cli doctor` (and the Doctor button of the window, in the eight languages) reports the tools with their versions (git, the ARM toolchain, a C compiler, Node.js, PySide6, pyserial), the serial ports that could be an SLCAN adapter, the installed projects against the release with the firmware that the Flasher and the web studio carry, and whether the Flasher is behind the URTC repository. It reads only; `--probe` (or the probe button) opens each candidate adapter and each virtual board of `URTC_VIRTUAL_PORT` and asks it for its version, nothing else. What it looks for is in `doctor.json`.
- **Bringing the firmware to the Flasher is recorded and has a switch in the window:** every answer (a copy, a no, a failure) adds a line to the hash-chained evidence file of the workspace; the window has the switch of the offer after an update of URTC (off by default), the button that asks the question and the list of what would be copied and what would be kept.

## [0.2.5] - The shared evidence code accepts the outcome unknown and the evidence the updater exports can be signed and checked offline

- **The shared evidence code accepts the outcome `unknown`:** a record whose result could not be decided (written by the tester when a check has no evidence either way) is read and listed as valid, and the history and the report say it in the eight languages (Portuguese of Portugal).
- **The evidence the updater exports can be signed and checked offline:** `evidence --export-common FILE --sign` (or `"sign_evidence": true` in the settings, off by default) writes each attempt as an `urtc-evidence/1` record carrying an Ed25519 signature made with the key of the user (`record_key_file`, else the default of the family; never printed), and writes nothing if the key cannot be used. The new `evidence --verify FILE` checks one `.json` or `.jsonl` file with no workspace and no network, with the same report as `--history`, and tells a signature by another key apart with `--public-key` or the `trusted_keys` of the settings. The window still shows its own unsigned view of the attempts.

## [0.2.4] - The History window is in the pictures of the README in the eight languages

- **The History window is in the pictures of the README:** the Screenshots section also shows the window of the history of operations (every record checked on its own, with the Signature column that says whether it is signed, by which of your keys, or not valid), in the eight languages of the README. The picture is taken over sample records, on a bench, with no real installation behind.

## [0.2.3] - A Signature column in the history, the store of trusted keys, a screenshot of the history in the eight languages and the PDF report with the characters of both levels

- **The history says who signed:** a `trusted_keys` object in the saved settings lists public keys by alias (public keys only, never a seed); `evidence --history` and the History window then say "Signed by <alias>" for a good signature by one of them, "Valid signature, unknown key" for any other good one (shown, it does not fail the status) and "SIGNATURE NOT VALID" for one that fails, which makes the command exit `1`. `--public-key HEX` wins over the store. The History window has a Signature column. The shared copy and its lock files are synchronized.
- **Picture of the History window:** `tools/capture_screens.py` now also takes the History window (over four sample records and one trusted key, so the Signature column shows each state, with no path of the computer in it) in the eight languages, and `docs/WINDOW_GUIDE.md` shows it.
- **The PDF report prints more Chinese and Japanese names:** the shared font data now holds both levels of GB 2312 and of JIS X 0208 (6763 hanzi and 6355 kanji) besides the text of the catalogs; Traditional Chinese forms and rare kanji still print as the visible square with the note that counts them. A PDF with Chinese or Japanese text grows from about 0.6-0.74 MB to about 1.2-1.3 MB (a report without such text embeds no font) and the module of the font data from 1.97 MB to 3.71 MB; the shared copy and its lock file are synchronized.

## [0.2.2] - The shared evidence modules accept the optional Ed25519 signature of an evidence record and the history shows its state

- **The shared evidence modules accept the optional Ed25519 signature of an evidence record:** a signed record keeps its digest and is no longer refused for the extra field; the history lists the state of each signature (matches, does not match, not signed) and the HTML and PDF report show it in the eight languages (Portuguese of Portugal). The history and the report of the updater now check and show the signature of an evidence record (the copy carries the signing module). The copies and their lock files are synchronized with the shared repository, and the font data of the PDF report was regenerated.

## [0.2.1] - The PDF of the evidence report prints Chinese and Japanese, the history no longer lists other files as not valid, the Help window has History and Firmware steps and signed commits and the question before the build check are on by default

- **The PDF of the evidence report prints Chinese and Japanese:** the file embeds a subset of Noto Sans CJK (SIL Open Font License 1.1, see `NOTICE`) as a Type0 / CIDFontType2 font, so the text can be selected and searched; Western reports still use Courier. A character the subset lacks is printed as a hollow square and the report says how many were replaced (no more silent `?`). Copies of the shared report module and its font data are synchronized.
- **The history of the updater no longer lists the files that are not evidence as NOT VALID:** The update reports of the flasher and the result records of the tester that share a folder with the evidence were counted as records that fail their check. The shared history recognizes them by their shape (never by the file name), counts them apart as "other records" and lists them by name and type in the text, in the JSON (`others`), in the History window (a counter and a list) and in the report, in the eight languages; the exit status of the history is 0 when there is only valid evidence and other records, and JSON of any other shape stays NOT VALID. The copies of the shared code were synchronized (`history_qt`, `history_qml` and `report`, with their locks).
- **The Help window has History and Firmware steps and the README describes both windows:** the quick guide (eight languages) says what the History and Firmware buttons do, the Interfaces section of the README in the eight languages describes the History window, `evidence --history`, the Firmware window and `firmware sync`, and `docs/WINDOW_GUIDE.md` has a section for each window.
- **Signed commits and the question before the build check are now ON by default:** a fresh install refuses a candidate commit without a valid GPG or SSH signature and shows the project, commit, author, signature and changed build scripts before the build check runs. A run with no window and no terminal to ask now fails closed with a message that says how to answer (`--yes`, `URTC_UPDATER_ASSUME_YES=1`, or the new explicit setting `assume_yes_without_asking: true`, off by default). To go back to the previous behaviour set `signature_policy` to `warn` and `confirm_before_build` to `false` in the settings file, or use the Security button or `urtc-updater --cli security --require-signed off --confirm-build off` (both ask before lowering a protection); a settings file that already says either value keeps working as written. The CLI reference, the help texts in the eight languages, the README in the eight languages and the threat model describe the new defaults.
- **Words left in English are translated:** the workspace, build, build test and wearable labels now read in Spanish, German, French, Italian and Portuguese (Portugal).

## [0.2.0] - A History window with the attempts of the updater, a Firmware window to open the Flasher with a checked image, the evidence listed from the command line and the real options of install and update in the CLI reference

- **The CLI reference shows the real options of `install` and `update`:** the captured help of both commands now lists the signed-commit, build-confirmation, `--yes` and `--accept-unavailable-validation` options, and the README states the real number of tests. The promotion code is also type-checked the same with or without the optional journal installed.
- **A History window with the attempts of the updater:** a new button in the top bar opens the history of operations, the same window as in the flasher and the tester (shared from URTC-COMMON, in the eight languages): it shows the install and update attempts of the workspace as common evidence records, newest first, each one checked, with filters by result and text. It reads only; the evidence file with its hash chain stays as it is and the window works on a second view of it under `.urtc-updater/common`. The tool that prints the notes of a release (`tools/changelog_section.py`, with `--compat` it adds the compatibility table of `docs/COMPATIBILITY.md`) travels with the program.
- **A Firmware window to open the Flasher with a checked image:** the Firmware button of the window asks for a firmware image (a box and a file chooser), checks its release signature when asked and opens the installed Flasher with the image selected, with the same rules as `firmware check` and `firmware open` (a missing or wrong signature is refused, the reason is said in the language of the window, the Flasher is told to select the file and nothing is written to a board from here). The texts are in the eight languages.
- **The lights of Project status follow the evidence of the manifest:** the manifest says how far the repository has been shown to work (`evidence`: `host-test`, `simulator`, `bench` or `field`) and the validator fails when a light is above what that evidence and the maturity allow (`tools/status_lights.py`), so a green that never ran on real hardware cannot come back.
- **Optional: bring the firmware of the tool head repository to the Flasher:** `urtc-updater --cli firmware sync` copies the newest image of each kind (main and slave, application and bootloader) from `URTC/firmware` into `URTC-FLASHER/firmware` with the files that travel with it, after checking each image against the release signature (an image that does not match is left out and said so), shows what it will do and asks first (`--yes` answers, `--dry-run` only shows; without a terminal nothing is copied); the images it replaces are moved to the workspace, never deleted. `--option on` makes `update URTC` end with the same question; the option is OFF by default and `--option off` switches it off again.
- **The evidence of the programs can be listed from the command line:** `urtc-updater --cli evidence --history FOLDER [--json]` reads the evidence records (`urtc-evidence/1`) that the flasher, the tester and this tool write into a folder, checks each one and lists them newest first with a summary; a record edited after it was written is listed as not valid and the exit status is 1. It reads only. The shared code is the history of the common evidence.

## [0.1.9] - The compatibility window and command, the export of evidence and the universal README

- **The install log can be exported in the shape the other programs use:** `urtc-updater --cli evidence --export-common FILE` writes the attempts as `urtc-evidence/1` records (one JSON document per line, each with its digest), the same shape the flasher writes for an update, and says how many lines it left out because they do not fit. The hash chain of the log itself is unchanged.
- **A compatibility window and command:** the Compatibility button and `urtc-updater --cli compat` compare the projects of the workspace with the compatibility matrix of the release the program carries (as released, newer, older, not installed or unknown, plus the copy of the shared code each carries) and warn when URTC-FLASHER or URTC-WEB-STUDIO bundle firmware other than the one of the tool head repository. It only reads; the texts are in the eight languages.
- **Related Projects lists the URTC family:** the section names the repositories of URTC by group, each with one short line about what it is for, and, in one short line each, the sister projects (independent ecosystems of the same author that share the base and the tools), in the eight languages. It no longer says that URTC is part of another ecosystem.
- **The README follows the universal layout in the eight languages:** the sections are in the fixed order with the fixed names, the Architecture and the Repository Structure are drawn from `docs/architecture.json` and `docs/structure.json`, the security options and the signed-commit policy moved to Security & Safety, the command line and the housekeeping commands to Interfaces, and the troubleshooting list has its own section. The source of the version is now described without explaining how versions are raised.
- **The layout of the README is checked in the CI:** the validator runs `tools/universal_readme_check.py` and lists, as a warning, what differs from the universal layout of the README.
- **Project status is the second section of the README,** right after At a glance, in the eight languages.
- **The full CI runs every night:** a scheduled workflow runs the complete baseline again on the default branch and opens (or updates) one issue when it fails, so a change in a runner image, a toolchain or a pinned dependency is found the next day instead of with the next unrelated change.
- **The copy of the shared update code is current:** downloads now follow a redirect only to another allowed https host, and the bytes really written while extracting a package count towards the size limit.

## [0.1.8] - The last English-only messages are translated and the wheel is held by a test

### Firmware and protocol

- The README lists URTC-GATEWAY, the new gateway in front of the CAN bus, among the related projects.

### Programs and windows

- The description of the desktop window, the project tree and the statement about the tests of the window are current in the eight READMEs, and the Portuguese tree and examples are in Portuguese; the command reference describes the `package` and `security` commands, and URTC-COMMON is listed among the related projects.
- **The last English-only messages are translated:** the results of restoring a kept installation (nothing to restore, an unusable backup, the installation that could not be set aside, a restore that failed and could not put the old one back, the restore that worked with and without the installation it replaced) and the errors of the GitHub client (the hourly rate limit with the time it resets, an HTTP error, a manifest that cannot be read or is not valid, a repository list that cannot be made or has an unexpected answer) are messages with a code and parameters, like the checkpoints already were, and the window says them in its language (14 texts in the eight languages). The command line and the logs still print the English text, and an exception that carries such a message keeps its code (`exc.args[0]`).
- The tests that start a Qt process keep the module path they were given (`PYTHONPATH` is added to the paths of the repository), so they run where PySide6 is installed in another folder.
- **A guide of the window with pictures, in the eight languages:** `docs/WINDOW_GUIDE.md` goes through the window, the Help window, the update window and the Packages window, and shows each of them in every language of the program (32 pictures in `docs/screenshots/`). `tools/capture_screens.py` takes them from the real Qt Quick window, loaded without a screen, in an empty workspace with the box "Offline" ticked, with the settings in a folder that is thrown away and no network (`--language NAME` for one language, `--all-languages` for all). The eight READMEs show the first picture and link to the guide; `tests/test_window_guide.py` checks the pictures, the links and the READMEs. The update window of `Main.qml` got an `objectName` so the script can open it.
- **A Packages window:** the "Packages" button lists the signed packages of the flasher, the tester and this updater, one row each with the installed version and the versions kept; each row checks its release only when the button is pressed, downloads and verifies the package (size, SHA-256, signature of the key of the releases), asks before it installs and goes back to the previous version after a second question. It is the window of what `--cli package` does, with the same rules and the same security options, and nothing is installed while a project is being installed or updated; every text is in the eight languages.
- **A Help window:** a five-step guide (the list, install or update, going back, packages, security and updates) in the eight languages, shared with the flasher and the tester through URTC-COMMON.
- **The window no longer fills the console with `Cannot read property ... of null` when it closes:** the windows are deleted before the object their bindings read, instead of the other way round.

### Tests, builds and checks

- **The wheel is held by a test:** `tests/test_wheel.py` builds the wheel from a copy of the sources and checks that it carries the `urtc-updater` command, the window files and the assets, declares the Python it needs, and that a program installed from it takes the current folder, not the Python installation, for a workspace.
- **The texts of the window are generated** from the catalog of texts of URTC-COMMON (`tools/i18n_generate.py sync`), with a lock (`urtc_i18n.lock.json`) and a test of this program (`tests/test_i18n_generated.py`) that fails when a generated file is edited by hand; a text the glossary names is a reference to it. `i18n.py` keeps the language logic and reads the table from `translations_data.py`; every text is the same as before.
- **The dev dependencies are closed with hashes:** `requirements-dev.lock` pins every package the tests and the window need (Qt included, held at the version the tests run with), with the hash of every file; the CI and `build.sh` / `build.bat` install it with `--require-hashes`, then the project itself without dependencies.
- **A static check on every push:** `ruff.toml` (unused names, exception chaining and syntax errors, the rules the flasher and the tester already ran) and a step of the CI that runs `ruff check .` with a pinned ruff; it found an unused import in a test, now removed.
- **Install a program from the signed package of its release (`package`):** `urtc-updater --cli package list|check|install|rollback` installs the flasher, the tester or this updater from the `.zip` / `.tar.gz` of a release instead of a clone and a build, with the rules of URTC-COMMON's `self_update` (copied to `urtc_pkg/`): only a strictly higher version, only GitHub's download hosts, the announced size and SHA-256, the Ed25519 signature of the key of the releases pinned in the program, a safe extraction, two releases kept and a rollback. It asks before installing (`--yes` for scripts); `install --file` works from a package on disk with its `.sha256` and `.sig`, with no network. The window gets a "Check for updates" button for the updater itself (dialog and texts shared with the flasher and the tester); the automatic check at start (`update_auto_check`) is off by default and the confirmation (`update_require_confirmation`) on.
- The CI holds the tests to a coverage floor of 61 percent (measured 69, with the Qt window code included; `pytest-cov` is in the `dev` extra).
- **The build scripts work when the python first on the PATH makes a venv with no activate script** (for example the python that ESP-IDF installs): the venv is made with the `py` launcher when there is one and its own python, or its folder first on the PATH, is used instead of the activate script.

### Documentation

- **The README files carry sections written once in URTC-COMMON:** "How it updates" and "Compatibility", in the eight languages, between marker comments before the license heading (`tools/readme_sections.py` of URTC-COMMON writes and checks them; the rest of each README is hand-written as before).

### Other changes

- **A missing letter in the German title of the activity log** (`AKTIVITAETSPROTOKOLL`, as in the flasher and the tester) and the texts it shares with the other programs are checked against the shared glossary of URTC-COMMON by its nightly comparison.

## [0.1.7] - Security options you can turn on and off, and a settings file that fails on the safe side

- `tools/ci_validate.py` fails when a versioned file has the name of a Windows path (a colon, the character a file system uses to store one, or a first folder named like a drive or a user profile): a path handed to WSL without translation once put build output inside a repository. The same check (`tools/_tracked_names.py`) is in every URTC repository.
- The dashboard notice is sent only after the CI of the push finished green (`workflow_run`).
- **Security options you can turn on and off from the tool** (`security.py`): *require signed commits* (it already existed in the settings file and the environment) and the new *ask before the build check*. Both are off by default and change nothing until turned on. Each can be set in the window (a Security button opens a dialog with both switches), with the `urtc-updater --cli security` command, in the settings file (`signature_policy`, `confirm_before_build`), with the environment (`URTC_UPDATER_REQUIRE_SIGNED`, `URTC_UPDATER_CONFIRM_BUILD`) and with flags on `install` and `update` (`--require-signed` / `--no-require-signed`, `--confirm-build` / `--no-confirm-build`, `--yes`).
- **Ask before the build check**: once the candidate is fetched and validated, the project, commit, author, signature and the build or tool scripts it changed are shown (a window dialog, or a question in the terminal) and nothing is run until the answer is yes. With no window and no terminal nothing is run, and `--yes` (or `URTC_UPDATER_ASSUME_YES=1`) answers for scripts. A first install asks before its build check too.
- **A warning when protection is lowered**: a run whose flag or environment variable turns off a protection that the saved settings have on says so, and the window and the `security` command ask for confirmation before saving a lower level.
- **A settings file that cannot be read now fails on the safe side**: it counts as "signatures required" until it is fixed or removed (the environment variable can still say otherwise); saving the language no longer overwrites it, and saving the security options keeps the damaged file next to the new one as `.corrupt`. The texts of the dialogs and messages are in the eight languages.
- **The build check runs with the interpreter of the updater**: it is given `URTC_PYTHON` (unless already set), and the `build-test` scripts of the URTC projects use it instead of whichever `python3` or `py -3` the system finds first.
- **The version reader no longer has a magic threshold**: the `build` field of a header is part of the version when it is not 0 or when the project's versions have four parts; before, it was ignored below 0.8.0, a number that belonged to another ecosystem.
- The banner follows the animated style of the ecosystem banners, with the name, the kind and the technologies of the project.
- **The manifest parser accepts the optional `evidence` field** (`host-test`, `simulator`, `bench` or `field`) that the URTC repositories now declare next to their maturity; without it every URTC project was rejected as an invalid manifest and disappeared from the dashboard and from the list of projects to update.

## [0.1.6] - Preview an update and restore the previous version from the window

- The window can preview an update (candidate commit, author, signature state and the build or tool scripts it would change) without touching the checkout, and can put the newest kept previous installation back after a confirmation. Both texts exist in the eight languages, and the README of each language says so.
- The manifest declares how far the project has been shown to work (`evidence`) and `tools/ci_validate.py` checks it.

## [0.1.5] - Manifest schema 1.1, an unavailable validation is refused unless accepted, and an explicit bump

- Manifest schema 1.1: `urtc.project.json` may declare `components[]` (name, kind app or bootloader, version, target and an optional source file and prefix) and the deployment target `mcu`. A 1.0 manifest keeps validating unchanged, and a 1.0 manifest that uses components or `mcu` is refused. The parsed components reach the project entries and `status --json` (`deployment_target` and `components`).
- An install or update whose build check says it cannot validate here (a missing tool) is refused by default. The new `--accept-unavailable-validation` flag of `install` and `update` is the explicit, per-run opt-in (the setting and `URTC_UPDATER_ACCEPT_UNAVAILABLE_VALIDATION=1` still work).
- Building no longer changes the version: `build.sh` and `build.bat` only read it, and raising it is the explicit `python bump.py` step.
- Every licence statement and source header says GPL-3.0-or-later.

## [0.1.4] - A build-test that cannot validate is not a failed one, and the tree a build-test touched is put back

- A build-test that exits with code 75 is reported as validation unavailable (a tool it needs is missing) and not as a failed build. The install or update is refused unless the person accepts it with validation_unavailable set to accept in the settings (or URTC_UPDATER_ACCEPT_UNAVAILABLE_VALIDATION=1); the steps say so, in the eight languages.
- When the build-test changes a file that git tracks, the file is put back to the committed content before the staging clone is promoted and right after a fresh install, so the checkout stays clean and the next update is not refused for local changes; the steps name the files.
- Repository discovery no longer asks forks or archived repositories for a manifest.
- tools/build_test.py runs the tests of this repository after the syntax check when pytest is installed, and says so when it is not.
- CONTRIBUTING.md, CODE_OF_CONDUCT.md, SECURITY.md, SUPPORT.md, LICENSE.md, the issue forms and the pull request template were added, and tools/ci_validate.py requires the four documents.
- The status example of the README uses the real stack name and maturity; the manifest notes no longer quote a test count; bump_manifest_version.py prints URTC instead of the name of another ecosystem.
- The README (all eight languages) describes the exit code 75 and the restored files, and lists the documents above.
- The CI workflow no longer carries steps for stacks this repository does not have.
- The CI runs the tests with PySide6 installed and the offscreen platform, on Linux and on Windows, so the tests of the Qt bridge run there instead of being skipped.
- The license is GPL-3.0-or-later everywhere: LICENSE.md, source headers, script banners, About texts and README (eight languages).

## [0.1.3] - URTC-DOCS in the list of related projects

- The Related Projects section of the README, in all 8 languages, lists URTC-DOCS, the documentation and cross-repository tooling hub of the ecosystem.
- The sentence about how many repositories are discovered no longer gives a number that would go stale; the status table is the source of the count.
- Build version synchronized with `urtc.project.json` and the repository-native version source.

## [0.1.2] - An unsigned commit is warned about, not refused, unless the signature policy asks for it

- The default signature policy is warn: a revision with no valid signature (git verify-commit) is installed or updated anyway, and the steps of the window and of the command line say in the chosen language that it is not signed.
- The policy require stays available with signature_policy require in the settings, the older require_signed_commits or URTC_UPDATER_REQUIRE_SIGNED=1: the candidate must be verified before its manifest is read or anything is built.
- Tests: the default mode, both ways of requiring, the warning in a fresh install and in an update, the refusal under require, and the message in all eight languages.

## [0.1.1] - Messages in every language, commit comparison, backup retention and station commands

- The checkpoints and failures of an install or update are message codes plus parameters, shown in the language of the window in all 8 languages (Portugal Portuguese for pt); the command line keeps printing the English text.
- A project whose version equals GitHub but whose remote has new commits is now detected with one git ls-remote per project: status shows NEW COMMITS, the window offers Update, and an update at the same version is accepted (only a lower version is refused).
- Previous installations are kept as name.backup-xxxxxxxx; after a successful update the newest 2 per project are kept (the backups_to_keep setting changes the number) and older ones are removed.
- New commands: clean-backups (removes old backups and the hidden staging folders a dead run left, with --keep and --dry-run), restore-backup (puts a kept installation back and keeps the one it replaces), update --preview (shows the candidate commit, author, signature state and the build or tool files it changes, without touching the checkout), check (notify only, exit code 10 when something can be updated, optional desktop notification) and evidence (verifies the evidence hash chain and exports it as JSON).
- Every evidence line is chained to the previous one by hash, so an edited, removed or reordered line is detected.
- Station profiles in the settings (--profile on the command line, followed by the window) limit the projects of a machine and whether batch actions are allowed.
- The repository listing is cached with its ETag and answered with 304 when unchanged, which does not use the hourly request quota.
- An exception that escapes an install or update no longer leaves its hidden staging folder behind, and the window log files are rotated (the newest 20 are kept).
- Removed the unused ecosystem catalog parser and two unreachable ecosystem checks; the default deployment target of a project entry is user-pc; an unused import was removed from the legacy window.
- README and CLI reference corrected: backup folder names, the real build-test contract, the status table, maturity, the test list, empty image references, and the new commands in all 8 languages.

## [0.1.0] - Workspace safety: one instance at a time, clean discovery, safer cleanup

- Only one install or update can run in a workspace at a time: an operating-system lock is held for the whole operation, so a window and a command line run (or two windows) can no longer fetch and promote the same checkout together; the second one is told to wait.
- The fetched commit is resolved to a single SHA once, and the signature check, manifest read and merge all use that SHA instead of the shared FETCH_HEAD name.
- Kept previous installations (name.backup-xxxxxxxx) and the updater hidden staging folders are no longer reported as invalid projects on every scan.
- A refused or failed fresh clone is now removed even when git left read-only files in it (Windows), so nothing is left behind in the workspace.
- Local data carried over to a new version now skips build folders at any depth (tools/node_modules, app/build, src/__pycache__) and keeps symlinks as links instead of copying what they point to.
- The program running right now is never replaced by an update (it is skipped in Update all and refused with a clear message).
- Every evidence line now records the time (UTC), updater version, host and user.
- Saved preferences are written to a temporary file and swapped in, so a cut during the write cannot truncate them.
- A very long Retry-After from GitHub is no longer waited out; the request fails with the answer instead of freezing the window.
- Raw URLs follow the repository real default branch instead of a fixed main.
- The default workspace is never inside a Python installation when the updater is installed as a package.
- Starting without any GUI available now exits with a non-zero code; run.sh works from a bare checkout (src on the path, python3 fallback); pytest finds the sources without PYTHONPATH.

## [0.0.9] - An installation that fails never leaves the window stuck, and Portuguese

- **Nothing escapes an install:**  returns a result with its message for any failure (a command that cannot be started, the installation folder open in another program, an unexpected error) instead of an exception that left the window with its buttons disabled for ever.
- **Worker threads are logged:** an exception in a thread now reaches the log when the window runs without a console.
- **Read-only files do not block clean-up:** removing a staging clone makes read-only files writable first.
- **Portuguese (Portugal):** a language of the interface, and README_por.md, which every README links to from its language bar.

## [0.0.8] - Copy-log icon button

- **Copy-log button:** the activity log has a small copy icon (two sheets) that puts the whole log on the clipboard and flashes green when done.

## [0.0.7] - Optional signed-commits policy

- **`signature.py` (new):** with `"require_signed_commits": true` in the
  settings file (or `URTC_UPDATER_REQUIRE_SIGNED=1`), the candidate revision
  of an install (`HEAD` of the staging clone) or an update (`FETCH_HEAD`)
  must pass `git verify-commit` - GPG keyring, or SSH with
  `allowed_signers_file` / `URTC_UPDATER_ALLOWED_SIGNERS` - before its
  manifest is read or anything in it is built. A refused install leaves no
  directory behind; a refused update leaves the installed checkout as it
  was. Off by default.
- **Tests:** `tests/test_signature.py` (6 tests, real repositories and a
  real SSH signing key); `tests/conftest.py` runs every test with the policy
  off and without the machine's global git config.
- READMEs in all 7 languages describe the policy.

## [0.0.6] - A failed write of the evidence is said

- **The evidence file:** when the line of evidence of an install or update attempt cannot be written, the log now says so (it used to return nothing without a word).

## [0.0.5] - The logo shows when the updater is opened from Electro Hobby 3D Updater

- **Real bug, reported by the user:** the window icon and the logo at the top of the window were looked for next to the project's folder, which does not exist when the updater is installed as a package (as Electro Hobby 3D Updater installs it) - so they never showed when opened from there. The icons now live inside the package (`assets/`) and are shipped with it.

## [0.0.4] - The window icon shows reliably

- **Window and taskbar icon:** the `.ico` now has seven sizes (16 to 256, made from the SVG) instead of a single large one, the window is given its icon itself, and on Windows the process gets its own identity so the taskbar shows it and not the one of Python. The `.ico` is now shipped too (it was missing).

## [0.0.3]

- Build version synchronized with `urtc.project.json` and the repository-native version source.

## [0.0.2] - The GUI still called itself HYDRA-UMC Updater

- **Real bug, reported by the user directly comparing this GUI against its two siblings:** the About dialog's title and description (all 7 languages), the Qt Quick window's own OS-level title and taskbar/Alt-Tab display name, the QML splash's big brand text and a label under its icon, and the legacy Tkinter shell's own header label all still literally read "HYDRA-UMC" - never adapted when this project was copied from HYDRA-UMC-UPDATER. Every one of those now says URTC (the QML brand text now follows URTC's own "UR" + cyan "TC" mark, not HYDRA-UMC's three-color one). Three module docstrings that likewise claimed to be about "a HYDRA-UMC manifest"/"HYDRA-UMC repositories" were corrected the same way - they describe this project's own code, not HYDRA-UMC's.
- The six non-English READMEs' own `--cli status`/`update` example output was still HYDRA-UMC's from before this project existed (`/home/pi/HYDRA-UMC`, `HYDRA-UMC-SERVER`, 59/59 projects); only the English one had been updated to a real URTC-shaped example. Synced across all seven now.

## [0.0.1] - First release: URTC gets its own updater

- **New project.** URTC-UPDATER detects, installs and updates the URTC ecosystem's own repositories (`urtc.project.json`, `ecosystem: "URTC"`) on the machine it runs on - the same manifest discovery, atomic-by-verification staging-clone install/update, evidence log and CLI/GUI design already proven by HYDRA-UMC-UPDATER and ARMOR-UPDATER, adapted to URTC's own six-repository scope instead of duplicating either.
- Every URTC repository is public, so remote discovery works with no `GITHUB_TOKEN` at all; an optional one only raises the 60-requests-an-hour unauthenticated ceiling.
- Two real bugs found while adapting the shared codebase rather than copying it blindly: the desktop GUI's default deploy-target filter defaulted to `"cm5"` on Linux, a deployment target no real URTC repository ever declares (every one of them is `"user-pc"`) - the GUI would have opened to an empty table. Fixed in both the Tkinter and Qt Quick shells to default to showing everything.
- Not yet run against a real URTC repository end to end.
