<!-- =============================================================================
URTC-UPDATER
Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
GPL-3.0-or-later - see LICENSE
============================================================================= -->

<p align="center">
  <img src="images/URTC_UPDATER_BANNER.svg" alt="URTC-UPDATER banner" width="100%">
</p>

# 🛠️ URTC-UPDATER

<p align="center"><a href="README.md">🇺🇸 English</a> | <a href="README_spa.md">🇪🇸 Español</a> | <a href="README_fra.md">🇫🇷 Français</a> | <a href="README_ita.md">🇮🇹 Italiano</a> | 🇩🇪 <b>Deutsch</b> | <a href="README_zho.md">🇨🇳 简体中文</a> | <a href="README_jpn.md">🇯🇵 日本語</a> | <a href="README_por.md">🇵🇹 Português</a></p>

### 📦 Erkennt, installiert und aktualisiert das gesamte URTC-Ökosystem von Hand

<p align="center">
  <img src="https://img.shields.io/badge/License-GPL%203.0--or--later-blue.svg" alt="GPL 3.0 or later">
  <img src="https://img.shields.io/badge/Language-Python%203.10%2B-blue.svg" alt="Python">
  <img src="https://img.shields.io/badge/Core-stdlib%20only-brightgreen.svg" alt="stdlib-only CLI core">
  <img src="https://img.shields.io/badge/Desktop-PySide6%20%7C%20Qt%20Quick-367BF5.svg" alt="PySide6 Qt Quick desktop GUI">
</p>

> **Visueller Desktopmodus:** die Standard-Desktopoberfläche nutzt jetzt
> **Qt Quick / QML** mit der optionalen grafischen Laufzeitumgebung `PySide6`. Kern und
> `--cli` bleiben für einen Rechner ohne Bildschirm reine Standardbibliothek.
>
> **Windows-Start und Nachweise:** öffnen Sie `run-gui.vbs` (oder `run.bat`
> ohne Argumente) für den konsolenfreien Desktop-Client. Das Update-Panel zeigt
> echte Prüfpunkte für Vorabprüfung, Quelle, Manifest, Build-Test und Abschluss
> mit erfassten Nachweisen; `run.bat --cli ...` behält das Diagnose-Terminal.
> Installieren ist nur ohne lokale Kopie aktiv, Aktualisieren nur bei neuerer
> GitHub-Version. Während einer bestätigten Aktion ersetzen Prüfpunkte die
> Projektsteuerung; eine neue Projektauswahl stellt sie wieder her.
> **Alle fehlenden installieren** und **Alle veralteten aktualisieren** sind
> separat bestätigte, sequenzielle Sammelaktionen auf Basis desselben realen
> Zustands und Sicherheitswegs.

---

**Ehrlicher Zwischenstand: Was heute wirklich funktioniert:** **Reifegrad: etabliert (ein dokumentierter Durchlauf, keine nachhaltige Nutzung).** Dieses Projekt überträgt das bewährte Design von HYDRA-UMC-UPDATER (gleiche Manifest-Erkennung, Installation/Aktualisierung über einen atomar geprüften temporären Klon und Nachweisprotokoll) nur auf die Repositories des URTC-Ökosystems. Es wurde durchgängig gegen GitHub in einem isolierten Arbeitsbereich ausgeführt: Eine saubere Installation und eine spätere Aktualisierung eines echten Repositories wurden korrekt geklont, gebaut und übernommen, die vorherige Kopie blieb als Sicherung erhalten. Die Erkennungs- und Versionslogik (`registry.py`, `project_manifest.py`, `version_parse.py`, `detect.py`), der Client für den Rohinhalt von GitHub mit Wiederholungen und steigender Wartezeit und zwischengespeicherter Repository-Liste (`github_client.py`), der Commit-Vergleich (`commits.py`) und der Ablauf Klonen, Vorbereiten, Prüfen und Übernehmen (`install.py`) sind durch Tests abgedeckt (`python -m pytest`), darunter ein lokaler HTTP-Testserver und echte temporäre Git-Repositories mit lokalem Remote ohne Arbeitsverzeichnis (Bare). Die eigene Logik der Qt-Brücke läuft in den Tests ohne Bildschirm, und das Fenster mit seinen Dialogen wird ohne Bildschirm geladen, um zu prüfen, dass es sich öffnet und antwortet; sein Aussehen wird mit dem Auge geprüft, nicht durch einen Test. Die 8-Sprachen-Abdeckung von `i18n.py` wird per Test auf Schlüssel und Platzhalter geprüft, nicht auf Übersetzungsqualität. Siehe `CHANGELOG.md` für genau das, was bisher ausgeliefert wurde.

---

