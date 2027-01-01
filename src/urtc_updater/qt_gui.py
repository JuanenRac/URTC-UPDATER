# =============================================================================
# URTC-UPDATER - Qt Quick / QML GUI bridge: qt_gui.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""The visual QML shell over the updater's existing, conservative core.

This module deliberately contains no alternative update implementation.  QML
calls this bridge; the bridge calls the same discover_workspace(), GitHub
discovery and install_or_update() functions used by the CLI.  That keeps the
new game-like desktop presentation honest: it is visualising the real updater,
not a separate demo whose data can drift away from the command-line tool.

PySide6 is imported only when the desktop GUI is launched.  The CLI remains
stdlib-only and continues to work on a headless CM5 without Qt installed.
"""
from __future__ import annotations

import ctypes
import dataclasses
import logging
import sys
import threading
import time
import traceback
import webbrowser
from pathlib import Path

from PySide6.QtCore import Property, QCoreApplication, QEvent, QObject, QUrl, Signal, Slot
from PySide6.QtGui import QGuiApplication, QIcon
from PySide6.QtQml import QQmlApplicationEngine

from . import __version__, evidence, i18n, process, profiles, security, settings
from .commits import NEW_COMMITS, UNKNOWN, commit_states
from .compat_view import compat_matrix_path
from .doctor_qt import DoctorModel
from .detect import LocalStatus, discover_workspace
from . import firmware_sync, flasher_handoff
from .github_client import RemoteStatus, discover_remote_projects, fetch_all
from .install import InstallError, install_or_update, is_running_checkout, list_backups, preview_update, restore_backup
from .logs import prune_logs
from .messages import localize
from .registry import GITHUB_OWNER
from .packages_qt import PackagesModel
from .urtc_pkg import launcher, update_service
from .urtc_pkg import self_update as _self_update
from .urtc_pkg import compat
from .urtc_pkg.compat_qt import CompatModel
from .urtc_pkg.evidence_history_qt import EvidenceHistoryModel
from .urtc_pkg.help_qt import HelpModel
from .urtc_pkg.update_qt import UpdateModel
from .updater_core import COMMON_REPO
from .updater_core import PROFILE as _PROFILE


DEPLOY_ORDER = ("all", "cm5", "user-pc", "mobile", "wearable", "dev-server")

#: Row states that offer an update: GitHub is newer, or at the same version it has new commits.
_UPDATABLE_STATES = ("state_outdated", "state_new_commits")

#: Real, plain-text log file, one per real GUI run - the QML Activity Log
#: only ever shows the last 8 lines (see UpdaterBridge.activity's own
#: comment), so a real failure's own detail can already have scrolled out
#: of the visible window by the time someone notices something went
#: wrong. Every real activity line lands here too, unbounded, plus every
#: unhandled exception (including from a background thread, which Qt
#: would otherwise only ever print to a console this GUI doesn't have
#: when launched by double-click) - same real file-logger convention
#: this ecosystem's other desktop tools already use (e.g. URTC-TESTER's
#: own `_file_logger`, HYDRA-UMC-OS-REBUILDER's own qt_gui.py).
LOGS_DIR = Path.home() / _PROFILE.file_prefix / "logs"


def _setup_file_logging() -> Path:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    log_path = LOGS_DIR / f"gui_{time.strftime('%Y%m%d_%H%M%S')}.log"
    logger = logging.getLogger("urtc_updater.gui")
    logger.setLevel(logging.INFO)
    handler = logging.FileHandler(log_path, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logger.addHandler(handler)
    logger.info("URTC Updater GUI v%s starting - log file: %s", __version__, log_path)
    prune_logs(LOGS_DIR)

    def _log_unhandled(exc_type, exc_value, exc_tb) -> None:
        logger.error("UNHANDLED EXCEPTION:\n%s", "".join(traceback.format_exception(exc_type, exc_value, exc_tb)))
        sys.__excepthook__(exc_type, exc_value, exc_tb)

    sys.excepthook = _log_unhandled
    # sys.excepthook does not see the exceptions of threads: without this a worker that fails leaves nothing in the log when the window runs under pythonw
    import threading
    threading.excepthook = lambda args: _log_unhandled(args.exc_type, args.exc_value, args.exc_traceback)
    return log_path


_GUI_LOGGER = logging.getLogger("urtc_updater.gui")


def _state_key(local: LocalStatus, remote: RemoteStatus | None, commit: str | None = None) -> str:
    if not local.installed:
        return "state_not_installed"
    if local.problem:
        return "state_manifest_unreadable"
    if local.version is None:
        return "state_unknown_local"
    if remote is None:
        return "state_installed_not_checked"
    if remote.version is None:
        return "state_installed_github_unknown"
    if local.version < remote.version:
        return "state_outdated"
    if remote.version < local.version:
        return "state_ahead"
    if commit == NEW_COMMITS:
        return "state_new_commits"
    if commit == UNKNOWN:
        return "state_commits_unchecked"
    return "state_up_to_date"


_LANGUAGE_NAMES = {"en": "english", "es": "spanish", "it": "italian", "fr": "french", "de": "german", "zh": "chinese", "ja": "japanese", "pt": "portuguese"}


class UpdaterBridge(QObject):
    """A small QML-facing state model over the actual updater services."""

    projectsChanged = Signal()
    selectionChanged = Signal()
    summaryChanged = Signal()
    statusChanged = Signal()
    busyChanged = Signal()
    activityChanged = Signal()
    operationChanged = Signal()
    languageChanged = Signal()
    deployOptionsChanged = Signal()
    securityChanged = Signal()
    _buildConfirmRequested = Signal(str, str, str, str, str, bool)
    _remoteResult = Signal(object, object, object)
    _actionResult = Signal(str, object)
    _operationCheckpoint = Signal(str, object, str)
    _batchProject = Signal(int, int, str)
    _logLines = Signal(object)
    _restoreDone = Signal(str, object)

    def __init__(self, workspace_root: Path, log_file_path: Path | None = None):
        super().__init__()
        self._workspace_root = workspace_root
        self._logFilePath = str(log_file_path) if log_file_path else ""
        self._locals: list[LocalStatus] = []
        self._remotes: dict[str, RemoteStatus] = {}
        #: Per project: whether the remote has commits at the same version.
        self._commits: dict[str, str] = {}
        # Every real URTC repository is "user-pc" - there is no CM5/server
        # role in this ecosystem, unlike HYDRA-UMC's, so no platform-specific
        # default is worth special-casing here (see gui.py's own
        # _default_deploy_filter() for the same reasoning).
        self._deploy = "all"
        self._selected = ""
        self._busy = False
        #: An install, update or preview is running: it can be cancelled.
        self._working = False
        self._offer_after_refresh = False
        self._batch_updated: list[str] = []
        self._status = ""
        self._activity: list[str] = []
        self._operation_steps: list[dict[str, str]] = []
        self._operation_progress = 0
        self._active_phase = ""
        self._operation_visible = False
        self._batch_current = 1
        self._batch_total = 1
        self._batch_project = ""
        self._lang = i18n.resolve_initial_lang()
        self._update_model: UpdateModel | None = None
        self._packages_model: PackagesModel | None = None
        self._help_model: HelpModel | None = None
        self._compat_model: CompatModel | None = None
        self._doctor_model: DoctorModel | None = None
        self._history_model: EvidenceHistoryModel | None = None
        self._profile = self._load_profile()
        self._remoteResult.connect(self._on_remote_result)
        self._actionResult.connect(self._on_action_result)
        self._operationCheckpoint.connect(self._on_operation_checkpoint)
        self._batchProject.connect(self._on_batch_project)
        self._logLines.connect(self._on_log_lines)
        self._restoreDone.connect(self._on_restore_done)
        # The question before the build check of a candidate (security.py) is answered in the window: the worker thread waits while the dialog is open.
        self._build_event = threading.Event()
        self._build_answer = False
        self._buildConfirmRequested.connect(self._on_build_confirm_requested)
        security.set_confirmer(self._ask_build)
        for warning in security.lowering_warnings():
            self._append_activity(localize(self._lang, warning))
        if security.effective_require_signed() != security.saved_require_signed() or security.effective_confirm_build() != security.saved_confirm_build():
            self._append_activity(self.text("log_security_env_override"))
        self.refresh(False)

    @staticmethod
    def _load_profile() -> profiles.Profile | None:
        """The station profile in the settings, if any. A profile that is
        named but not defined restricts nothing here; the command line reports it."""
        try:
            return profiles.load_profile()
        except ValueError:
            return None

    def _allowed(self, name: str) -> bool:
        return self._profile is None or self._profile.allows(name)

    def _batch_allowed(self) -> bool:
        return self._profile is None or self._profile.allow_batch

    @Property(QObject, constant=True)
    def updates(self) -> QObject:
        """The "Check for updates" model of the updater itself (the signed package of its own release). Nothing is checked, downloaded or
        installed until the person asks, and not while an install or an update of a project runs."""
        if self._update_model is None:
            def busy() -> str | None:
                return "install/update" if self._busy else None

            def save(auto_check: bool, require_confirmation: bool) -> None:
                settings.save_settings(update_auto_check=auto_check, update_require_confirmation=require_confirmation)

            service = update_service.UpdateService(
                "urtc-updater", __version__, policy=update_service.policy_from(settings.load_settings()), busy=busy,
            )
            self._update_model = UpdateModel(service, language=lambda: _LANGUAGE_NAMES.get(self._lang, "english"), save_options=save, parent=self)
        return self._update_model

    @Property(QObject, constant=True)
    def packages(self) -> QObject:
        """The Packages window: the signed packages of the releases, checked, installed and rolled back one program at a time. The same rules as
        ``urtc-updater --cli package``; nothing happens until the person presses a button, and not while an install or an update of a project runs."""
        if self._packages_model is None:
            self._packages_model = PackagesModel(lambda: self._lang, busy=lambda: "install/update" if self._busy else None, parent=self)
        return self._packages_model

    @Property(QObject, constant=True)
    def help(self) -> QObject:
        """The quick guide of the Help window (shared with the other programs, in the eight languages)."""
        if self._help_model is None:
            self._help_model = HelpModel("updater", lambda: _LANGUAGE_NAMES.get(self._lang, "english"), parent=self)
        return self._help_model

    @Property(QObject, constant=True)
    def compat(self) -> QObject:
        """The compatibility window: the matrix of the release against the folders of the workspace (it only reads)."""
        if self._compat_model is None:
            self._compat_model = CompatModel(compat.load_matrix(compat_matrix_path()), lambda: self._workspace_root, lambda: _LANGUAGE_NAMES.get(self._lang, "english"), parent=self)
        return self._compat_model

    @Property(QObject, constant=True)
    def doctor(self) -> QObject:
        """The Doctor window: the tools of this computer, the SLCAN adapters it can see, the projects, and the offer to bring the firmware of URTC to the Flasher.
        It only reads; the ports are opened by the probe button alone, and the firmware is copied only after the person answers the question."""
        if self._doctor_model is None:
            self._doctor_model = DoctorModel(lambda: self._workspace_root, lambda: self._lang, busy=lambda: self._busy, parent=self)
        return self._doctor_model

    def _history_folder(self) -> Path | None:
        """The folder the history window reads: the attempts of this workspace written as ``urtc-evidence/1`` records (a second view of the evidence file,
        which stays as it is), or None when the workspace has no attempts yet."""
        if not evidence.read_attempts(self._workspace_root):
            return None
        folder = self._workspace_root / evidence.EVIDENCE_DIRECTORY / "common"
        try:
            evidence.export_common(self._workspace_root, folder / "updater.jsonl")
        except OSError:
            return None
        return folder

    @Property(QObject, constant=True)
    def history(self) -> QObject:
        """The history of operations: what this tool did in the workspace, each record checked (the window only reads)."""
        if self._history_model is None:
            self._history_model = EvidenceHistoryModel(self._history_folder, lambda: _LANGUAGE_NAMES.get(self._lang, "english"), parent=self,
                                                  trusted=lambda: settings.trusted_keys_store()[0] or None)
        return self._history_model

    # -- QML-visible properties -----------------------------------------
    @Property(str, notify=languageChanged)
    def language(self) -> str:
        return self._lang

    @Property(str, constant=True)
    def appVersion(self) -> str:
        return __version__

    @Property(str, notify=statusChanged)
    def status(self) -> str:
        return self._status

    @Property(bool, notify=busyChanged)
    def busy(self) -> bool:
        return self._busy

    @Property(bool, notify=busyChanged)
    def canCancel(self) -> bool:
        return self._busy and self._working

    @Slot()
    def cancelOperation(self) -> None:
        """Ends what is running (git, the build check and everything they started); what was installed stays as it was."""
        if not self.canCancel:
            return
        process.cancel_requested.set()
        self._append_activity(self.text("log_cancel_requested"))

    def _begin_work(self) -> None:
        process.cancel_requested.clear()
        self._working = True

    def _saved(self, saved: bool) -> bool:
        if not saved:
            self._append_activity(self._t("settings_not_saved", path=settings.SETTINGS_PATH))
        return saved

    @Property(str, notify=summaryChanged)
    def workspaceRoot(self) -> str:
        return str(self._workspace_root)

    @Property("QStringList", notify=activityChanged)
    def activity(self) -> list[str]:
        return self._activity[-8:]

    @Property("QStringList", notify=activityChanged)
    def fullActivity(self) -> list[str]:
        """Every real activity line this session, unbounded - unlike
        `activity` above (deliberately capped to the last 8 for the
        always-visible log strip), this backs the real copyable/scrollable
        log view - real user feedback (see HYDRA-UMC-OS-REBUILDER's own
        identical fix): a truncated view has no way to show or copy
        anything that already scrolled out of it."""
        return self._activity

    @Property(str, constant=True)
    def logFilePath(self) -> str:
        return self._logFilePath

    @Property("QVariantList", notify=operationChanged)
    def operationSteps(self) -> list[dict[str, str]]:
        return self._operation_steps

    @Property(int, notify=operationChanged)
    def operationProgress(self) -> int:
        return self._operation_progress

    @Property(str, notify=operationChanged)
    def operationDetail(self) -> str:
        if not self._active_phase:
            return self.text("checkpoint_waiting")
        current = next((step for step in self._operation_steps if step["id"] == self._active_phase), None)
        return current["detail"] if current else self.text("checkpoint_waiting")

    @Property(bool, notify=operationChanged)
    def operationVisible(self) -> bool:
        """Whether the action panel should present the last approved flow.

        Keeping the checkpoint evidence visible after a result lets an
        operator review it. Selecting a different project returns the panel
        to its normal, project-specific action controls.
        """
        return self._operation_visible

    @Property(str, notify=operationChanged)
    def operationHeading(self) -> str:
        if self._batch_total <= 1:
            return self.text("checkpoint_title")
        return self._t(
            "checkpoint_batch_title",
            current=self._batch_current,
            total=self._batch_total,
            project=self._batch_project,
        )

    @Property(str, notify=selectionChanged)
    def selectedProject(self) -> str:
        return self._selected or self.text("selected_project_none")

    @Property(bool, notify=selectionChanged)
    def canInstall(self) -> bool:
        selected = self._selected_status()
        return selected is not None and not selected.installed

    @Property(bool, notify=selectionChanged)
    def canUpdate(self) -> bool:
        selected = self._selected_status()
        if selected is None or not selected.installed or selected.version is None:
            return False
        remote = self._remotes.get(selected.entry.name)
        if remote is None or remote.version is None:
            return False
        return selected.version < remote.version or self._commits.get(selected.entry.name) == NEW_COMMITS

    @Property(int, notify=summaryChanged)
    def missingCount(self) -> int:
        return sum(1 for item in self._locals if not item.installed)

    @Property(bool, notify=summaryChanged)
    def canInstallAll(self) -> bool:
        return self.missingCount > 0 and self._batch_allowed()

    @Property(bool, notify=selectionChanged)
    def canPreview(self) -> bool:
        """The update preview is offered for the same rows as the update itself."""
        return self.canUpdate

    @Property(bool, notify=selectionChanged)
    def canRestore(self) -> bool:
        """A kept previous installation exists for the selected project, installed or missing (a folder lost to a cut can be put back)."""
        selected = self._selected_status()
        if selected is None:
            return False
        return bool(list_backups(self._workspace_root, selected.entry.name).get(selected.entry.name))

    @Property(bool, notify=summaryChanged)
    def canUpdateAll(self) -> bool:
        return self.updateCount > 0 and self._batch_allowed()

    @Property(int, notify=summaryChanged)
    def discoveredCount(self) -> int:
        return len(self._locals)

    @Property(int, notify=summaryChanged)
    def installedCount(self) -> int:
        return sum(1 for item in self._locals if item.installed)

    @Property(int, notify=summaryChanged)
    def updateCount(self) -> int:
        return sum(
            1 for item in self._locals
            if _state_key(item, self._remotes.get(item.entry.name), self._commits.get(item.entry.name)) in _UPDATABLE_STATES
        )

    @Property("QVariantList", notify=deployOptionsChanged)
    def deployOptions(self) -> list[dict[str, str]]:
        return [
            {"key": key, "label": self._t("deploy_all", count=len(self._locals)) if key == "all" else self._t(f"deploy_{key}")}
            for key in DEPLOY_ORDER
        ]

    @Property("QVariantList", notify=projectsChanged)
    def projects(self) -> list[dict[str, object]]:
        ordered = sorted(
            self._locals,
            key=lambda item: (
                item.entry.family.casefold(),
                0 if item.entry.parent is None else 1,
                item.entry.name.casefold(),
            ),
        )
        visible: list[dict[str, object]] = []
        for item in ordered:
            entry = item.entry
            if self._deploy != "all" and entry.deploy != self._deploy:
                continue
            remote = self._remotes.get(entry.name)
            state_key = _state_key(item, remote, self._commits.get(entry.name))
            visible.append({
                "name": entry.name,
                "family": entry.family,
                "isChild": bool(entry.parent),
                "maturity": self.text(f"maturity_{entry.maturity}"),
                "role": self.text(f"role_{entry.role}"),
                "stack": entry.stack,
                "deploy": self.text(f"deploy_{entry.deploy}"),
                "local": str(item.version) if item.version else ("-" if not item.installed else "?"),
                "github": str(remote.version) if remote and remote.version else "-",
                "state": self.text(state_key),
                "stateKey": state_key,
                "notes": entry.notes or self.text("notes_empty"),
                "tech": ", ".join(entry.tech),
            })
        return visible

    # -- Security options ----------------------------------------------------
    @Property(bool, notify=securityChanged)
    def securityRequireSigned(self) -> bool:
        return security.saved_require_signed()

    @Property(bool, notify=securityChanged)
    def securityConfirmBuild(self) -> bool:
        return security.saved_confirm_build()

    @Property(bool, notify=securityChanged)
    def securityCommonCheck(self) -> bool:
        return settings.saved_min_common_check()

    @Slot(bool)
    def saveCommonCheck(self, on: bool) -> None:
        """The notice for a project that asks for newer shared contracts: on warns in the status list, off says nothing. It never holds an update back."""
        self._saved(settings.save_min_common_check(bool(on)))
        self.securityChanged.emit()

    @Slot(bool, bool, result=str)
    def securityLowering(self, require_signed: bool, confirm_build: bool) -> str:
        """The protections that saving these values would turn off, in the language of the window; an empty text when none."""
        items = []
        for warning in security.lowering_of_change(require_signed=require_signed, confirm_build=confirm_build):
            items.append(self._t("security_item_signed" if warning.code == "security_lowered_signed" else "security_item_confirm"))
        return ", ".join(items)

    @Slot(bool, bool)
    def saveSecurity(self, require_signed: bool, confirm_build: bool) -> None:
        if self._saved(security.save_security(require_signed=require_signed, confirm_build=confirm_build)):
            on, off = self._t("security_on"), self._t("security_off")
            self._append_activity(self._t("security_saved", signed=on if require_signed else off, confirm=on if confirm_build else off))
        self.securityChanged.emit()

    def _ask_build(self, request: security.BuildRequest) -> bool:
        """Called from the worker thread of an install or update: shows the dialog and waits for the answer. No answer in ten minutes is a no."""
        self._build_event.clear()
        self._build_answer = False
        scripts = ", ".join(request.changed_scripts) if request.changed_scripts else self._t("build_confirm_none")
        self._buildConfirmRequested.emit(request.project, request.commit, request.author or "?", request.signature, scripts, request.first_install)
        if not self._build_event.wait(600):
            return False
        return self._build_answer

    @Slot(str, str, str, str, str, bool)
    def _on_build_confirm_requested(self, project: str, commit: str, author: str, signature: str, scripts: str, first_install: bool = False) -> None:
        self._build_request_project = project
        details = "build_confirm_details_first" if first_install else "build_confirm_details"
        self._build_request_details = self._t(details, commit=commit, author=author, signature=signature, scripts=scripts)
        self.securityChanged.emit()
        self.buildConfirmRequested.emit()

    buildConfirmRequested = Signal()

    @Property(str, notify=securityChanged)
    def buildRequestTitle(self) -> str:
        return self._t("build_confirm_title", project=getattr(self, "_build_request_project", ""))

    @Property(str, notify=securityChanged)
    def buildRequestDetails(self) -> str:
        return getattr(self, "_build_request_details", "")

    @Slot(bool)
    def answerBuild(self, allowed: bool) -> None:
        if self._build_event.is_set():
            return  # the first answer of a request is the answer; a later one (the dialog closing) changes nothing
        self._build_answer = bool(allowed)
        self._build_event.set()

    # -- Firmware image: check its release signature, open the Flasher with it ------
    @staticmethod
    def _local_path(path: str) -> str:
        """A path typed in the box or a ``file:`` address given by the file chooser, as a plain path."""
        text = path.strip()
        return QUrl(text).toLocalFile() if text.startswith("file:") else text

    @Slot(str, result=str)
    def firmwareLocalPath(self, url: str) -> str:
        """The plain path of a ``file:`` address (what the file chooser gives)."""
        return self._local_path(url)

    def _firmware_refusal(self, error: _self_update.UpdateError) -> str:
        key = f"fw_err_{error.code}"
        reason = self._t(key) if key in i18n.TRANSLATIONS.get(self._lang, {}) else str(error)
        return self._t("fw_refused", reason=reason)

    @Slot(str, result=str)
    def firmwareCheck(self, path: str) -> str:
        """Checks the release signature of an image (nothing is written, nothing is started); the answer is in the window's language."""
        try:
            checked = flasher_handoff.check_image(self._local_path(path))
        except _self_update.UpdateError as error:
            return self._firmware_refusal(error)
        return self._t("fw_valid", name=checked.path.name, size=checked.size, digest=checked.sha256)

    @Slot(str, result=str)
    def firmwareOpen(self, path: str) -> str:
        """Checks the image again and starts the installed Flasher with it selected. The Flasher selects the file only: the update to a board is
        connected, configured and confirmed there by the person."""
        try:
            checked = flasher_handoff.check_image(self._local_path(path))
            root = flasher_handoff.root_of(flasher_handoff.FLASHER_APP)
            launcher.resolve_entry(root)
        except _self_update.UpdateError as error:
            if error.code in {"signature_missing", "signature_unreadable", "signature_bad", "not_an_image", "image_missing", "image_size"}:
                return self._firmware_refusal(error)
            return self._t("fw_refused", reason=self._t("fw_err_flasher"))
        threading.Thread(target=self._run_flasher, args=(root, str(checked.path)), daemon=True).start()
        return self._t("fw_started", name=checked.path.name)

    @staticmethod
    def _run_flasher(root: Path, image: str) -> None:
        try:
            launcher.launch(root, ["--firmware", image])
        except (OSError, _self_update.UpdateError):
            logging.getLogger(__name__).exception("the Flasher could not be started")

    # -- Localisation / selection ---------------------------------------
    @Slot(str, result=str)
    def text(self, key: str) -> str:
        return self._t(key)

    def _t(self, key: str, **kwargs: object) -> str:
        """Python-side translation helper; QML calls the no-keyword Slot."""
        return i18n.t(self._lang, key, **kwargs)

    @Slot(str)
    def setLanguage(self, language: str) -> None:
        if language not in {code for code, _label in i18n.LANGUAGES}:
            return
        self._lang = language
        self._saved(i18n.save_lang_preference(language))
        for model in (self._update_model, self._packages_model, self._help_model, self._compat_model, self._history_model, self._doctor_model):
            if model is not None:
                model.languageChanged()
        self.languageChanged.emit()
        self.securityChanged.emit()
        self.deployOptionsChanged.emit()
        self.projectsChanged.emit()
        self.summaryChanged.emit()
        self.selectionChanged.emit()

    @Slot(str)
    def setDeploy(self, deploy: str) -> None:
        if deploy in DEPLOY_ORDER:
            self._deploy = deploy
            self.projectsChanged.emit()

    @Slot(str)
    def selectProject(self, name: str) -> None:
        # Do not allow a second row to hide the evidence while an actual
        # install/update thread is still running. Once it ends, a new row is
        # precisely the operator's cue to return to the normal action panel.
        if self._busy and self._operation_visible:
            return
        self._selected = name if any(item.entry.name == name for item in self._locals) else ""
        if self._operation_visible:
            self._operation_visible = False
            self.operationChanged.emit()
        self.selectionChanged.emit()

    @Slot(str)
    def setWorkspaceUrl(self, url: str) -> None:
        path = QUrl(url).toLocalFile() if url.startswith("file:") else url
        if not path or self._busy:
            return   # what is running keeps the folder the person confirmed it for
        self._workspace_root = Path(path)
        # Real user request: remember this choice - previously reset to
        # main.py's own default_workspace_root() on every single launch.
        self._saved(settings.save_workspace_root(self._workspace_root))
        self._append_activity(self.text("log_workspace_changed").format(path=self._workspace_root))
        self.summaryChanged.emit()
        self.refresh(False)

    @Slot()
    def openSelectedGithub(self) -> None:
        if self._selected:
            webbrowser.open(f"https://github.com/{GITHUB_OWNER}/{self._selected}")

    # -- Actual updater operations --------------------------------------
    @Slot(bool)
    def refresh(self, offline: bool) -> None:
        if self._busy:
            return
        self._set_busy(True, self.text("status_scanning"))
        self._append_activity(self.text("log_local_scan"))
        local_discovery = discover_workspace(self._workspace_root)
        self._locals = [item for item in local_discovery.projects + local_discovery.broken if self._allowed(item.entry.name)]
        self._remotes = {}
        self._commits = {}
        self.projectsChanged.emit()
        self.summaryChanged.emit()
        self.selectionChanged.emit()
        self.deployOptionsChanged.emit()
        if offline:
            self._set_busy(False, self.text("status_ready_offline"))
            self._append_activity(self.text("log_offline_ready").format(projects=len(self._locals)))
            return
        self._status = self.text("status_checking_github")
        self.statusChanged.emit()
        self._append_activity(self.text("log_github_check"))

        def worker() -> None:
            try:
                discovery = discover_remote_projects()
                remotes = {status.entry.name: status for status in discovery.projects}
                errors: tuple[str, ...] = discovery.errors
            except RuntimeError as exc:
                remotes = fetch_all([status.entry for status in self._locals])
                detail = exc.args[0] if exc.args and isinstance(exc.args[0], str) else str(exc)
                errors = (self._t("inst_remote_unavailable", error=localize(self._lang, detail)),)
            local_by_name = {
                status.entry.name: dataclasses.replace(status, entry=remotes[status.entry.name].entry) if status.problem and status.entry.name in remotes else status
                for status in self._locals
            }
            entries = {name: status.entry for name, status in local_by_name.items()}
            entries.update({name: status.entry for name, status in remotes.items()})
            combined = [
                local_by_name.get(name, LocalStatus(entry=entry, path=self._workspace_root / name, installed=False, version=None))
                for name, entry in entries.items()
                if self._allowed(name)
            ]
            # Installed projects at the same version as GitHub may still be behind it by commits.
            same_version = {
                item.entry.name: item.path for item in combined
                if item.installed and item.version is not None
                and (remote := remotes.get(item.entry.name)) is not None and remote.version is not None
                and not item.version < remote.version and not remote.version < item.version
            }
            self._commits = commit_states(same_version)
            self._remoteResult.emit(combined, remotes, errors)

        threading.Thread(target=worker, daemon=True, name="urtc-updater-github").start()

    @Slot(str, bool)
    def performSelected(self, action: str, skip_build: bool) -> None:
        if self._busy:
            return
        selected = next((item for item in self._locals if item.entry.name == self._selected), None)
        if selected is None:
            self._append_activity(self.text("msg_select_project_first"))
            return
        if action == "install" and selected.installed:
            self._append_activity(self.text("msg_already_installed").format(name=selected.entry.name, path=selected.path))
            return
        if action == "update" and not selected.installed:
            self._append_activity(self.text("msg_not_installed_yet").format(name=selected.entry.name))
            return
        verb = self.text("action_installing" if action == "install" else "action_updating")
        self._start_operation(skip_build)
        self._begin_work()
        workspace = self._workspace_root
        self._set_busy(True, self.text("status_action_progress").format(verb=verb, name=selected.entry.name))
        self._append_activity(self.text("log_action_started").format(verb=verb, name=selected.entry.name))

        def worker() -> None:
            def report(phase: str, detail: object) -> None:
                self._operationCheckpoint.emit(phase, detail, "")

            self._actionResult.emit(
                selected.entry.name,
                install_or_update(selected.entry, workspace, build=not skip_build, progress=report),
            )

        threading.Thread(target=worker, daemon=True, name="urtc-updater-action").start()

    def preview_lines(self, selected: LocalStatus) -> list[str]:
        """What updating the project would bring, as activity lines in the window's language.
        Fetches the candidate commit and changes nothing in the checkout."""
        name = selected.entry.name
        try:
            preview = preview_update(selected.entry, self._workspace_root)
        except InstallError as exc:
            reason = localize(self._lang, exc.args[0] if exc.args else exc)
            return [self._t("log_preview_failed", name=name, reason=reason)]
        lines = [
            self._t(
                "log_preview_result", name=name, commit=preview.commit[:12], author=preview.author,
                installed=preview.installed_version, version=preview.version, signature=preview.signature,
            )
        ]
        if preview.changed_scripts:
            lines.append(self._t("log_preview_scripts", name=name, scripts=", ".join(preview.changed_scripts)))
        else:
            lines.append(self._t("log_preview_no_scripts", name=name))
        return lines

    @Slot()
    def previewSelected(self) -> None:
        if self._busy:
            return
        selected = self._selected_status()
        if selected is None:
            self._append_activity(self.text("msg_select_project_first"))
            return
        if not selected.installed:
            self._append_activity(self.text("msg_not_installed_yet").format(name=selected.entry.name))
            return
        self._begin_work()
        self._set_busy(True, self._t("log_preview_started", name=selected.entry.name))
        self._append_activity(self._t("log_preview_started", name=selected.entry.name))

        def worker() -> None:
            lines = self.preview_lines(selected)
            self._logLines.emit(lines)

        threading.Thread(target=worker, daemon=True, name="urtc-updater-preview").start()

    def restore_result(self, selected: LocalStatus) -> list[str]:
        """Puts the newest kept previous installation back; the lines to show."""
        name = selected.entry.name
        if not list_backups(self._workspace_root, name).get(name):
            return [self._t("msg_no_backup", name=name)]
        result = restore_backup(name, self._workspace_root)
        return [self._t("log_restore_finished", name=name, message=localize(self._lang, result.message))]

    @Slot()
    def restoreSelected(self) -> None:
        if self._busy:
            return
        selected = self._selected_status()
        if selected is None:
            self._append_activity(self.text("msg_select_project_first"))
            return
        self._set_busy(True, self._t("log_restore_started", name=selected.entry.name))
        self._append_activity(self._t("log_restore_started", name=selected.entry.name))

        def worker() -> None:
            self._restoreDone.emit(selected.entry.name, self.restore_result(selected))

        threading.Thread(target=worker, daemon=True, name="urtc-updater-restore").start()

    @Slot(object)
    def _on_log_lines(self, lines: object) -> None:
        for line in list(lines):  # type: ignore[call-overload]
            self._append_activity(line)
        self._working = False
        self._set_busy(False, self.text("status_ready"))

    @Slot(str, object)
    def _on_restore_done(self, name: str, lines: object) -> None:
        for line in list(lines):  # type: ignore[call-overload]
            self._append_activity(line)
        self._set_busy(False, self.text("status_ready"))
        self.refresh(False)

    @Slot(str, bool)
    def performBatch(self, action: str, skip_build: bool) -> None:
        """Run one operator-confirmed, sequential batch of safe actions.

        This is intentionally not background auto-maintenance. The user has
        explicitly selected Install-all-missing or Update-all-outdated in the
        GUI, and every child action still uses the same clone/fetch,
        anti-rollback and non-versioning build-test path as a single action.
        A failed project is recorded but does not prevent independent later
        projects from being checked, giving the operator a complete batch
        report without sacrificing any repository's fail-closed guardrails.
        """
        if self._busy:
            return
        if not self._batch_allowed():
            self._append_activity(self.text("msg_batch_not_allowed"))
            return
        if action == "install":
            targets = [item for item in self._locals if not item.installed]
        elif action == "update":
            targets = [
                item for item in self._locals
                if _state_key(item, self._remotes.get(item.entry.name), self._commits.get(item.entry.name)) in _UPDATABLE_STATES
                and not is_running_checkout(self._workspace_root / item.entry.name)
            ]
        else:
            return
        if not targets:
            self._append_activity(self.text("msg_batch_nothing_to_do"))
            return

        verb = self.text("action_installing" if action == "install" else "action_updating")
        # the shared contracts first: the build check of the others compares their copies with the folder next to them
        targets.sort(key=lambda item: item.entry.name != COMMON_REPO)
        self._batch_updated = []
        self._begin_work()
        workspace = self._workspace_root
        self._start_operation(skip_build, batch_total=len(targets))
        self._set_busy(True, self._t("status_batch_progress", verb=verb, total=len(targets)))
        self._append_activity(self._t("log_batch_started", verb=verb, total=len(targets)))

        def worker() -> None:
            outcome: list[object] = []
            for index, selected in enumerate(targets, start=1):
                if process.cancel_requested.is_set():
                    break
                self._batchProject.emit(index, len(targets), selected.entry.name)

                def report(phase: str, detail: object, *, position: int = index, total: int = len(targets), name: str = selected.entry.name) -> None:
                    self._operationCheckpoint.emit(phase, detail, f"[{position}/{total}] {name}: ")

                results = install_or_update(selected.entry, workspace, build=not skip_build, progress=report)
                if all(result.ok for result in results):
                    self._batch_updated.append(selected.entry.name)
                outcome.extend(results)
            self._actionResult.emit(self._t("batch_result_name", total=len(targets)), outcome)

        threading.Thread(target=worker, daemon=True, name="urtc-updater-batch").start()

    def selectedNotes(self) -> str:
        selected = next((item for item in self._locals if item.entry.name == self._selected), None)
        if selected is None:
            return self.text("note_default")
        if selected.problem:
            return self._t("note_manifest_problem", reason=selected.problem)
        entry = selected.entry
        tech = f"\n{self.text('note_tech').format(tech=', '.join(entry.tech))}" if entry.tech else ""
        return f"{entry.notes or self.text('notes_empty')}{tech}\n{self.text('note_build').format(build=entry.note or self.text('build_empty'))}"

    #: A property, so the panel is drawn again when the selected project or the language changes.
    notes = Property(str, selectedNotes, notify=selectionChanged)

    # -- Worker completions ----------------------------------------------
    @Slot(object, object, object)
    def _on_remote_result(self, locals_: object, remotes: object, errors: object) -> None:
        self._locals = list(locals_)  # type: ignore[arg-type]
        self._remotes = dict(remotes)  # type: ignore[arg-type]
        error_list = tuple(localize(self._lang, error) for error in errors)  # type: ignore[attr-defined]
        self.projectsChanged.emit()
        self.summaryChanged.emit()
        self.selectionChanged.emit()
        self.deployOptionsChanged.emit()
        self._set_busy(False, "; ".join(error_list[:2]) if error_list else self.text("status_ready"))
        self._append_activity(self.text("log_github_ready").format(projects=len(self._locals)))
        if self._offer_after_refresh:
            self._offer_after_refresh = False
            doctor_model = self.doctor
            if isinstance(doctor_model, DoctorModel) and doctor_model.offer_after_update(firmware_sync.SOURCE_REPO):
                self._append_activity(doctor_model.t("sync_confirm"))

    @Slot(str, object)
    def _on_action_result(self, name: str, results: object) -> None:
        outcome = list(results)  # type: ignore[arg-type]
        ok = all(result.ok for result in outcome)
        self._finish_operation(ok, outcome)
        self._working = False
        updated, self._batch_updated = self._batch_updated, []
        # asked once the window has read the folders again: while it is busy the offer is refused
        self._offer_after_refresh = firmware_sync.SOURCE_REPO in updated or (ok and name == firmware_sync.SOURCE_REPO)
        self._set_busy(False, self.text("status_ready"))
        result_key = "log_result_ok" if ok else "log_result_failed"
        self._append_activity(self.text("log_action_finished").format(name=name, result=self.text(result_key)))
        self.refresh(False)

    @Slot(str, object, str)
    def _on_operation_checkpoint(self, phase: str, message: object, prefix: str) -> None:
        # Rendered here, in the language the window has now.
        detail = prefix + localize(self._lang, message)
        step_index = next((index for index, step in enumerate(self._operation_steps) if step["id"] == phase), None)
        if step_index is None:
            return
        self._active_phase = phase
        for index, step in enumerate(self._operation_steps):
            if index < step_index and step["state"] != "skipped":
                step["state"] = "done"
            elif index == step_index and step["state"] != "skipped":
                step["state"] = "active"
        self._operation_steps[step_index]["detail"] = detail
        if self._batch_total > 1:
            phase_fraction = step_index / max(len(self._operation_steps) - 1, 1)
            self._operation_progress = int(((self._batch_current - 1 + phase_fraction) / self._batch_total) * 100)
        else:
            self._operation_progress = int((step_index / len(self._operation_steps)) * 100)
        self._append_activity(f"[{step_index + 1}/{len(self._operation_steps)}] {detail}")
        self.operationChanged.emit()

    @Slot(int, int, str)
    def _on_batch_project(self, current: int, total: int, name: str) -> None:
        self._batch_current = current
        self._batch_total = total
        self._batch_project = name
        self._active_phase = "preflight"
        for step in self._operation_steps:
            if step["state"] != "skipped":
                step["state"] = "pending"
                step["detail"] = self.text("checkpoint_waiting")
        if self._operation_steps:
            self._operation_steps[0]["state"] = "active"
        self._operation_progress = int(((current - 1) / total) * 100)
        self._append_activity(self._t("log_batch_project", current=current, total=total, name=name))
        self.operationChanged.emit()

    def _start_operation(self, skip_build: bool, *, batch_total: int = 1) -> None:
        steps = [
            ("preflight", "checkpoint_preflight"),
            ("source", "checkpoint_source"),
            ("validation", "checkpoint_validation"),
            ("build", "checkpoint_build_skipped" if skip_build else "checkpoint_build"),
            ("complete", "checkpoint_complete"),
        ]
        self._operation_steps = [
            {
                "id": phase,
                "label": self.text(label),
                "detail": self.text("checkpoint_waiting"),
                "state": "skipped" if phase == "build" and skip_build else "pending",
            }
            for phase, label in steps
        ]
        self._operation_progress = 0
        self._active_phase = "preflight"
        self._operation_visible = True
        self._batch_current = 1
        self._batch_total = batch_total
        self._batch_project = ""
        self.operationChanged.emit()

    def _finish_operation(self, ok: bool, outcome: list[object]) -> None:
        failed_step = next((result for result in outcome if not result.ok), None)
        if ok:
            for step in self._operation_steps:
                if step["state"] != "skipped":
                    step["state"] = "done"
            self._active_phase = "complete"
            self._operation_steps[-1]["detail"] = self.text("checkpoint_complete_detail")
            self._operation_progress = 100
        else:
            active = next((step for step in self._operation_steps if step["state"] == "active"), self._operation_steps[0])
            active["state"] = "failed"
            active["detail"] = localize(self._lang, failed_step.message) if failed_step is not None else self.text("checkpoint_failed")
            self._active_phase = active["id"]
        for result in outcome:
            output = getattr(result, "output", "")
            if output:
                lines = [line.strip() for line in output.splitlines() if line.strip()]
                for line in lines[-4:]:
                    self._append_activity(f"  {line[:180]}")
        self.operationChanged.emit()

    def _set_busy(self, busy: bool, status: str) -> None:
        self._busy = busy
        self._status = status
        self.busyChanged.emit()
        self.statusChanged.emit()

    def _append_activity(self, text: str) -> None:
        line = text.replace("\n", " ")
        self._activity.append(line)
        _GUI_LOGGER.info(line)
        self.activityChanged.emit()

    def _selected_status(self) -> LocalStatus | None:
        return next((item for item in self._locals if item.entry.name == self._selected), None)


