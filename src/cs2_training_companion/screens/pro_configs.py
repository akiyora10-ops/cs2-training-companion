from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Button, Checkbox, DataTable, Input, Select, Static

from ..config_utils import generate_crosshair_code, generate_full_config
from ..data_utils import load_favorites, load_pros, toggle_favorite
from ..ui_helpers import copy_text, notify


class ProConfigs(Vertical):
    TITLE = "Pro Player Configs"

    def __init__(self) -> None:
        super().__init__(id="pro-configs")
        self.all_pros = load_pros()
        self.favorites = set(load_favorites().get("pros", []))
        self.filtered = list(self.all_pros)
        self.selected = self.all_pros[0] if self.all_pros else None

    def compose(self) -> ComposeResult:
        yield Static("Pro Player Configs", classes="title")
        yield Static("Search, filter, favorite, inspect, and copy pro configs.", classes="subtitle")

        with Horizontal(classes="panel"):
            yield Input(placeholder="Search by name...", id="pro-search")
            yield Select(
                [("All roles", "all"), ("AWPer", "AWPer"), ("Rifler", "Rifler"), ("IGL", "IGL"), ("Lurker", "Lurker"), ("AWPer/IGL", "AWPer/IGL")],
                value="all",
                id="role-filter",
            )
            yield Checkbox("Favorites only", value=False, id="pro-favorites-only")

        with Horizontal():
            with Vertical(classes="panel", id="pro-table-panel"):
                table = DataTable(id="pro-table", zebra_stripes=True)
                table.cursor_type = "row"
                yield table
            with Vertical(classes="panel", id="pro-detail-panel"):
                yield Static("Select a player", id="pro-detail", classes="code")
                with Horizontal():
                    yield Button("[Copy .cfg]", id="copy-pro-cfg")
                    yield Button("[Copy Crosshair Code]", id="copy-pro-crosshair")
                    yield Button("[☆ Favorite]", id="toggle-pro-favorite")

    def on_mount(self) -> None:
        self.refresh_table()

    def refresh_table(self) -> None:
        search = self.query_one("#pro-search", Input).value.lower().strip()
        role = str(self.query_one("#role-filter", Select).value)
        favorites_only = self.query_one("#pro-favorites-only", Checkbox).value
        previous_name = self.selected.get("name") if self.selected else None
        self.filtered = [
            p for p in self.all_pros
            if search in p.get("name", "").lower()
            and (role == "all" or p.get("role") == role)
            and (not favorites_only or p.get("name") in self.favorites)
        ]
        table = self.query_one("#pro-table", DataTable)
        table.clear(columns=True)
        table.add_columns("Fav", "Name", "Team", "Role", "DPI", "Sens", "eDPI", "Res")
        for p in self.filtered:
            name = p.get("name", "")
            table.add_row(
                "★" if name in self.favorites else "☆",
                name,
                p.get("team", ""),
                p.get("role", ""),
                str(p.get("dpi", "")),
                str(p.get("sensitivity", "")),
                str(p.get("edpi", "")),
                p.get("resolution", ""),
                key=name,
            )

        if self.filtered:
            self.selected = next(
                (p for p in self.filtered if p.get("name") == previous_name),
                self.filtered[0],
            )
            self.show_detail(self.selected)
        else:
            self.selected = None
            self.query_one("#pro-detail", Static).update("No players match the current filters.")

    def show_detail(self, player: dict) -> None:
        name = player.get("name", "")
        favorite = "★" if name in self.favorites else "☆"
        detail = (
            f"{favorite} {name} ({player.get('real_name','')})\n"
            f"Team: {player.get('team','')} | Role: {player.get('role','')} | {player.get('country','')}\n"
            f"Mouse: {player.get('mouse','')}  DPI: {player.get('dpi','')}  Sens: {player.get('sensitivity','')}  eDPI: {player.get('edpi','')}\n"
            f"Res: {player.get('resolution','')} {player.get('aspect_ratio','')} {player.get('scaling','')} @ {player.get('refresh_rate','')}Hz\n\n"
            f"Current CS2 crosshair code:\n{generate_crosshair_code(player.get('crosshair', {}))}\n\n"
            f"Viewmodel:\n{player.get('viewmodel',{})}\n\n"
            f"Launch Options:\n{player.get('launch_options','')}"
        )
        self.query_one("#pro-detail", Static).update(detail)
        self.query_one("#toggle-pro-favorite", Button).label = (
            "[★ Unfavorite]" if name in self.favorites else "[☆ Favorite]"
        )

    def on_input_changed(self) -> None:
        self.refresh_table()

    def on_select_changed(self) -> None:
        self.refresh_table()

    def on_checkbox_changed(self) -> None:
        self.refresh_table()

    def on_data_table_row_selected(self, event: DataTable.RowSelected) -> None:
        key = str(event.row_key.value)
        for p in self.filtered:
            if p.get("name") == key:
                self.selected = p
                self.show_detail(p)
                break

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if not self.selected:
            return
        name = self.selected.get("name", "")
        if event.button.id == "toggle-pro-favorite":
            active = toggle_favorite("pros", name)
            self.favorites = set(load_favorites().get("pros", []))
            notify(self.app, f"{'Favorited' if active else 'Unfavorited'} {name}")
            self.refresh_table()
        elif event.button.id == "copy-pro-crosshair":
            code = generate_crosshair_code(self.selected.get("crosshair", {}))
            ok, msg = copy_text(code)
            notify(self.app, msg, not ok)
        elif event.button.id == "copy-pro-cfg":
            cfg = generate_full_config({
                "crosshair": self.selected.get("crosshair", {}),
                "viewmodel": self.selected.get("viewmodel", {}),
                "video_settings": self.selected.get("video_settings", {}),
                "sensitivity": {"sensitivity": self.selected.get("sensitivity", 1.0)},
            })
            ok, msg = copy_text(cfg)
            notify(self.app, msg, not ok)