> **Stand von Sicherheit (Safety) und Security:** Dieses Ökosystem ist kein zertifiziertes Sicherheitssystem, und es existiert noch keine bestückte URTC-Platine. Der Haupt-Bootloader prüft Firmware-Images mit CRC32 und einem Ed25519-Eintrag gegen eine Tabelle öffentlicher Schlüssel und speichert kein Geheimnis; offizielle Releases sind mit dem Image-Signaturschlüssel der Releases signiert, Bench-Builds vertrauen dagegen einem öffentlichen Entwicklungsschlüssel (`signing_key_kind: dev`), sodass jeder ein von einem Bench-Bootloader akzeptiertes Image erzeugen kann; an eine echte Platine wurde noch nichts gesendet. Lesen Sie die [Sicherheitsbasis](https://github.com/JuanenRac/URTC-DOCS/blob/main/docs/SECURITY_BASELINE.md) und das [Bedrohungsmodell](https://github.com/JuanenRac/URTC-DOCS/blob/main/docs/THREAT_MODEL.md), bevor Sie sich bei der Sicherheit einer Person auf eine Aussage in diesem Repository verlassen.

## 📋 Auf einen Blick

| | |
|---|---|
| Version | `0.4.2` |
| Reifegrad | Etabliert |
| Tests | 1034 (`python -m pytest`) |
| Technik | Python 3.10+ / PySide6 / Qt Quick (QML) / Git / GitHub raw content |
| Ziel | Der PC der Person, die es benutzt |
| Auf echter Hardware | Nicht zutreffend: nichts hiervon läuft auf Hardware |

**Weiter zu:** [Überblick](#-überblick) · [Architektur](#-architektur) · [Sicherheit](#-sicherheit-und-schutz) · [Schnittstellen](#-schnittstellen) · [Schnellstart](#-schnellstart) · [Tests](#-tests) · [Probleme](#-fehlerbehebung) · [Struktur](#-struktur-des-repositorys) · [Verwandte](#-verwandte-projekte)

<!-- urtc-section:status_updater -->
## 🚦 Projektstatus

🟢 fertig und überprüft · 🟡 funktioniert, mit bekannten Grenzen · 🟠 halb fertig oder nicht überprüft · 🔴 nicht gemacht oder funktioniert nicht. Nichts ist grün, wenn es nie auf echter Hardware lief.

| Teil | Status | Was das Repository belegen kann |
| --- | :---: | --- |
| Software | 🟡 | Läuft am PC und gegen den Simulator; nie an einer echten Platine ausgeführt. |
| Oberfläche | 🟡 | Das Fenster läuft und wird gegen eine simulierte Platine geprüft; nicht mit einem echten Adapter probiert. |
| Tests | 🟢 | Die Testsuite besteht bei jedem Push in der CI. |
| Aktualisierungen | 🟡 | Installiert aus signierten Paketen mit Rückgängig-Funktion; nur am PC erprobt. |
| Sicherheit | 🟡 | Releases werden mit Ed25519 signiert und vor der Nutzung geprüft; der Umgang mit den Schlüsseln wurde von niemand anderem geprüft. |
| Sprachen und Barrierefreiheit | 🟡 | Oberfläche und Hilfe gibt es in acht Sprachen; die Bedienung per Tastatur und Screenreader wurde nicht getestet |
| Dokumentation | 🟡 | README in acht Sprachen und Referenzdokumente; die Übersetzungen wurden nicht von Muttersprachlern geprüft. |

<!-- /urtc-section:status_updater -->

## 🎯 Überblick

URTC-UPDATER ist ein kleines Tool: standardmäßig mit Fenster-GUI, mit `--cli`
als vollständige Kommandozeile. Es soll auf dem eigenen Windows/Linux/macOS-Rechner
eines Entwicklers laufen (jeder Arbeitsbereich mit derselben Verzeichnisanordnung) und
beantwortet drei Fragen zu jedem anderen echten Projekt, das es über das
`urtc.project.json`-Manifest der jeweiligen Nachbarkopie entdeckt. Die
Anzahl der Projekte ist hier nie fest eingetragen, da sie mit dem Ökosystem wächst:

1. **Was ist hier tatsächlich installiert, und in welcher Version?**
2. **Was ist die neueste auf GitHub veröffentlichte Version?**
3. **Falls GitHub neuer ist, ein Projekt oder eine bestätigte sequenzielle Sammelaktion wählen.**

Dieser letzte Punkt ist bewusst und nicht verhandelbar: Dieses Tool ändert
nie ein Projekt aus eigener Initiative. Eine Aktion für ein ausgewähltes
Projekt verlangt immer eine ausdrückliche Bestätigung. Die GUI kann auch
**Alle fehlenden installieren** oder **Alle veralteten aktualisieren**
anbieten; beides sind getrennt bestätigte, sequenzielle Sammelaktionen mit
denselben Manifest-, Versions- und Sicherheitsprüfungen. Es gibt kein
unbeaufsichtigtes nächtliches Auto-Update.

Jedes echte URTC-Repository deklariert `deployment_target: "user-pc"` - in diesem
Ökosystem gibt es im Gegensatz zu HYDRA-UMC keine CM5-/Server-Rolle. Firmware-Repos
(URTC, URTC-SMART-RACK, URTC-VISION-TOOL) werden weiterhin VON einem Arbeitsplatz aus
kompiliert und geflasht, sie laufen danach nur nicht dort; das eigene `deploy`-Feld von
`registry.py` verzeichnet das (siehe Abschnitt 3), und der Filter der Projekttabelle der
GUI beginnt immer bei „alles anzeigen“, da es keine plattformspezifische Teilmenge gibt,
die als Standard sinnvoll wäre.

Illustratives Beispiel (die genaue Projektanzahl und jede Versionsnummer
unten sind für die Form der Ausgabe frei erfunden, kein echter erfasster
Lauf - die echte Anzahl ist immer das, was `registry.py` heute entdeckt,
niemals eine in diesem Dokument fest codierte Zahl):

```
$ urtc-updater --cli status
Workspace root: /home/user/GitHub
PROJECT       MATURITY     ROLE      STACK           LOCAL     GITHUB    STATE
-------------------------------------------------------------------------------
URTC          functional   firmware  firmware-c      0.3.0     0.3.1     OUTDATED
URTC-FLASHER  functional   tool      python-qtquick  0.2.1     0.2.1     up to date
URTC-TESTER   functional   tool      python-qtquick  0.2.2     0.2.2     NEW COMMITS

3/3 installed, 1 outdated, 1 with new commits at the same version
Run `urtc-updater update <project>` to update one by hand - never automatic, see this tool's own README.

$ urtc-updater --cli update URTC
Updating URTC into /home/user/GitHub ...
OK  Updated /home/user/GitHub/URTC to v0.3.1 (commit 1a2b3c4d5e6f) after a verified build; previous installation kept at /home/user/GitHub/URTC.backup-1a2b3c4d
```

`urtc-updater` ohne Argumente aufzurufen (oder per Doppelklick) öffnet
stattdessen dieselbe Information in einer dunklen Desktop-Bedienoberfläche:
ein Bereich **Lokales Ökosystem** mit Live-Kennzahlen zu
Erkennung/Installation/Aktualisierung, ein manifestgesteuerter **Projektregister**-Baum und ein Bereich **Sicheres Update** für das ausgewählte Projekt.
Das Layout macht die echten Schutzvorkehrungen sichtbar: Erkennung per
Manifest, genau eine ausdrückliche Projektaktion, manuelle Bestätigung,
optionaler Build und eine Aktivitätsspur auf dem Bildschirm; das gesamte
Protokoll wird außerdem in eine Datei unter `~/.urtc_updater/logs`
geschrieben (die neuesten 20 bleiben erhalten).

## 🧩 Rolle in URTC

URTC-UPDATER ist das Programm, das einen PC mit den URTC-Repositorys auf dem neuesten Stand hält. Es findet jedes Projekt neben sich anhand des Manifests, das jedes Repository trägt, sagt, welche Version installiert ist und welche GitHub hat, und installiert oder aktualisiert nach einer ausdrücklichen Bestätigung jeweils ein Projekt, indem es das `build-test`-Skript dieses Projekts ausführt und selbst nichts baut. Es ändert nichts aus eigener Initiative: Eine Robotersteuerungszelle darf nie über Nacht aktualisiert werden, ohne dass eine Person genau diese Aktion freigibt. Es installiert auch die Desktop-Programme (den Flasher, den Tester und sich selbst) aus dem signierten Paket ihres Releases und kann ein Firmware-Image, dessen Release-Signatur es geprüft hat, an URTC-FLASHER übergeben, das das Flashen übernimmt.

## 🏛️ Architektur

<p align="center">
  <img src="images/architecture.svg" alt="Architektur von URTC-UPDATER: wer es nutzt, was es enthält und wovon es abhängt" width="100%">
</p>

Wie die Teile dieses Repositorys zusammenpassen: wer es nutzt, was es enthält und wovon es abhängt. Das Bild wird aus `docs/architecture.json` gezeichnet und gegen den Code geprüft.

### Wie eine Prüfung oder Aktualisierung wirklich funktioniert

- **Versionsquelle**: Die Version eines Projekts steht in einer Quelldatei dieses Projekts (`pyproject.toml`, `Cargo.toml`, `version.go`, `package.json`, `version.properties`, `pubspec.yaml` oder ein Firmware-`#define`, je nach Technik), die der eigene `bump.py`-Schritt schreibt, und dieser Schritt hat nie ein Git-Tag oder ein GitHub-Release erzeugt. Deshalb liest dieses Werkzeug genau diese Datei direkt vom Standard-Branch über den Raw-Content-Host von GitHub - nicht über die Releases-API, die jedes Projekt als ohne Releases melden würde.
- **Lokale Erkennung**: Für jedes entdeckte Projekt wird
  geprüft, ob ein Verzeichnis mit genau diesem Namen unter der
  Wurzel des Arbeitsbereichs existiert (das Standard-Layout des Ökosystems - jedes
  Projekt als Geschwisterverzeichnis, genau das, was die eigenen Build-Skripte
  von URTC-FLASHER/URTC-TESTER bereits voraussetzen), und falls ja,
  wird dessen eigene lokale Kopie derselben Versionsdatei gelesen.
- **Eine einzige Implementierung zum Auslesen der Version** (`version_parse.py`) wird
  zwischen dem lokalen Lesen und dem GitHub-Abruf geteilt, sodass eine
  lokale Kopie und ein GitHub-Abruf niemals von zwei unabhängig
  auseinanderdriftenden regulären Ausdrücken interpretiert werden.
- **Installieren/Aktualisieren**: `git clone` (Installation) baut
  danach als separaten Schritt. Das Aktualisieren einer BEREITS
  BESTEHENDEN Kopie ist stattdessen atomar-durch-Verifikation: der
  Kandidat wird geklont, per Fast-Forward gemergt (nie ein erzwungener
  Reset, sodass echte lokale Änderungen laut fehlschlagen statt verworfen
  zu werden) und ZUERST in einem vollständig unabhängigen Vorbereitungsklon
  gebaut/verifiziert - die laufende Installation wird nur (über zwei
  aufeinanderfolgende Verzeichnis-Umbenennungen, die vorherige
  Installation bleibt unter `<name>.backup-xxxxxxxx` erhalten, statt gelöscht zu
  werden) angefasst, wenn dieser Vorbereitungs-Build tatsächlich erfolgreich
  ist. Ein Build-Fehler, eine abweichende oder veränderte lokale Kopie, ein
  Absturz oder eine volle Festplatte an jedem Punkt vor dieser
  endgültigen Übernahme lassen die vorherige Installation vollständig
  unangetastet und weiterhin betriebsbereit - siehe den eigenen
  Docstring von `clone_or_pull` in `install.py`. Das eigene Git-Remote
  des Vorbereitungsklons wird gleich nach dessen Erstellung auf das echte
  GitHub-Upstream zurückgesetzt (ein einfacher lokaler Klon würde
  andernfalls weiterhin auf den alten Installationspfad zeigen und nach
  der Übernahme still alle künftigen Updates beenden), und die echten
  lokalen Daten der installierten Kopie (alles, was Git als
  unversioniert oder ignoriert betrachtet - `data/settings.json` und
  Ähnliches, ohne regenerierbare Build-Artefakte) werden vor dem Bauen
  in den Vorbereitungsklon übernommen, sodass der echte Betriebszustand eines
  Projekts ein Update übersteht, statt in der aufbewahrten `.backup-xxxxxxxx`-
  Kopie gestrandet zu bleiben. So oder so wird das
  eigene `build-test.sh`/`build-test.bat` dieses Projekts (die nicht-
  versionierende Prüfung - siehe Abschnitt 3) ausgeführt, falls
  vorhanden. Dieses Tool reimplementiert nie die eigenen Build-Schritte
  eines Projekts.

### Architektur und Designentscheidungen

- **Qt-Quick-GUI standardmäßig, `--cli` für den Betrieb ohne Bildschirm.** `main.py` prüft
  `--cli`, bevor die optionale PySide6-Laufzeitumgebung importiert wird, sodass der CLI-Modus
  auf einem wirklich bildschirmlosen Rechner ohne Display und Desktop-Abhängigkeit
  funktioniert. Ohne Argumente startet der QML-Client, sofern die Laufzeitumgebung installiert
  ist; die ältere Tkinter-Oberfläche bleibt nur als vorübergehender Kompatibilitäts-Fallback.
- **Die Fenster-GUI ist echt und spricht 8 Sprachen (`i18n.py`) - `--cli` absichtlich nicht.** Jedes Widget sowie der Text jedes Prüfpunkte und jedes Fehlers einer Installation oder Aktualisierung erscheint in der im Auswahlfeld gewählten Sprache (en/es/fr/it/de/zh/ja/pt, europäisches Portugiesisch für pt), entnommen einer gespeicherten Einstellung oder der Systemsprache. Installations- und Update-Schritte werden als Nachrichtencodes samt Parametern weitergegeben und erst das Fenster macht Text daraus, sodass ein Sprachwechsel sie neu darstellt. Projekt- und Familiennamen sowie die `notes`/`tech`-Texte jedes Projekts bleiben unübersetzt: Das Manifest ist ihre einzige Quelle der Wahrheit. Die Ausgabe von `--cli` bleibt absichtlich Englisch, weil sie für Skripte und Pipes gedacht ist.
- **`deploy` ist eine Klassifizierung, keine Einschränkung.** Ein erster Entwurf dieser
  Anpassung übernahm die GUI-Voreinstellung von HYDRA-UMC-UPDATER wörtlich - der
  Deploy-Filter stand unter Linux auf `"cm5"` - ohne zu prüfen, dass kein echtes
  URTC-Repository dieses Deployment-Ziel je deklariert (alle sind `"user-pc"`: Firmware
  wird VON einem Arbeitsplatz kompiliert und geflasht und läuft danach nie dort). Die GUI
  hätte unter Linux mit einer leeren Tabelle geöffnet. Behoben: Der Filter beginnt hier
  immer bei „alles anzeigen“, da es in diesem Ökosystem keine CM5-/Server-Rolle gibt, für
  die man einen Sonderfall bräuchte. Das `deploy`-Feld von `registry.py` („cm5“ /
  „user-pc“ / „mobile“ / „wearable“ / „dev-server“) verzeichnet weiterhin die
  Klassifizierung je Repository-Manifest - es wird nur nie als Startvorgabe verwendet.
- **Keine technikspezifische Build-Logik in diesem Tool.** Das Ökosystem umfasst mehrere Werkzeugketten (Python, Rust, Go, Node/TS, Android/Kotlin, Flutter, ARM-Firmware). Den Build jedes Projekts hier nachzubauen würde eine zweite Stelle schaffen, die behauptet, ihn zu kennen, und garantiert vom Skript des Projekts selbst abweicht. `install.py` führt stattdessen das versionsneutrale `build-test.sh` des Projekts aus (`build-test.bat` unter Windows) und scheitert sicher, wenn eine Kopie keines hat. Die Build-Skripte, die die Version erhöhen (`build.sh` und ähnliche), führt dieses Tool nie aus.
- **GitHub-Rohinhalt, nicht die Releases-API.** Siehe Abschnitt 2 oben -
  die Versionierungskonvention dieses Ökosystems erzeugt nie ein
  Tag/Release, daher wäre die Releases-API hier schlicht falsch, nicht nur
  weniger bequem.
- **Ein vorübergehender Netzwerkfehler wird wiederholt; eine
  endgültige Antwort nie.** Jede echte
  GitHub-Anfrage (`_urlopen_with_retries` in `github_client.py`)
  wiederholt bis zu 3-mal mit steigender Wartezeit, aber nur, wenn die Verbindung
  überhaupt keine Antwort erhalten hat (DNS/Timeout/Reset), und bei einem 403 oder 429 mit `Retry-After` von höchstens 60 Sekunden (das sekundäre Limit, es wird abgewartet). Ein echter
  HTTP-Status, den GitHub tatsächlich zurückgegeben hat - 404, 500, ein längeres `Retry-After`, das stündliche Limit -
  wird nie wiederholt: GitHub hat bereits geantwortet, und ein erneuter
  Versuch würde nur mehr Anfragelimit für dasselbe Ergebnis verbrauchen.
- **Ein fehlerhafter entfernter Katalog schlägt mit einer klaren Fehlermeldung fehl; ein
  fehlerhaftes Projekt nicht.** Wenn die GitHub-Repository-Liste selbst
  nicht erreichbar oder nicht auswertbar ist, löst `discover_remote_projects()`
  eine Ausnahme aus, und die Desktop-Brücke fällt auf die lokal entdeckte
  Projektliste zurück, statt einen defekten oder leeren Scan anzuzeigen. Das
  fehlerhafte Manifest eines einzelnen Repositories wird dagegen in die eigene
  `errors`-Liste dieses Scans isoliert und bricht die Entdeckung des
  restlichen Katalogs nie ab - ein echter Test mit Testserver
  (`tests/test_github_client.py`) belegt beide Pfade.
- **Die CLI bleibt explizit; GUI-Sammelaktionen bleiben bestätigt.** Die
  CLI-Befehle `install`/`update` erwarten einen Projektnamen. Die GUI kann
  **Alle fehlenden installieren** oder **Alle veralteten aktualisieren**, aber
  nur nach separater Bestätigung und nacheinander durch dieselben
  Sicherheitsprüfungen. Es gibt kein unbeaufsichtigtes automatisches Update.
- **Nur Standardbibliothek.** `urllib` für die GitHub-Abrufe
  (`github_client.py`), `subprocess` für git-/Build-Skript-Aufrufe
  (`install.py`), sonst nichts - dass ein Tool, das für die
  Abhängigkeits-Gesundheit ALLER anderen Projekte verantwortlich ist,
  selbst ohne Abhängigkeiten bleibt, ist bewusst.
- **Bekannte Vereinfachung:** Ein Repository aus mehreren unabhängig versionierten Binärdateien (URTC hat vier: Haupt- und Slave-Controller, Anwendung und Bootloader) wird über EINE Version verfolgt, die sein eigenes `urtc.project.json` in `native_version` angibt. Das beantwortet „ist dieses Repository ungefähr aktuell“, ersetzt aber nicht die komponentenweise Versionsprüfung eines Flashvorgangs.

<!-- urtc-section:updates -->
### So wird aktualisiert

Dieses Programm kann nach einer neueren Version seiner selbst suchen: Die Schaltfläche „Nach Updates suchen“ fragt GitHub einmal und bietet ein signiertes Paket nur an, wenn es für Ihr System ist und neuer. Nichts wird von selbst geprüft oder installiert, solange Sie die Prüfung nicht einschalten, und ein Update braucht Ihre Bestätigung. Das Paket muss zu seinem SHA-256 und zur Signatur des im Programm angehefteten Release-Schlüssels passen; die vorherige Version bleibt erhalten und wird von selbst wiederhergestellt, wenn die neue nicht startet. `urtc-updater --cli package list|check|install|rollback` macht dasselbe auf der Kommandozeile für Flasher und Tester, und `install --file` funktioniert ohne Netzwerk.
<!-- /urtc-section:updates -->

<!-- urtc-section:screenshots -->
## 🖼️ Screenshots

Aufgenommen auf einem Prüfstand mit erfundenen Beispieldaten und ohne eine echte Anlage dahinter.

<p align="center">
  <img src="images/screenshots/deck.png" alt="Hauptfenster" width="100%">
</p>

<p align="center"><em>Das Fenster über einem Arbeitsbereich mit der Familie darin: jedes Projekt mit Reifegrad, Stack und lokaler Version sowie die sicheren Aktualisierungsaktionen.</em></p>

<p align="center">
  <img src="images/screenshots/packages.png" alt="Pakete" width="100%">
</p>

<p align="center"><em>Das Paket-Fenster: die Programme der Familie, die ein Release als signiertes Paket veröffentlicht, jedes prüft sein eigenes Release.</em></p>

<p align="center">
  <img src="images/screenshots/history.png" alt="Verlauf" width="100%">
</p>

<p align="center"><em>Das Verlaufsfenster: alle Protokolle, die die Programme zu jeder Platine geschrieben haben, das neueste zuerst, jedes für sich geprüft, mit einer Spalte Signatur, die sagt, ob es signiert ist, mit welchem Ihrer Schlüssel, oder ob es ungültig ist.</em></p>

<p align="center">
  <img src="images/screenshots/updates.png" alt="Nach Updates suchen" width="100%">
</p>

<p align="center"><em>Das Update-Fenster: ein neueres signiertes Paket wird erst nach Ihrer Bestätigung installiert.</em></p>
<!-- /urtc-section:screenshots -->

## 🔒 Sicherheit und Schutz

| Bedrohung | Abwehr |
|---|---|
| Eine Aktualisierung, die niemand freigegeben hat, etwa nachts auf einer Robotersteuerungszelle | Nichts ändert sich von selbst: Eine Aktion an einem Projekt braucht eine ausdrückliche Bestätigung, ein Stapel wird gesondert bestätigt und läuft Projekt für Projekt |
| Eine kaputte oder halbfertige Aktualisierung macht eine funktionierende Installation unbrauchbar | Der Kandidat wird geklont, per Fast-Forward zusammengeführt (nie ein erzwungenes Zurücksetzen, sodass lokale Änderungen laut scheitern) und zuerst in einem Vorbereitungsklon gebaut; die laufende Installation wird nur durch zwei Ordnerumbenennungen ersetzt, wenn dieser Build besteht, und die vorherige bleibt als `<Name>.backup-xxxxxxxx` erhalten |
| Eine Prüfung, die hier nicht laufen kann | Ein Build-Test, der 75 meldet, bedeutet: Die Validierung ist nicht verfügbar; die Aktualisierung wird abgelehnt, außer die Person akzeptiert sie in den Einstellungen |
| Ein Commit, den niemand signiert hat | Eine Revision ohne gültige Signatur wird standardmäßig abgelehnt; mit `"signature_policy": "warn"` wird sie mit einer Warnung installiert |
| Ein manipuliertes Paket | Ein Paket wird nur akzeptiert, wenn Größe, SHA-256 und Ed25519-Signatur passen und es – wenn es heruntergeladen wird – von den Download-Hosts von GitHub kommt (ein Paket auf der Platte wird gegen sein `.sha256` und `.sig` geprüft); es wird nur nach einer Bestätigung installiert, nie während eine andere Installation läuft, und die vorherige Version lässt sich wiederherstellen |
| Die Spur dessen, was getan wurde, geht verloren | Jede Installation, Aktualisierung und Wiederherstellung wird mit Zeit, Rechner und Benutzer in ein durch Hashes verkettetes Protokoll geschrieben |

Der Rest der Richtlinie folgt, in den Worten des Programms.

**Was der Build-Test antworten darf:** Exit-Code 0 bedeutet validiert, jeder andere Code bedeutet fehlgeschlagen, außer 75: Das bedeutet, dass die Validierung *nicht verfügbar* ist (ein benötigtes Werkzeug ist nicht installiert). Das wird so gemeldet und das Update abgelehnt, es sei denn, Sie akzeptieren es, indem Sie `validation_unavailable` in den Einstellungen auf `accept` setzen (oder `URTC_UPDATER_ACCEPT_UNAVAILABLE_VALIDATION=1`). Ein Build-Test soll den Baum so hinterlassen, wie er ihn vorgefunden hat: Ändert er eine von git verfolgte Datei, wird sie vor der Übernahme auf den eingecheckten Inhalt zurückgesetzt, und die Schritte nennen sie.

**Signierte Commits (standardmäßig verlangt; die Rückkehr zu einer bloßen Warnung ist eine ausdrückliche Entscheidung):** eine Revision ohne gültige Signatur (`git verify-commit`: GPG-Schlüsselbund oder SSH mit `"allowed_signers_file"` / `URTC_UPDATER_ALLOWED_SIGNERS`) wird abgelehnt. Mit `"signature_policy": "warn"` in `~/.urtc_updater_settings.json` (oder `URTC_UPDATER_REQUIRE_SIGNED=0`, oder `--no-require-signed` für einen Lauf; das ältere `"require_signed_commits": false` bedeutet dasselbe) wird sie trotzdem installiert, und die Schritte im Fenster und in der Kommandozeile sagen, dass sie nicht signiert ist. Mit dem Standard (`"signature_policy": "require"` oder `URTC_UPDATER_REQUIRE_SIGNED=1`; das ältere `"require_signed_commits": true` bedeutet dasselbe) muss der Kandidat - das `HEAD` eines neuen Klons oder das geladene `FETCH_HEAD` eines Updates - `git verify-commit` bestehen, bevor sein Manifest gelesen oder irgendetwas gebaut wird; ein abgelehnter Kandidat lässt den installierte Kopie unberührt. Standardmäßig zählt nur der SSH-Schlüssel des Betreuers (sein öffentlicher Teil ist im Updater enthalten, es ist nichts einzurichten). Um anderen Schlüsseln zu vertrauen (optional), tragen Sie deren Fingerabdrücke (GPG oder SSH `SHA256:...`) in `"trusted_signers"` / `URTC_UPDATER_TRUSTED_SIGNERS` ein oder nennen eine eigene `allowed_signers_file`; eine leere Liste (`[]`) akzeptiert jede Signatur, die git akzeptiert.

**Sicherheitsoptionen (beide standardmäßig an; änderbar über die Schaltfläche Sicherheit im Fenster, den Befehl `security`, die Einstellungsdatei, die Umgebung und die Kommandozeile):** Neben dem Verlangen signierter Commits kann der Updater *vor der Build-Prüfung* eines Kandidaten nachfragen (`"confirm_before_build": true`, der Standard; `URTC_UPDATER_CONFIRM_BUILD=1`, `--confirm-build`). Er lädt und validiert den Kandidaten, zeigt Projekt, Commit, Autor, Signatur und die geänderten Build- oder Werkzeugskripte und führt nichts aus, bis Sie antworten; gibt es weder Fenster noch Terminal zum Fragen, bricht er sicher ab: Er führt nichts aus, installiert nichts und sagt, wie zu antworten ist. Unbeaufsichtigte Läufe antworten ausdrücklich mit Ja über `--yes`, `URTC_UPDATER_ASSUME_YES=1` oder die Einstellung „assume_yes_without_asking“: true (standardmäßig aus). Mit `"signature_policy": "warn"` und `"confirm_before_build": false` kehrt man zum bisherigen Verhalten zurück. `--require-signed` / `--no-require-signed` und `--confirm-build` / `--no-confirm-build` gelten für einen Lauf, und ein Lauf, der einen in den gespeicherten Einstellungen aktiven Schutz ausschaltet, sagt das; das Fenster und `urtc-updater --cli security --require-signed off` fragen nach, bevor eine niedrigere Stufe gespeichert wird. Eine Einstellungsdatei, die existiert, aber nicht gelesen werden kann, zählt als „Signaturen verlangt“, bis sie repariert oder entfernt wird. Der Build-Prüfung wird außerdem `URTC_PYTHON` mitgegeben, der Interpreter, der den Updater ausführt, damit ein Projekt mit diesem Python testet und nicht mit dem, das das System zuerst findet.

Signierte Releases und Ihre lokale Arbeit: Ist der neueste Commit nicht mit einem vertrauenswürdigen Schlüssel signiert, genügt das signierte Tag des letzten Releases, und dieses Release wird installiert. Ein Update übernimmt dist/, Ihre Git-Einstellungen und Hooks sowie alles, was sich geändert hat, während die neue Kopie geprüft wurde; es wird abgelehnt, wenn der Checkout Stashes, nie gepushte Commits oder verknüpfte Arbeitskopien enthält oder solange ein Programm daraus läuft. Ein mittendrin abgebrochener Austausch wird beim nächsten Start rückgängig gemacht, und das Aufräumen von Kopien entfernt nie die einzige Kopie eines Projekts.

**Zeitgrenzen, Abbrechen und was nie überschrieben wird:** Ein git-Befehl, der länger als 15 Minuten dauert, oder eine Build-Prüfung, die länger als eine Stunde dauert, wird beendet (`git_timeout_seconds` und `build_timeout_seconds` in `~/.urtc_updater_settings.json`), die Schaltfläche Abbrechen des Fensters stoppt den laufenden Vorgang, und git wartet nie auf ein Passwort. Eine Erstinstallation, die abgelehnt wird oder ihre Prüfung nicht besteht, bleibt nicht installiert. Eine Aktualisierung wird abgelehnt, wenn die neue Version eine Datei dort mitbringt, wo Sie eine eigene ignorierte haben, und ein Ordner, den Sie durch eine Verknüpfung oder Junction ersetzt haben, ist danach noch eine Verknüpfung.

## 🔌 Schnittstellen

Das Programm öffnet das Qt-Quick-Fenster, wenn es ohne Argumente gestartet wird, und hat mit `--cli` eine vollständige Befehlszeile (ohne Bildschirm und ohne PySide6): `status [--offline]`, `install PROJEKT`, `update PROJEKT [--preview]`, `restore-backup PROJEKT [--list]`, `clean-backups [--keep N] [--dry-run]`, `check [--notify] [--quiet]` (Exit-Code 10, wenn etwas aktualisiert werden kann), `package list|check|install|rollback`, `evidence [--export FILE]` und `security`. Jeder Befehl, jede Option und jeder Exit-Code mit echter Ausgabe steht in [docs/CLI_REFERENCE.md](docs/CLI_REFERENCE.md); das Fenster ist in [docs/QML_DESKTOP_GUI.md](docs/QML_DESKTOP_GUI.md) beschrieben. Was die Wartungs- und Arbeitsplatzbefehle tun:

- **Aufbewahrte frühere Installationen.** Jede Aktualisierung behält die ersetzte Installation in `<Name>.backup-xxxxxxxx`. Pro Projekt bleiben die 2 neuesten erhalten (`"backups_to_keep"` in `~/.urtc_updater_settings.json` ändert die Zahl), ältere werden nach einer erfolgreichen Aktualisierung entfernt. `urtc-updater --cli clean-backups [--keep N] [--dry-run]` entfernt sie auf Wunsch, zusammen mit jedem versteckten temporären Ordner, den ein abgestürzter Lauf hinterlassen hat.
- **Optional: Installation aus dem signierten Paket eines Releases.** `urtc-updater --cli package list|check|install|rollback` installiert ein Programm (den Flasher, den Tester oder diesen Updater) aus dem `.zip` / `.tar.gz` seines Releases statt aus Klon und Build. Angeboten wird nur eine strikt höhere Version, nur von den Download-Hosts von GitHub, und das Paket muss zu Größe und SHA-256 laut Ankündigung und zur Ed25519-Signatur des im Programm angehefteten Release-Schlüssels passen; ein Paket, das eine Prüfung nicht besteht, wird gelöscht. Vor der Installation wird gefragt (`--yes` antwortet für Skripte), die zwei neuesten Releases bleiben erhalten und `rollback` zeigt wieder auf das vorherige. `install --file PAKET` arbeitet mit einer Datei auf der Platte samt `.sha256` und `.sig` daneben, ohne Netzwerk. Das Fenster hat eine Schaltfläche „Nach Updates suchen“ für den Updater selbst mit denselben Regeln; die automatische Prüfung beim Start ist eine Option, standardmäßig aus. Mit auf einem Computer erzeugten Paketen getestet, noch nicht mit einem veröffentlichten Release.
- **Ein Fenster Pakete und ein Fenster Hilfe.** Die Schaltfläche „Pakete“ listet die signierten Pakete von Flasher, Tester und diesem Updater: Jede Zeile prüft ihre Version, wenn Sie „Nach Updates suchen“ drücken, lädt das Paket herunter und prüft es, fragt vor der Installation und kehrt zur vorherigen Version zurück, mit denselben Regeln und Sicherheitsoptionen wie der Befehl `package`; solange ein Projekt installiert oder aktualisiert wird, wird nichts installiert. Die Schaltfläche „Hilfe“ öffnet eine Anleitung in fünf Schritten in der Sprache des Fensters.
- **Eine wiederherstellen.** `urtc-updater --cli restore-backup <PROJEKT> [--backup ORDNER] [--list]` stellt eine aufbewahrte Installation wieder her. Die ersetzte Installation bleibt ebenfalls erhalten, der Tausch lässt sich also rückgängig machen. Das Fenster bietet neben Auswahl aktualisieren dieselben zwei Aktionen: Vorschau des Updates (was es bringen würde, ohne etwas zu ändern) und Vorherige Version wiederherstellen.
- **Gleiche Version, neue Commits.** Die Version ändert sich nur bei einem Release-Build; `status` vergleicht deshalb auch den Commit jedes installierten Projekts mit dem des Remotes (`git ls-remote`) und zeigt `NEW COMMITS`, wenn GitHub Arbeit hat, die der Kopie fehlt. Das Fenster zeigt denselben Zustand und bietet die Aktualisierung an.
- **Ansehen vor dem Bestätigen.** `urtc-updater --cli update <PROJEKT> --preview` lädt den Kandidaten und zeigt Commit, Autor, Version, Signaturstatus und die Build- oder Werkzeugdateien, die er ändert, ohne die Kopie anzufassen.
- **Nur benachrichtigen.** `urtc-updater --cli check [--notify] [--quiet]` listet auf, was aktualisiert werden könnte, und ändert nichts. Es endet mit Code 10, wenn etwas aktualisiert werden kann, damit eine geplante Aufgabe eine Person benachrichtigen kann; `--notify` zeigt zusätzlich eine Desktop-Benachrichtigung. Es endet mit Code 11, wenn etwas nicht geprüft werden konnte (GitHub hat nicht geantwortet, Commits ließen sich nicht vergleichen, ein Manifest ist unlesbar) und sonst nichts ansteht.
- **Nachweise.** Jede Installation, Aktualisierung und Wiederherstellung wird mit Zeit, Rechner und Benutzer in `.urtc-updater/evidence.jsonl` festgehalten, jede Zeile per Hash mit der vorherigen verkettet. `urtc-updater --cli evidence [--export DATEI]` prüft die Kette und kann sie als ein JSON-Dokument exportieren.
- **Stationsprofile.** `"profiles"` in der Einstellungsdatei nennt die Projekte, mit denen ein Rechner arbeitet, und ob Sammelaktionen erlaubt sind; `--profile NAME` (oder `"profile"` in den Einstellungen) beschränkt `status`, `check`, `install` und `update` darauf, und das Fenster folgt demselben Profil.

- **Verlauf der Versuche.** Die Schaltfläche **Verlauf** in der oberen Leiste zeigt die Installations- und Update-Versuche des Arbeitsbereichs als Nachweisdatensätze (`urtc-evidence/1`); die Nachweisdatei mit ihrer Hash-Kette bleibt unverändert, das Fenster arbeitet auf einer zweiten Ansicht unter `.urtc-updater/common`. Jede Zeile zeigt die Art, das Ergebnis, das Werkzeug, die Platine und die Versionen, die neuesten zuerst; ein nach dem Schreiben bearbeiteter Eintrag, eine Datei, die kein JSON ist, oder ein Eintrag eines anderen Formats wird als ungültig angezeigt, mit dem, was nicht stimmt. Die Liste lässt sich nach Ergebnis und Text filtern oder auf die fehlgeschlagenen Einträge beschränken; sie liest den Ordner bei jedem Öffnen neu, zeigt höchstens 500 Zeilen (und nennt die Gesamtzahl) und ändert nichts auf dem Datenträger. Es ist dasselbe Fenster in URTC-FLASHER, URTC-TESTER und URTC-UPDATER, aus URTC-COMMON geteilt, in den acht Sprachen. Auf der Kommandozeile listet `urtc-updater --cli evidence --history FOLDER [--json]` die Einträge eines Ordners auf, prüft jeden und endet mit Status 1, wenn einer ungültig ist; es liest nur.

- **Ein Fenster Firmware und `firmware sync`.** Die Schaltfläche **Firmware** fragt nach einem Firmware-Image (ein Feld und eine Dateiauswahl), prüft auf Wunsch dessen Release-Signatur und öffnet den installierten Flasher mit dem ausgewählten Image, nach denselben Regeln wie `firmware check` und `firmware open`: eine fehlende oder falsche Signatur wird abgelehnt, der Grund wird in der Sprache des Fensters genannt, und von hier aus wird nichts auf eine Platine geschrieben. Optional kopiert `urtc-updater --cli firmware sync [--dry-run] [--yes]` das neueste Image jeder Art aus `URTC/firmware` nach `URTC-FLASHER/firmware`, nachdem jedes gegen die Release-Signatur geprüft wurde, zeigt, was es tun wird, und fragt vorher (ohne Terminal wird nichts kopiert); die ersetzten Images werden in den Arbeitsbereich verschoben, nie gelöscht. `--option on` lässt `update URTC` mit derselben Frage enden; die Option ist standardmäßig aus. Wird eines davon abgelehnt, wird gar nichts kopiert.

## 🚀 Schnellstart

```bash
chmod +x build.sh   # einmalig
./build.sh          # erstellt .venv, pip install -e ., Compile-Check von allem
./run.sh                              # Fenster-GUI (standardmäßig)
./run.sh --cli status                 # was installiert ist, lokale vs. GitHub-Version
./run.sh --cli status --offline       # dasselbe, ohne GitHub-Prüfung
./run.sh --cli install <PROJEKT-NAME> # klont + baut ein noch nicht installiertes Projekt
./run.sh --cli update  <PROJEKT-NAME> # aktualisiert + baut ein bereits installiertes Projekt neu
```

Unter Windows: `build.bat`, dann `run.bat` (GUI) / `run.bat --cli status`
/ `run.bat --cli install <Name>` / `run.bat --cli update <Name>`.

Die bevorzugte GUI braucht die optionale Qt-Laufzeitumgebung (`pip install -e ".[gui]"`;
`build.bat`/`build.sh` installieren sie bereits). `--cli` hat keine GUI-
Abhängigkeit und ist der richtige Einstieg für einen Rechner ohne Bildschirm.
Ohne Qt bleibt das alte Tkinter-Fenster nur ein Kompatibilitäts-Fallback.

<!-- urtc-section:compatibility -->
### Voraussetzungen und Kompatibilität

Welche Versionen der URTC-Programme zusammenarbeiten und welche Protokollversion jede spricht, steht in der Kompatibilitätstabelle, die URTC-COMMON erzeugt: [docs/COMPATIBILITY.md](https://github.com/JuanenRac/URTC/blob/main/docs/COMPATIBILITY.md). Die Notizen einer Version der Repositories, die `tools/changelog_section.py` mitführen (die Firmware, der Flasher, der Tester und der Updater), sind der Abschnitt des CHANGELOG dieser Version, gefolgt von dieser Tabelle: `python tools/changelog_section.py VERSION --compat`.
<!-- /urtc-section:compatibility -->

## 🧪 Tests

Die Suite hat 1034 Tests (`QT_QPA_PLATFORM=offscreen python -m pytest tests -q`; einige werden übersprungen, wenn eine optionale Abhängigkeit fehlt): die Erkennung und die Manifeste, der eine Versionsparser, der GitHub-Client gegen einen lokalen Server (Wiederholungen, Fehler, ein fehlerhafter Katalog), Installation und Aktualisierung auf echten lokalen Git-Repositories (Vorbereitung, Übernahme, Sicherung, Ablehnungen, ein Build-Test, der 75 meldet, Sicherheit des Arbeitsbereichs), Wiederherstellen und Aufräumen von Sicherungen, die Richtlinie für signierte Commits, die Sicherheitsoptionen, signierte Pakete und ihr Zurückrollen, die Nachweiskette, Einstellungen und Profile, die Fenstertexte in den acht Sprachen und die Qt-Brücke sowie die Bilder der Fensteranleitung, ohne Bildschirm gezeichnet. `python -m mypy` und `ruff check .` laufen in der CI.

### Betrieb und Werkzeuge

* **Erster Start eines aktualisierten Programms:** Der Starter (`src/urtc_updater/urtc_pkg/launcher.py`) startet die Version, auf die `current.txt` zeigt, und kehrt von selbst zur vorherigen zurück, wenn ein erster Start scheitert (er endet mit einem Fehler, bevor das Programm `mark_started` gemeldet hat). Wird `URTC_UPDATE_FIRST_START_MIN_S` auf eine Sekundenzahl über null gesetzt, gilt auch ein erster Start als gescheitert, der früher mit Code 0 endet; ohne Wert, mit 0 oder einem negativen Wert ändert sich nichts, ein Kommandozeilenprogramm, das absichtlich schnell endet, ist also nicht betroffen.

## 🏗️ Build und Veröffentlichung

`build.sh` / `build.bat` erstellen die `.venv`, installieren das Paket (`pip install -e .`, mit der Qt-Laufzeitumgebung für das Fenster) und prüfen alles per Kompilierung; `build-test.sh` / `build-test.bat` prüfen ohne Installation; `run.sh` / `run.bat` öffnen das Fenster oder mit `--cli` die Befehlszeile; `run-gui.vbs` öffnet es unter Windows ohne Konsolenfenster. Eine verpackte eigenständige ausführbare Datei wird noch nicht gebaut.

## 🩺 Fehlerbehebung

- `status` zeigt `?` bei der GitHub-Version eines Projekts: GitHub konnte dafür nicht gelesen werden. Die Spalte STATE nennt den Grund (zum Beispiel `installed, GitHub unknown (HTTP 404)` oder einen Hinweis auf das Anfragelimit).
- `status` zeigt `-` für GitHub ohne angezeigten Fehler: führen Sie
  `status` aus (ohne `--offline`) - `-` erscheint nur, wenn die
  GitHub-Prüfung komplett übersprungen wurde.
- `install`/`update` scheitert mit „No non-versioning build-test.sh/.bat found“: Diese Kopie hat kein `build-test.sh` (`build-test.bat` unter Windows). Aktualisieren Sie das Projekt selbst oder prüfen Sie es von Hand; dieses Tool führt nie stattdessen ein Build-Skript aus, das die Version erhöht.
- `update` wird wegen lokaler Arbeit abgelehnt (nicht eingecheckte Änderungen, Stashes, nie gepushte Commits, abweichender Verlauf oder eine lokale Datei dort, wo die neue Version eine mitbringt): Die Meldung sagt, was es ist. Lösen Sie das im Verzeichnis des Projekts (`git status`), bevor Sie es erneut versuchen. Dieses Werkzeug setzt eine Arbeitskopie nie gewaltsam zurück.

## 📂 Struktur des Repositorys

<p align="center">
  <img src="images/repository-structure.svg" alt="Struktur des Repositorys URTC-UPDATER" width="100%">
</p>

<details>
<summary>Textversion des Baums</summary>

```text
URTC-UPDATER/
├── src/urtc_updater/                                  das Programm: Erkennung, Versionen, Installation und Aktualisierung, Sicherheit, signierte Pakete, das Qt-Quick-Fenster und seine Texte in acht Sprachen
├── tests/                                             echte Tests für jedes Modul
├── docs/                                              Befehlsreferenz, Oberfläche und Fensteranleitung
├── tools/                                             Build-Prüfung, Screenshots, Symbol, Release-Pakete und gemeinsame Werkzeuge
├── images/                                            Banner und Bilder dieses READMEs
├── .github/                                           CI- und Paket-Workflows, Issue- und PR-Vorlagen
├── build.sh build.bat                                 Build-Skripte
├── build-test.sh build-test.bat                       Build- und Testskripte, die im Repository nichts ändern
├── test.sh test.bat                                   führen die Tests aus
├── run.sh run.bat                                     starten das Programm
├── urtc.project.json                                  Manifest: Version, Rolle, Reifegrad und Build-Befehl
├── CHANGELOG.md                                       was sich in jeder Version geändert hat
├── SECURITY.md SUPPORT.md LICENSE                     Sicherheitsrichtlinie, Support und Lizenz
├── NOTICE                                             Lizenzen der enthaltenen Fremdteile
├── CONTRIBUTING.md CODE_OF_CONDUCT.md                 wie man mitwirkt, und der Verhaltenskodex
├── .gitattributes .gitignore                          Git-Einstellungen
├── run-gui.vbs                                        Windows-Starter ohne Konsolenfenster
├── bump.py bump_version.py bump_manifest_version.py   Skripte, die die Version erhöhen
├── urtc_i18n.lock.json                                Sperre der Fenstertexte
├── LICENSE.md .env.example                            Dokumentationslizenz und Variablen
└── pyproject.toml requirements-dev.lock ruff.toml     Paket, festgelegte Werkzeuge, Lint-Einstellungen und die Sperre der Texte
```

</details>

Die kommentierte Liste jeder Quelldatei, eine Zeile je Datei, steht in [docs/SOURCE_MAP.md](docs/SOURCE_MAP.md).

## 🗺️ Roadmap und bekannte Grenzen

- Eine verpackte eigenständige ausführbare GUI-Datei (PyInstaller, nach der
  eigenen `build_exe.bat`/`.sh`-Konvention von URTC-FLASHER/URTC-TESTER) für eine
  Doppelklick-Installation ganz ohne `pip`/venv-Schritt - heute braucht
  die GUI noch vorher `./build.sh`, genau wie die CLI.
- Optionale Abhängigkeits-Vorprüfung pro Projekt (eine fehlende
  arm-none-eabi-gcc-/Node-Werkzeugkette melden, bevor ein `install`
  mittendrin fehlschlägt).
- Komponentenweise Nachverfolgung für die eigene Mehrbinär-Firmware von
  URTC (siehe die „bekannte Vereinfachung“ in Abschnitt 3),
  sobald ein echter Bedarf über die heute verfolgte einzelne
  repräsentative Komponente hinaus besteht.

## 🌍 Sprachen

README und Texte gibt es auf Englisch, Spanisch, Französisch, Italienisch, Deutsch, Chinesisch, Japanisch und europäischem Portugiesisch.

## 🔗 Verwandte Projekte

URTC besteht aus unabhängigen Repositories mit jeweils eigener Version, eigenen Tests und eigenem README. Das ist die Familie, nach Gruppen:

* **URTC Tool Platform:**
  * [URTC](https://github.com/JuanenRac/URTC) - Firmware der Werkzeugkopf-Platine (25 Werkzeugprofile, CAN-Bootloader) und die Referenz des CAN-Protokolls.
  * [URTC-COMMON](https://github.com/JuanenRac/URTC-COMMON) - das CAN-Protokoll einmal als Daten geschrieben (Spezifikation, erzeugte Tabellen, Konformitätsvektoren) und der Code, den die Programme teilen.
  * [URTC-FLASHER](https://github.com/JuanenRac/URTC-FLASHER) - Desktop-Werkzeug, das die Platinen-Firmware über CAN oder über SWD/JTAG aktualisiert.
  * [URTC-GATEWAY](https://github.com/JuanenRac/URTC-GATEWAY) - Gateway vor dem CAN-Bus: lässt nur gelistete Kennungen durch, begrenzt ihre Rate und verlangt einen Sitzungsschlüssel.
  * [URTC-SMART-RACK](https://github.com/JuanenRac/URTC-SMART-RACK) - hardwareunabhängige C-Logik und Befehlsprotokoll für eine Werkzeugablage mit Vorheizen und Lebenszyklusverfolgung.
  * [URTC-TESTER](https://github.com/JuanenRac/URTC-TESTER) - Desktop-Live-Tester für den CAN-Bus, der die Bedienelemente und die Telemetrie des von einer Platine gemeldeten Werkzeugprofils zeigt.
  * [URTC-VISION-TOOL](https://github.com/JuanenRac/URTC-VISION-TOOL) - Sensor-Frame-Protokoll in C und ein Python-Thermo-/RGB-Begleiter für einen Inspektions-Werkzeugkopf.
  * [URTC-WEB-STUDIO](https://github.com/JuanenRac/URTC-WEB-STUDIO) - Browser-App, die die Platine über Web Serial und SLCAN flasht und testet, ohne Installation.
* **Ecosystem Operations:**
  * [URTC-DEVTOOLS](https://github.com/JuanenRac/URTC-DEVTOOLS) - die gemeinsamen Repository-Werkzeuge der Familie als versionierter Satz, mit einer Sperrdatei, die eine bearbeitete von einer veralteten Kopie unterscheidet.
  * [URTC-DOCS](https://github.com/JuanenRac/URTC-DOCS) - Architektur, Schnittstellen, Sicherheitsbasis und erzeugter Katalog des Ökosystems sowie die Werkzeuge, die alle Repositories vergleichen.
  * **URTC-UPDATER** (dieses Repository) - Desktop-Werkzeug, das die Repositories der URTC-Familie erkennt, installiert und aktualisiert, jeweils eine ausdrückliche Aktion.

**Schwesterprojekte (unabhängig, mit derselben Basis und denselben Werkzeugen):**

* **[HYDRA-UMC-DOCS](https://github.com/JuanenRac/HYDRA-UMC-DOCS)** - Schwesterprojekt: das Dokumentationszentrum von HYDRA-UMC, einem unabhängigen Ökosystem, das Basis und Werkzeuge mit diesem teilt
* **[ARMOR-DOCS](https://github.com/JuanenRac/ARMOR-DOCS)** - Schwesterprojekt: das Dokumentationszentrum von A.R.M.O.R., dem Sicherheits-Ökosystem, ebenfalls unabhängig und auf derselben Basis
* **[JuanenRac](https://github.com/JuanenRac/JuanenRac)** - das Profil und das Status-Dashboard aller Ökosysteme

## 📚 Dokumentation

- **[docs/WINDOW_GUIDE.md](docs/WINDOW_GUIDE.md)** — ein Rundgang durch das Fenster mit Bildern: das Hauptfenster, die Hilfe und das Update-Fenster.
- **[docs/CLI_REFERENCE.md](docs/CLI_REFERENCE.md)** — jeder `--cli`-Unterbefehl, echte Ausgabe aus einem echten installierten Lauf, und der Exit-Code-Vertrag.
- **[docs/QML_DESKTOP_GUI.md](docs/QML_DESKTOP_GUI.md)** — wie der Qt-Quick/QML-Desktop-Client aufgebaut ist und wie er eine echte Bedienoberfläche über demselben Backend bleibt, das auch `--cli` verwendet, statt einer zweiten Implementierung.
- **[Änderungsprotokoll dieses Repositorys](CHANGELOG.md)**
- Fragen, Ideen und Meldungen: electrohobby3d@gmail.com

## 🤝 Mitwirken und Community

* Führen Sie vor einem Pull Request `URTC_CI=1 python tools/ci_validate.py` aus: Es muss bestehen. Siehe [CONTRIBUTING.md](CONTRIBUTING.md) und den [Verhaltenskodex](CODE_OF_CONDUCT.md).
* Das README gibt es in acht Sprachen: Eine Textänderung wird in allen acht Dateien vorgenommen, und die mit anderen Repositories geteilten Abschnitte schreibt `tools/readme_sections.py` von URTC-COMMON.
* Eine Änderung am CAN-Protokoll beginnt in URTC-COMMON (`spec/can_protocol.json`) und gelangt über die geprüfte Kopie in dieses Repository.
* Beschreiben Sie nichts als auf einer Platine funktionierend, was nur gebaut wurde.
* Melden Sie eine Schwachstelle privat: [SECURITY.md](SECURITY.md). Fragen, Ideen und Meldungen: electrohobby3d@gmail.com ([SUPPORT.md](SUPPORT.md)).

## 👤 AUTOR

**JuanenRac** (Electro Hobby 3D)
📧 electrohobby3d@gmail.com
📺 [youtube.com/@electrohobby3d](https://youtube.com/@electrohobby3d)

## 📜 LIZENZ

GPL-3.0-or-later - siehe [LICENSE](LICENSE).
