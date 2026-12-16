# DeskNotes for Google Notes

DeskNotes zeigt ausgewählte Notizen aus Google Notizen (Google Keep™) als Zettel auf dem Windows-Desktop. Bearbeitet werden die Notizen weiterhin auf der normalen Webseite, die DeskNotes in einem eigenen Fenster öffnet.

Dies ist ein unabhängiges, privates Open-Source-Projekt. Es ist weder mit Google verbunden noch von Google geprüft, unterstützt oder empfohlen. Google, Google Keep und Google Chrome sind Marken von Google LLC. Microsoft Edge und Windows sind Marken von Microsoft.

## Funktionsweise

Eine Notiz erscheint als Zettel, sobald sie in Google Notizen das gewählte Label trägt, voreingestellt ist „Desktop“. Wird das Label entfernt, verschwindet der Zettel.

DeskNotes liest das geöffnete Notizfenster über die Bedienungshilfen von Windows, so wie es auch Vorleseprogramme tun. DeskNotes erhält dabei keine Zugangsdaten. Details stehen in [docs/architecture.md](docs/architecture.md).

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

1. Den Projektordner an einen festen Ort legen, zum Beispiel `%LOCALAPPDATA%\Programs\DeskNotes`.
2. Die Einrichtung wie oben beschrieben durchführen.
3. In den Einstellungen „Mit Windows starten“ aktivieren.

Für eine neue Version:

1. Versionsnummer in `desktop/src/desknotes/version.py` anpassen und [CHANGELOG.md](CHANGELOG.md) ergänzen.
2. Alle Tests ausführen und die Quellcode-Dokumentation mit `python tools/generate_source_docs.py` erneuern.
3. Prüfen, dass das Repository keine privaten Notizen oder Screenshots mit privaten Inhalten enthält.

## Entfernen

DeskNotes beenden und `scripts\uninstall.bat` ausführen, das den Autostart entfernt. Danach können der Projektordner und der Datenordner `%LOCALAPPDATA%\DeskNotes` gelöscht werden.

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
