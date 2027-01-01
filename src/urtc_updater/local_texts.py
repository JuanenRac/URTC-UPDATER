# =============================================================================
# URTC-UPDATER - Texts kept in this repository: local_texts.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""The texts of the states and messages that are specific to how this program installs and updates, in the eight languages. ``i18n.py`` adds them to
the ones generated from the shared catalog (translations_data.py)."""
from __future__ import annotations

_KEYS = (
    "state_commits_unchecked",
    "state_manifest_unreadable",
    "note_manifest_problem",
    "settings_not_saved",
    "cancel_button",
    "log_cancel_requested",
    "inst_timed_out",
    "inst_cancelled",
    "inst_new_install_not_kept",
    "inst_local_file_clash",
)

_TEXTS: dict[str, tuple[str, ...]] = {
    "en": (
        "same version, commits not checked",
        "installed, manifest unreadable",
        "The manifest of this folder cannot be read: {reason}",
        "NOT saved: the settings file {path} cannot be written (or cannot be read).",
        "Cancel",
        "Cancelling the operation...",
        "'{command}' did not finish in {seconds} s and was stopped.",
        "Cancelled: the operation was stopped.",
        "Nothing was installed. {reason}",
        "{path} was not updated: the new version brings files where you have your own with other contents ({files}). Move or rename them and try again.",
    ),
    "es": (
        "misma versión, commits sin comprobar",
        "instalado, manifiesto ilegible",
        "No se puede leer el manifiesto de esta carpeta: {reason}",
        "NO se ha guardado: no se puede escribir (o leer) el fichero de ajustes {path}.",
        "Cancelar",
        "Cancelando la operación...",
        "'{command}' no terminó en {seconds} s y se ha detenido.",
        "Cancelado: la operación se ha detenido.",
        "No se ha instalado nada. {reason}",
        "{path} no se actualizó: la versión nueva trae ficheros donde tienes los tuyos con otro contenido ({files}). Muévelos o cámbiales el nombre e inténtalo de nuevo.",
    ),
    "de": (
        "gleiche Version, Commits nicht geprüft",
        "installiert, Manifest nicht lesbar",
        "Das Manifest dieses Ordners kann nicht gelesen werden: {reason}",
        "NICHT gespeichert: Die Einstellungsdatei {path} kann nicht geschrieben (oder nicht gelesen) werden.",
        "Abbrechen",
        "Der Vorgang wird abgebrochen...",
        "'{command}' wurde nach {seconds} s nicht fertig und wurde beendet.",
        "Abgebrochen: Der Vorgang wurde beendet.",
        "Es wurde nichts installiert. {reason}",
        "{path} wurde nicht aktualisiert: Die neue Version bringt Dateien mit, wo Sie eigene mit anderem Inhalt haben ({files}). Verschieben oder umbenennen Sie diese und versuchen Sie es erneut.",
    ),
    "fr": (
        "même version, commits non vérifiés",
        "installé, manifeste illisible",
        "Le manifeste de ce dossier est illisible : {reason}",
        "NON enregistré : impossible d'écrire (ou de lire) le fichier de réglages {path}.",
        "Annuler",
        "Annulation de l'opération...",
        "'{command}' n'a pas terminé en {seconds} s et a été arrêté.",
        "Annulé : l'opération a été arrêtée.",
        "Rien n'a été installé. {reason}",
        "{path} n'a pas été mis à jour : la nouvelle version apporte des fichiers là où vous avez les vôtres avec un autre contenu ({files}). Déplacez-les ou renommez-les puis réessayez.",
    ),
    "it": (
        "stessa versione, commit non verificati",
        "installato, manifesto illeggibile",
        "Impossibile leggere il manifesto di questa cartella: {reason}",
        "NON salvato: impossibile scrivere (o leggere) il file delle impostazioni {path}.",
        "Annulla",
        "Annullamento dell'operazione...",
        "'{command}' non è terminato in {seconds} s ed è stato fermato.",
        "Annullato: l'operazione è stata fermata.",
        "Non è stato installato nulla. {reason}",
        "{path} non è stato aggiornato: la nuova versione porta file dove hai i tuoi con un contenuto diverso ({files}). Spostali o rinominali e riprova.",
    ),
    "ja": (
        "同じバージョン、コミット未確認",
        "インストール済み、マニフェストを読めません",
        "このフォルダーのマニフェストを読めません：{reason}",
        "保存できませんでした：設定ファイル {path} に書き込めません（または読み込めません）。",
        "キャンセル",
        "操作をキャンセルしています...",
        "'{command}' は {seconds} 秒以内に終わらなかったため停止しました。",
        "キャンセルしました：操作を停止しました。",
        "何もインストールされていません。{reason}",
        "{path} は更新されませんでした：新しいバージョンには、内容の異なるご自身のファイルがある場所にファイルが含まれています（{files}）。移動または名前を変更してから、もう一度実行してください。",
    ),
    "zh": (
        "版本相同，提交未检查",
        "已安装，清单无法读取",
        "无法读取此文件夹的清单：{reason}",
        "未保存：无法写入（或读取）设置文件 {path}。",
        "取消",
        "正在取消操作...",
        "'{command}' 未在 {seconds} 秒内结束，已被停止。",
        "已取消：操作已停止。",
        "未安装任何内容。{reason}",
        "{path} 未更新：新版本在您自己的内容不同的文件所在位置带来了文件（{files}）。请移动或重命名后重试。",
    ),
    "pt": (
        "mesma versão, commits por verificar",
        "instalado, manifesto ilegível",
        "Não é possível ler o manifesto desta pasta: {reason}",
        "NÃO foi guardado: não é possível escrever (ou ler) o ficheiro de definições {path}.",
        "Cancelar",
        "A cancelar a operação...",
        "'{command}' não terminou em {seconds} s e foi parado.",
        "Cancelado: a operação foi parada.",
        "Nada foi instalado. {reason}",
        "{path} não foi atualizado: a versão nova traz ficheiros onde tem os seus com outro conteúdo ({files}). Mova-os ou mude-lhes o nome e tente de novo.",
    ),
}

LOCAL: dict[str, dict[str, str]] = {code: dict(zip(_KEYS, texts, strict=True)) for code, texts in _TEXTS.items()}
