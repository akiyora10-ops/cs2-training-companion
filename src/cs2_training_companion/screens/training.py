from __future__ import annotations

from datetime import date, timedelta

from textual.app import ComposeResult
from textual.containers import Vertical, VerticalScroll
from textual.widgets import Button, Checkbox, DataTable, Static

from ..data_utils import load_progress, save_progress


class Training(VerticalScroll):
    TITLE = "Training Routine"

    SCHEDULE = [
        ("Mon", "Aim (Aim Botz)", "30min", "Aim training, flicks, tracking"),
        ("Tue", "Utility (lineups)", "30min", "Practice smokes/flashes on local server"),
        ("Wed", "Deathmatch", "30min", "DM with focus on crosshair placement"),
        ("Thu", "Retakes / Anti-strat", "30min", "Retake servers or team drills"),
        ("Fri", "Aim + Utility", "30min", "Mix aim and lineup reps"),
        ("Sat", "Ranked / Scrim", "60min", "Apply skills in real matches"),
        ("Sun", "Rest / VOD review", "30min", "Review demos, rest hands/eyes"),
    ]

    def __init__(self) -> None:
        super().__init__(id="training")
        self.progress = load_progress()

    def compose(self) -> ComposeResult:
        yield Static("Training Routine", classes="title")
        yield Static("Weekly plan, progress tracking, and streak history.", classes="subtitle")

        with Vertical(classes="panel"):
            table = DataTable(id="training-table", zebra_stripes=True)
            table.add_columns("Day", "Focus", "Duration", "Activity")
            for row in self.SCHEDULE:
                table.add_row(*row)
            yield table

        with Vertical(classes="panel"):
            yield Static("Progress Tracker", classes="title")
            yield Checkbox("Settings finalized", value=self.progress.get("settings_finalized", False), id="p-settings")
            yield Checkbox("Crosshair set", value=self.progress.get("crosshair_set", False), id="p-crosshair")
            yield Checkbox("Mirage lineups practiced", value=self.progress.get("lineups_practiced", {}).get("Mirage", False), id="p-mirage")
            yield Checkbox("Dust2 lineups practiced", value=self.progress.get("lineups_practiced", {}).get("Dust2", False), id="p-dust2")
            yield Checkbox("Inferno lineups practiced", value=self.progress.get("lineups_practiced", {}).get("Inferno", False), id="p-inferno")
            yield Button("Save Progress", id="save-progress", variant="success")
            yield Static(id="progress-percent")

        with Vertical(classes="panel"):
            yield Static("Training Streak", classes="title")
            yield Static(id="streak-status", classes="status")
            history = DataTable(id="history-table", zebra_stripes=True)
            history.add_columns("Date", "Focus")
            yield history
            yield Button("Mark Today Complete", id="mark-training", variant="primary")

    def on_mount(self) -> None:
        self.update_percent()
        self.refresh_history()

    def update_percent(self) -> None:
        checks = [
            self.query_one("#p-settings", Checkbox).value,
            self.query_one("#p-crosshair", Checkbox).value,
            self.query_one("#p-mirage", Checkbox).value,
            self.query_one("#p-dust2", Checkbox).value,
            self.query_one("#p-inferno", Checkbox).value,
        ]
        pct = (sum(1 for c in checks if c) / len(checks)) * 100
        self.query_one("#progress-percent", Static).update(f"Completion: {pct:.0f}%")

    def refresh_history(self) -> None:
        history = self.progress.get("training_history", {})
        streak = int(self.progress.get("streak", 0))
        last = self.progress.get("last_training_date") or "never"
        self.query_one("#streak-status", Static).update(
            f"Streak: [green]{streak}[/green] day(s) | Last completed: {last}"
        )
        table = self.query_one("#history-table", DataTable)
        table.clear(columns=False)
        for day in sorted(history, reverse=True)[:14]:
            table.add_row(day, str(history[day]))

    def on_checkbox_changed(self) -> None:
        self.update_percent()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "mark-training":
            self.mark_today_complete()
            return
        if event.button.id != "save-progress":
            return
        self.progress["settings_finalized"] = self.query_one("#p-settings", Checkbox).value
        self.progress["crosshair_set"] = self.query_one("#p-crosshair", Checkbox).value
        self.progress.setdefault("lineups_practiced", {})
        self.progress["lineups_practiced"]["Mirage"] = self.query_one("#p-mirage", Checkbox).value
        self.progress["lineups_practiced"]["Dust2"] = self.query_one("#p-dust2", Checkbox).value
        self.progress["lineups_practiced"]["Inferno"] = self.query_one("#p-inferno", Checkbox).value
        save_progress(self.progress)
        self.update_percent()
        self.app.notify("Progress saved")

    def mark_today_complete(self) -> None:
        today = date.today()
        today_key = today.isoformat()
        focus = self.SCHEDULE[today.weekday()][1]
        history = self.progress.setdefault("training_history", {})
        already_done = today_key in history
        history[today_key] = focus

        if not already_done:
            last = self.progress.get("last_training_date", "")
            yesterday = (today - timedelta(days=1)).isoformat()
            if last == yesterday:
                self.progress["streak"] = int(self.progress.get("streak", 0)) + 1
            elif last == today_key:
                pass
            else:
                self.progress["streak"] = 1
            self.progress["last_training_date"] = today_key

        save_progress(self.progress)
        self.refresh_history()
        message = f"Today marked complete: {focus}"
        self.app.notify(message)
