# Verwendete Komponenten

Das Repository enthält keinen fremden Quellcode, nur Lizenztexte für den Installer. Die folgenden Komponenten werden bei der Einrichtung aus den offiziellen Paketquellen geladen.

| Komponente | Verwendung | Lizenz |
|---|---|---|
| [PySide6 Essentials und Shiboken6](https://doc.qt.io/qtforpython-6/) | Oberfläche des Windows-Programms | LGPL-3.0, alternativ GPL oder kommerziell |
| [Qt 6](https://www.qt.io/) | Bestandteil von PySide6 | LGPL-3.0, einzelne Teile abweichend |
| [comtypes](https://github.com/enthought/comtypes) | Zugriff auf die Bedienungshilfen von Windows | MIT |
| [Python](https://www.python.org/) | Laufzeitumgebung, im Installer enthalten | PSF License |
| [PyInstaller](https://pyinstaller.org/) | Bündelung, das Startprogramm ist im Installer enthalten | GPL-2.0 mit Ausnahme für beliebige Programme |
| [Inno Setup](https://jrsoftware.org/isinfo.php) | Erstellung des Installers | Inno Setup License |
| [pytest](https://pytest.org/) | Nur für Tests | MIT |

## Hinweis für fertige Programmpakete

Wer DeskNotes zusammen mit PySide6 und Qt als fertiges Paket weitergibt, muss die Bedingungen der LGPL-3.0 erfüllen. Dazu gehören der Hinweis auf die Verwendung, die Lizenztexte, der Zugang zum Quellcode der Bibliotheken und die Möglichkeit, die Bibliotheken auszutauschen. Das Repository liefert diese Bibliotheken nicht mit.

Der Installer legt die Lizenztexte und die Adressen der Quellen im Programmordner unter `licenses` ab. PySide6 und Qt liegen dort unverändert als einzelne Dateien im Ordner `_internal` und lassen sich austauschen.

## Marken

Namen fremder Produkte werden nur zur Beschreibung der Kompatibilität genannt. DeskNotes verwendet keine Logos oder Symbole von Google oder Microsoft.
