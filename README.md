# DeskNotes for Google Notes

DeskNotes zeigt ausgewählte Notizen aus Google Notizen (Google Keep™) als Zettel auf dem Windows-Desktop. Bearbeitet werden die Notizen weiterhin auf der normalen Webseite, die DeskNotes in einem eigenen Fenster öffnet.

Dies ist ein unabhängiges, privates Open-Source-Projekt. Es ist weder mit Google verbunden noch von Google geprüft, unterstützt oder empfohlen. Google, Google Keep und Google Chrome sind Marken von Google LLC. Microsoft Edge und Windows sind Marken von Microsoft.

## Funktionsweise

Eine Notiz erscheint als Zettel, sobald sie in Google Notizen das gewählte Label trägt, voreingestellt ist „Desktop“. Wird das Label entfernt, verschwindet der Zettel.

DeskNotes liest das geöffnete Notizfenster über die Bedienungshilfen von Windows, so wie es auch Vorleseprogramme tun. DeskNotes erhält dabei keine Zugangsdaten. Details stehen in [docs/architecture.md](docs/architecture.md).

## Installieren

`DeskNotes-Setup-<Version>.exe` ausführen und dem Assistenten folgen. Python und Administratorrechte sind nicht nötig, nur Microsoft Edge oder Google Chrome. DeskNotes steht danach im Startmenü und in den Windows-Einstellungen unter „Installierte Apps“.

Für ein Update die neue Setup-Datei ausführen. Sie beendet ein laufendes DeskNotes und behält Einstellungen und Zettel.

Der Installer ist nicht digital signiert. Windows kann deshalb vor dem Start warnen. Über „Weitere Informationen“ und „Trotzdem ausführen“ geht es weiter.

