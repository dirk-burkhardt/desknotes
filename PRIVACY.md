# Datenschutz

DeskNotes for Google Notes verarbeitet Notizen ausschließlich auf dem Rechner des Nutzers. Das Projekt betreibt keinen Server, enthält keine Telemetrie und übermittelt keine Daten an den Entwickler oder an Dritte.

## Welche Daten gelesen werden

DeskNotes liest über die Bedienungshilfen von Windows Titel, Text, Checklisten und Farbe der Notizen, die im Notizfenster mit dem gewählten Label angezeigt werden. Notizen ohne dieses Label werden nicht übernommen. Passwörter, Cookies und Zugangsdaten werden weder gelesen noch gespeichert.

Die Bedienungshilfen erlauben technisch auch das Lesen anderer Fenster. DeskNotes beschränkt sich auf das selbst geöffnete Notizfenster oder ein Fenster mit dem Titel von Google Notizen. Darin wird nur die Seite `https://keep.google.com` gelesen. Um das Notizfenster zu finden, vergleicht DeskNotes die Titel geöffneter Browserfenster, ohne sie zu speichern.

## Welche Daten gespeichert werden

Im Ordner `%LOCALAPPDATA%\DeskNotes` liegen die zuletzt gelesenen Notizen, die Plätze der Zettel und die Einstellungen. Die Dateien sind nicht verschlüsselt und durch das Windows-Benutzerkonto geschützt. Wird der Ordner gelöscht, sind alle Daten von DeskNotes entfernt. Die Notizen bei Google bleiben davon unberührt.

## Diagnose

DeskNotes speichert den technischen Aufbau der zuletzt gelesenen Seite als `diagnosis.txt` im Datenordner. Die Datei enthält Elementtypen, CSS-Klassen, Farben und Textlängen, aber keine Inhalte. Technische Fehler stehen in `desknotes.log`. Beide Dateien werden nicht automatisch versendet.

## Google

Der Aufruf von Google Notizen erfolgt im normalen Browser. Dafür gilt die Datenschutzerklärung von Google.
