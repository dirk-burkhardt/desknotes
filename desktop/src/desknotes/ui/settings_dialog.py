"""Dialog for the settings of the program."""

from __future__ import annotations

from dataclasses import replace

from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLineEdit,
    QVBoxLayout,
    QWidget,
)

from desknotes.i18n import LANGUAGES, current_language, load_texts, tr
from desknotes.infrastructure.storage import Settings
from desknotes.ui.widgets import create_paragraph
from desknotes.version import APP_TITLE

_TEXT_WIDTH = 470


class SettingsDialog(QDialog):
    """Edits a copy of the settings, so that cancelling has no effect."""

    def __init__(
        self, settings: Settings, starts_with_windows: bool, parent: QWidget | None = None
    ) -> None:
        super().__init__(parent)
        self._settings = settings
        self.setWindowTitle(tr("settings.title", app=APP_TITLE))

        self.label_field = QLineEdit(settings.label)
        self.language_field = QComboBox()
        for language in LANGUAGES:
            self.language_field.addItem(load_texts(language)["language.name"], language)
        self.language_field.setCurrentIndex(self.language_field.findData(current_language()))
        self.open_field = QCheckBox(tr("settings.open_on_start"))
        self.open_field.setChecked(settings.open_on_start)
        self.autostart_field = QCheckBox(tr("settings.autostart"))
        self.autostart_field.setChecked(starts_with_windows)

        form = QFormLayout()
        form.setVerticalSpacing(10)
        form.setHorizontalSpacing(16)
        form.addRow(tr("settings.label"), self.label_field)
        form.addRow(tr("settings.language"), self.language_field)
        form.addRow("", self.open_field)
        form.addRow("", self.autostart_field)

        hint = create_paragraph(tr("settings.hint"), _TEXT_WIDTH)

        buttons = QDialogButtonBox()
        self._save_button = buttons.addButton(
            tr("settings.save"), QDialogButtonBox.ButtonRole.AcceptRole
        )
        buttons.addButton(tr("settings.cancel"), QDialogButtonBox.ButtonRole.RejectRole)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        self.label_field.textChanged.connect(self._update_save_button)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 16)
        layout.setSpacing(14)
        layout.addLayout(form)
        layout.addWidget(hint)
        layout.addWidget(buttons)

    def _update_save_button(self, label: str) -> None:
        """Prevent an empty label."""
        self._save_button.setEnabled(bool(label.strip()))

    def result_settings(self) -> Settings:
        """Return the edited settings."""
        return replace(
            self._settings,
            label=self.label_field.text().strip(),
            language=self._chosen_language(),
            open_on_start=self.open_field.isChecked(),
        )

    def _chosen_language(self) -> str:
        """Return the language, but keep following the system if unchanged."""
        language = self.language_field.currentData()
        return self._settings.language if language == current_language() else language

    def result_autostart(self) -> bool:
        """Return whether the program should start with Windows."""
        return self.autostart_field.isChecked()
