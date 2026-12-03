from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.widgets import Button, ListItem, ListView, Static, Tab, Tabs

from ..data_utils import load_favorites, load_lineups, toggle_favorite
from ..ui_helpers import copy_text, notify, save_text


LINEUP_TYPES = ("All", "Favorites", "Smoke", "Flash", "Molotov", "HE")


class Lineups(VerticalScroll):
    TITLE = "Grenade Lineups"

    def __init__(self) -> None:
        super().__init__(id="lineups")
        self.all_lineups = load_lineups()
        self.favorites = set(load_favorites().get("lineups", []))
        self.current_map = next(iter(self.all_lineups), "Mirage")
        self.current_type = "All"
        self.selected_lineup = None

    def compose(self) -> ComposeResult:
        total = sum(len(items) for items in self.all_lineups.values())
        yield Static("Grenade Lineups - Local Server Practice", classes="title")
        yield Static(
            f"{total} lineups across {len(self.all_lineups)} maps. "
            "Enable sv_cheats 1 on a local server before using setpos/setang commands.",
            classes="subtitle",
        )

        map_names = list(self.all_lineups.keys()) or ["Mirage"]
        yield Tabs(
            *(Tab(f"{name} ({len(self.all_lineups.get(name, []))})", id=name) for name in map_names),
            id="map-tabs",
        )

        with Horizontal(classes="panel"):
            yield Tabs(*(Tab(name, id=name) for name in LINEUP_TYPES), id="type-tabs")
            with Horizontal():
                yield Button("[Copy Commands]", id="copy-lineup")
                yield Button("[Export All as .cfg]", id="export-practice")
                yield Button("[☆ Favorite]", id="toggle-lineup-favorite")

        with Horizontal():
            with Vertical(classes="panel", id="lineup-list-panel"):
                yield ListView(id="lineup-list")
            with VerticalScroll(classes="panel", id="lineup-detail-panel"):
                yield Static("Select a lineup", id="lineup-detail", classes="code")

    def on_mount(self) -> None:
        self.refresh_list()

    def _favorite_key(self, lineup: dict) -> str:
        return f"{self.current_map}:{lineup.get('name', '')}"

    def refresh_list(self) -> None:
        previous = self.selected_lineup.get("name") if self.selected_lineup else None
        lv = self.query_one("#lineup-list", ListView)
        lv.clear()
        for lineup in self.all_lineups.get(self.current_map, []):
            key = self._favorite_key(lineup)
            if self.current_type == "Favorites" and key not in self.favorites:
                continue
            if self.current_type not in {"All", "Favorites"} and lineup.get("type") != self.current_type:
                continue
            star = "★" if key in self.favorites else "☆"
            label = f"{star} {lineup.get('name', '')} | {lineup.get('side', '')} | {lineup.get('type', '')}"
            lv.append(ListItem(Static(label), name=lineup.get("name", "")))
        self.selected_lineup = None
        self.query_one("#lineup-detail", Static).update("Select a lineup")
        self.query_one("#toggle-lineup-favorite", Button).label = "[☆ Favorite]"
        if previous:
            for lineup in self.all_lineups.get(self.current_map, []):
                if lineup.get("name") == previous:
                    self.selected_lineup = lineup
                    self.show_detail(lineup)
                    break

    def on_tabs_tab_activated(self, event: Tabs.TabActivated) -> None:
        if event.tabs.id == "map-tabs":
            self.current_map = str(event.tab.id)
        elif event.tabs.id == "type-tabs":
            self.current_type = str(event.tab.id)
        self.refresh_list()

    def on_list_view_selected(self, event: ListView.Selected) -> None:
        name = event.item.name
        for lineup in self.all_lineups.get(self.current_map, []):
            if lineup.get("name") == name:
                self.selected_lineup = lineup
                self.show_detail(lineup)
                break

    def show_detail(self, lineup: dict) -> None:
        key = self._favorite_key(lineup)
        favorite = "★" if key in self.favorites else "☆"
        commands = f"{lineup.get('setpos', '')}\n{lineup.get('setang', '')}"
        detail = (
            f"{favorite} {lineup.get('name', '')} [{lineup.get('side', '')} - {lineup.get('type', '')}]\n\n"
            f"{commands}\n\n"
            f"Aim: {lineup.get('aim', '')}\n"
            f"Video: {lineup.get('youtube', '')}"
        )
        self.query_one("#lineup-detail", Static).update(detail)
        self.query_one("#toggle-lineup-favorite", Button).label = (
            "[★ Unfavorite]" if key in self.favorites else "[☆ Favorite]"
        )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "toggle-lineup-favorite" and self.selected_lineup:
            key = self._favorite_key(self.selected_lineup)
            active = toggle_favorite("lineups", key)
            self.favorites = set(load_favorites().get("lineups", []))
            notify(self.app, f"{'Favorited' if active else 'Unfavorited'} {self.selected_lineup.get('name', '')}")
            self.refresh_list()
        elif event.button.id == "copy-lineup" and self.selected_lineup:
            text = f"{self.selected_lineup.get('setpos', '')}\n{self.selected_lineup.get('setang', '')}"
            ok, msg = copy_text(text)
            notify(self.app, msg, not ok)
        elif event.button.id == "export-practice":
            cfg = self.build_practice_cfg()
            ok, msg = save_text(cfg, f"{self.current_map.lower()}_practice.cfg")
            notify(self.app, msg, not ok)

    def build_practice_cfg(self) -> str:
        lineups = self.all_lineups.get(self.current_map, [])
        lines = [
            f"// {self.current_map} grenade practice - generated by CS2 Training Companion",
            "sv_cheats 1",
            "",
            "// Type goto_pos to teleport to the current lineup, next_pos to advance.",
        ]
        if not lineups:
            lines.append("echo No lineups available for this map.")
            return "\n".join(lines)

        total = len(lineups)
        for index, lineup in enumerate(lineups, start=1):
            next_index = index + 1 if index < total else 1
            lines.append(
                f"alias pos{index} \"{lineup.get('setpos', '')}; {lineup.get('setang', '')}; "
                f"alias goto_pos pos{index}; alias next_pos pos{next_index}\""
            )

        lines.extend([
            "",
            'alias goto_pos "pos1"',
            f'alias next_pos "pos{2 if total > 1 else 1}"',
            "",
        ])
        return "\n".join(lines)