def _runs_the_pending_release(root: Path) -> bool:
    """Whether this very program is the release whose first start is pending: only then does its window coming up prove that the release starts.
    A copy run from the source folder, or an older release, must leave the mark so the new one can still be rolled back."""
    if update_service.pending_first_start(root) != __version__:
        return False
    try:
        return Path(__file__).resolve().is_relative_to(Path(root).resolve())
    except OSError:
        return False


def _set_windows_app_id() -> None:
    """Gives the process its own identity on Windows, so the taskbar shows this window's icon and not the one of Python."""
    if sys.platform == "win32":
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("ElectroHobby3D.URTC.Updater")
        except (AttributeError, OSError):
            pass


def launch_qt_gui(workspace_root: Path) -> int:
    """Launch the QML desktop application and return its Qt event-loop code."""
    log_path = _setup_file_logging()
    _set_windows_app_id()
    app = QGuiApplication.instance() or QGuiApplication(sys.argv)
    app.setApplicationName("URTC-UPDATER")
    app.setApplicationDisplayName("URTC Updater")
    # Windows receives a native .ico rendered from the official SVG identity
    # asset. The SVG is a safe fallback for a fresh source checkout where the
    # generated ICO has not yet been produced.
    # The icons live inside the package, so they are there also when it is installed (by another tool, from git) and not run from its own folder.
    assets = Path(__file__).with_name("assets")
    icon = assets / "URTC_UPDATER_ICON.ico"
    if not icon.is_file():
        icon = assets / "URTC_UPDATER_ICON.svg"
    app.setWindowIcon(QIcon(str(icon)))
    engine = QQmlApplicationEngine()
    bridge = UpdaterBridge(workspace_root, log_path)
    engine.rootContext().setContextProperty("backend", bridge)
    qml_path = Path(__file__).with_name("qml") / "Main.qml"
    engine.load(QUrl.fromLocalFile(str(qml_path)))
    if not engine.rootObjects():
        return 1
    # The window is given the icon itself as well, so it does not depend on the application-wide one being picked up.
    for window in engine.rootObjects():
        if hasattr(window, "setIcon"):
            window.setIcon(app.windowIcon())
    if _runs_the_pending_release(bridge.updates.controller.service.root):
        update_service.mark_started(bridge.updates.controller.service.root)
    bridge.updates.startupCheck()  # does nothing unless the person turned the automatic check on
    code = app.exec()
    # The windows go first, while the bridge their bindings read still exists: the other way round every binding of the window reads a null `backend` while it closes and the
    # console fills with "Cannot read property ... of null".
    for window in engine.rootObjects():
        window.deleteLater()
    QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    del engine
    del bridge
    return code
