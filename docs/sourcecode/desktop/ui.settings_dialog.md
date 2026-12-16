# `ui.settings_dialog`

Dialog for the settings of the program.

## `class SettingsDialog`

Edits a copy of the settings, so that cancelling has no effect.

### `SettingsDialog._update_save_button(self, label: str) -> None`

Prevent an empty label.

### `SettingsDialog.result_settings(self) -> Settings`

Return the edited settings.

### `SettingsDialog._chosen_language(self) -> str`

Return the language, but keep following the system if unchanged.

### `SettingsDialog.result_autostart(self) -> bool`

Return whether the program should start with Windows.