Danach wie unter [Einrichtung](#einrichtung) ab Schritt 3 das Label anlegen.

## Lokal ausführen

### Voraussetzungen

Windows 10 oder 11, Python ab Version 3.10 mit dem Startprogramm `py` sowie Microsoft Edge oder Google Chrome.

### Einrichtung

1. `scripts\setup.bat` ausführen. Das Skript legt unter `desktop\.venv` eine eigene Python-Umgebung an. Administratorrechte sind nicht nötig.
2. `scripts\start.bat` ausführen. Google Notizen öffnet sich in einem eigenen Fenster.
3. Falls nötig, in diesem Fenster bei Google anmelden.
4. Das Label „Desktop“ anlegen, einer Notiz zuweisen und links im Menü auswählen. Nach wenigen Sekunden erscheinen die Zettel.

Wird der Projektordner verschoben, muss `setup.bat` erneut ausgeführt werden. Dafür vorher den Ordner `desktop\.venv` löschen.

### Bedienung

| Aktion | Wirkung |
|---|---|
| Zettel ziehen | Verschieben, der Platz bleibt gespeichert |
| Ecke unten rechts ziehen | Größe ändern |
| Doppelklick auf einen Zettel | Google Notizen öffnen |
| Rechtsklick auf einen Zettel oder das Tray-Symbol | Menü |
| Strg+Alt+N | Google Notizen öffnen |

Die Zettel aktualisieren sich, solange Google Notizen mit der Ansicht des gewählten Labels geöffnet ist. Das Fenster darf verdeckt oder minimiert sein. In anderen Ansichten und bei geschlossenem Fenster bleibt der letzte Stand sichtbar.

### Konfiguration

Label, Sprache und Startverhalten lassen sich über das Tray-Menü einstellen. Alle Werte liegen in `%LOCALAPPDATA%\DeskNotes\settings.json`.

| Einstellung | Standard | Bedeutung |
|---|---|---|
| `label` | `Desktop` | Label der Notizen, die als Zettel erscheinen |
| `language` | leer | `en` oder `de`, leer folgt der Systemsprache |
| `browser` | `auto` | `edge` oder `chrome` erzwingen, nur in der Datei änderbar. `auto` nimmt den Standardbrowser, sofern es Edge oder Chrome ist, sonst zuerst Edge |
| `open_on_start` | `true` | Google Notizen beim Programmstart öffnen |
| `notes_visible` | `true` | Zettel anzeigen |

Für Tests kann die Umgebungsvariable `DESKNOTES_DATA_DIR` einen anderen Datenordner festlegen.

### Sprachen

Die Texte liegen als `en.json` und `de.json` in `desktop/src/desknotes/locales`. Für eine weitere Sprache genügen eine Datei mit denselben Schlüsseln und ein Eintrag in `LANGUAGES` in `i18n.py`.

### Tests

```bat
desktop\.venv\Scripts\python -m pip install -e "desktop[dev]"
cd desktop && .venv\Scripts\python -m pytest
```

## Docker

Eine Ausführung in Docker ist nicht vorgesehen, weil DeskNotes Fenster auf dem Windows-Desktop anzeigt und mit dem lokal installierten Browser arbeitet. Es gibt daher keine `.env`, keine Ports und keine Verwaltungsoberflächen.

## Produktiver Einsatz und Veröffentlichung

DeskNotes benötigt keinen Server. Produktiver Einsatz bedeutet die dauerhafte Nutzung auf einem Arbeitsplatz.

Dafür wird DeskNotes mit dem Installer eingerichtet und „DeskNotes mit Windows starten“ ausgewählt.

### Installer erstellen

Einmalig nötig ist [Inno Setup 6](https://jrsoftware.org/isdl.php), auch über `winget install JRSoftware.InnoSetup`. Außerdem muss `scripts\setup.bat` ausgeführt worden sein.

Danach erstellt `scripts\build_installer.bat` die Datei `export\DeskNotes-Setup-<Version>.exe`. Die Version stammt aus `version.py`. Liegt Inno Setup in einem anderen Ordner, nennt die Umgebungsvariable `INNO_SETUP_COMPILER` den Pfad zu `ISCC.exe`.

| Datei | Aufgabe |
|---|---|
| `tools/build_installer.py` | Ablauf, Symbole und Lizenztexte |
| `packaging/desknotes.spec` | Bündelung von Programm, Python und Qt mit PyInstaller |
| `packaging/desknotes.iss` | Assistent, Verknüpfungen, Autostart und Deinstallation |

Der Ordner `export` gehört nicht zum Repository. Fertige Installer werden auf GitHub als Release angeboten.

### Neue Version

1. Versionsnummer in `desktop/src/desknotes/version.py` anpassen und [CHANGELOG.md](CHANGELOG.md) ergänzen.
2. Alle Tests ausführen und die Quellcode-Dokumentation mit `python tools/generate_source_docs.py` erneuern.
3. Prüfen, dass das Repository keine privaten Notizen oder Screenshots mit privaten Inhalten enthält.
4. Den Installer erstellen und einmal installieren, starten und deinstallieren.

## Entfernen

Eine installierte Version wird in den Windows-Einstellungen unter „Installierte Apps“ deinstalliert. Dabei fragt DeskNotes, ob auch die Einstellungen und die lokalen Kopien der Notizen entfernt werden sollen.

Bei der lokalen Ausführung DeskNotes beenden und `scripts\uninstall.bat` ausführen, das den Autostart entfernt. Danach können der Projektordner und der Datenordner `%LOCALAPPDATA%\DeskNotes` gelöscht werden.

## Fehlersuche

Der aktuelle Stand erscheint, wenn der Mauszeiger auf dem Tray-Symbol ruht. Erscheinen keine Notizen, zeigt DeskNotes einen Hinweiszettel mit den nächsten Schritten auf dem Desktop. Ein Doppelklick blendet ihn aus.

| Hinweis | Abhilfe |
|---|---|
| Bitte bei Google anmelden | Im Notizfenster anmelden |
| DeskNotes wartet auf das Label | Links in Google Notizen das Label auswählen oder in den Einstellungen ein anderes eintragen |
| Keine Notiz mit dem Label | Einer Notiz das Label geben. Es zählt das Label, nicht der Titel |
| Das Notizfenster ist nicht lesbar | Edge oder Chrome aktualisieren, mindestens auf Version 138, und das Notizfenster neu öffnen |
| Die Notizseite wurde nicht erkannt | Google hat die Seite geändert. `%LOCALAPPDATA%\DeskNotes\diagnosis.txt` enthält die technischen Angaben für eine Anpassung, ohne Notizinhalte |

## Grenzen

DeskNotes zeigt Titel, Text, Checklisten und Farben. Bilder, Zeichnungen, Aufnahmen und Erinnerungen werden nicht übernommen. Sehr lange Notizen kürzt bereits die Webseite in der Übersicht, deshalb kann auch der Zettel gekürzt sein. Änderungen von Google am Aufbau der Seite können die Aktualisierung jederzeit unterbrechen.

## Verantwortung der Nutzer

Für die Nutzung von Google Notizen gelten die [Nutzungsbedingungen von Google](https://policies.google.com/terms?hl=de). DeskNotes verwendet keine inoffizielle Google-Schnittstelle, keine Zugangsdaten, keine automatischen Klicks und keine eigenen Anfragen an Google. Eine ausdrückliche Erlaubnis von Google für diese Nutzung liegt nicht vor. Jeder Nutzer entscheidet selbst, ob er DeskNotes mit seinem Konto einsetzt.

## Lizenz und Datenschutz

DeskNotes steht unter der [MIT-Lizenz](LICENSE). Hinweise zu verwendeten Komponenten stehen in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md), Angaben zum Datenschutz in [PRIVACY.md](PRIVACY.md).
