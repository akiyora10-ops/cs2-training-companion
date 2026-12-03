# CS2 Pro Training Companion

Terminal-based TUI application in Python that guides beginners through CS2 settings, pro configs, grenade lineups, hardware, and training.

![version](https://img.shields.io/badge/version-0.2.0-ff6b35)
![python](https://img.shields.io/badge/python-3.11%2B-3776AB)
![textual](https://img.shields.io/badge/TUI-Textual-5A5FE0)

## Features

- **Settings Wizard**: 7-step flow covering mouse/DPI with eDPI, resolution, crosshair (live preview + color presets), video, viewmodel, sensitivity converter, and config export
- **Pro Configs**: Searchable table of 40 pro player configs with favorites, copy/export actions, and regenerated current `CS...` crosshair share codes
- **Grenade Lineups**: **579 lineups across 10 maps** (Mirage, Dust2, Inferno, Nuke, Ancient, Anubis, Cache, Train, Overpass, Vertigo) with Smoke/Flash/Molotov/HE filters, favorites, and `goto_pos`/`next_pos` practice `.cfg` export
- **Settings Profiles**: Save and reload named wizard configurations
- **Hardware Setup**: Gear score and recommendations
- **Training Routine**: Weekly schedule, progress tracker, streaks, and training history
- **Local & Offline**: All data lives in JSON files; no backend and no runtime network required

## Download

Grab the standalone Windows executable from the
[latest release](https://github.com/akiyora10-ops/cs2-training-companion/releases/latest)
(`cs2-companion.exe`) and run it from Windows Terminal. No Python install required.

Landing page: https://akiyora10-ops.github.io/cs2-training-companion/

## Install from source

```bash
git clone https://github.com/akiyora10-ops/cs2-training-companion.git
cd cs2-training-companion
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
# source .venv/bin/activate

pip install -e .
cs2-companion
```

Or run directly:

```bash
python -m cs2_training_companion.main
```

## Controls

- `Tab` / `Shift+Tab`: move focus
- `Enter` / `Space`: activate buttons, checkboxes, and selects
- `?`: help
- `q` or `Ctrl+C`: quit

## Data

- Lineup positions come from Valve's own grenade annotations, exported to JSON by
  [moodiness/cs2-nades-helper](https://github.com/moodiness/cs2-nades-helper).
  Regenerate the bundled files with `python scripts/import_lineups.py` (build-time only).
- Favorites are stored in `data/favorites.json`, settings profiles in `data/profiles.json`,
  and training history/streaks in `data/progress.json`.
- Exports are written to `output/` or copied to the clipboard via `pyperclip`.

## Build a standalone binary

```powershell
pip install -e ".[binary]"
pyinstaller --name cs2-companion --onefile --noconfirm `
  --collect-submodules textual `
  --add-data "src/cs2_training_companion/css/app.css;cs2_training_companion/css" `
  --add-data "data;data" `
  src/cs2_training_companion/main.py
```

Verify the frozen build with `dist\cs2-companion.exe --selftest`. You can also
rebuild from the checked-in spec with `pyinstaller cs2-companion.spec`.

The executable reads bundled read-only data from the binary and writes configs,
favorites, profiles, and progress under `~/.cs2-training-companion`.

## Project Structure

```
cs2-training-companion/
  pyproject.toml
  README.md
  data/
    pros/           # Pro player JSON configs
    lineups/        # Map lineup JSON files (10 maps)
    progress.json   # Training progress (auto-created)
  docs/             # GitHub Pages landing page
  scripts/
    import_lineups.py
  output/           # Exported .cfg files
  src/
    cs2_training_companion/
      app.py
      main.py
      config_utils.py
      data_utils.py
      ui_helpers.py
      css/app.css
      screens/
        settings_wizard.py
        pro_configs.py
        lineups.py
        hardware.py
        training.py
```

## Notes

- Clipboard support depends on your environment (`pyperclip`).
- Lineup practice export is meant for local server use with `sv_cheats 1`.
- The wizard generates current CS2 `CS...` crosshair share codes via `csxhair`. Legacy `CSGO-...` codes in the bundled pro JSON are kept for reference; the app regenerates a current code from each pro's crosshair settings.
