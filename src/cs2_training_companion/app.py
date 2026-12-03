from __future__ import annotations

from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Button, Static

from .screens.hardware import Hardware
from .screens.lineups import Lineups
from .screens.pro_configs import ProConfigs
from .screens.settings_wizard import SettingsWizard
from .screens.training import Training

SECTIONS = [
    ("settings", "Settings Wizard"),
    ("pros", "Pro Configs"),
    ("lineups", "Lineups"),
    ("hardware", "Hardware"),
    ("training", "Training"),
]


class CS2TrainingApp(App):
    CSS_PATH = "css/app.css"
    BINDINGS = [("q", "quit", "Quit"), ("?", "help", "Help"), ("ctrl+c", "quit", "Quit")]

    def __init__(self) -> None:
        super().__init__()
        self.current_section = "settings"

    def compose(self) -> ComposeResult:
        with Horizontal(id="topbar"):
            yield Static("CS2 Pro Training Companion", id="app-title")
            yield Static("Settings Wizard", id="section-indicator")

        with Horizontal():
            with Vertical(id="sidebar"):
                for section_id, title in SECTIONS:
                    active = "-active" if section_id == self.current_section else ""
                    yield Button(title, id=f"nav-{section_id}", classes=f"nav {active}")
            with Vertical(id="main-panel"):
                yield self.make_section(self.current_section)

        yield Static("? Help   q Quit   Tab Navigate", id="bottombar")

    def make_section(self, section_id: str):
        if section_id == "pros":
            return ProConfigs()
        if section_id == "lineups":
            return Lineups()
        if section_id == "hardware":
            return Hardware()
        if section_id == "training":
            return Training()
        return SettingsWizard()

    def set_section(self, section_id: str) -> None:
        self.current_section = section_id
        for button in self.query("Button.nav"):
            button.remove_class("-active")
        try:
            self.query_one(f"#nav-{section_id}", Button).add_class("-active")
        except Exception:
            pass

        title = dict(SECTIONS).get(section_id, section_id)
        self.query_one("#section-indicator", Static).update(title)

        panel = self.query_one("#main-panel", Vertical)
        for child in list(panel.children):
            if child.id != "main-panel":
                child.remove()
        panel.mount(self.make_section(section_id))

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id and event.button.id.startswith("nav-"):
            self.set_section(event.button.id.replace("nav-", "", 1))

    def action_help(self) -> None:
        self.notify("Keyboard: Tab navigate, Enter/Space activate, ? help, q quit.", title="Help")


def main() -> None:
    import sys

    if "--selftest" in sys.argv:
        import asyncio

        from .data_utils import load_lineups, load_pros

        pros = load_pros()
        lineups = load_lineups()
        total = sum(len(items) for items in lineups.values())
        print(f"pros={len(pros)} maps={len(lineups)} lineups={total}")

        async def smoke() -> None:
            app = CS2TrainingApp()
            async with app.run_test(size=(120, 40)) as pilot:
                await pilot.pause()
                for section in ("pros", "lineups", "training", "settings"):
                    await pilot.click(f"#nav-{section}")
                    await pilot.pause()

        asyncio.run(smoke())
        print("ui=ok")
        raise SystemExit(0 if pros and lineups else 1)

    CS2TrainingApp().run()
