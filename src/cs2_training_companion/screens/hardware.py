from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Vertical, VerticalScroll
from textual.widgets import Button, Checkbox, Input, Label, Static

from ..ui_helpers import notify


class Hardware(VerticalScroll):
    TITLE = "Hardware Setup"

    def compose(self) -> ComposeResult:
        yield Static("Hardware Setup", classes="title")
        yield Static("Enter your gear to get a gear score and recommendations.", classes="subtitle")

        with Vertical(classes="panel"):
            yield Label("Mouse model")
            yield Input(placeholder="e.g. Vaxee XE Wireless", id="hw-mouse")
            yield Label("Mouse poll rate (Hz)")
            yield Input(value="1000", id="hw-pollrate", type="integer")
            yield Label("Mouse DPI")
            yield Input(value="400", id="hw-dpi", type="integer")
            yield Label("Mousepad size (e.g. 900x400)")
            yield Input(value="900x400", id="hw-mousepad-size")
            yield Checkbox("Cloth surface mousepad", value=True, id="hw-cloth")
            yield Label("Monitor refresh rate (Hz)")
            yield Input(value="144", id="hw-hz", type="integer")
            yield Label("Monitor response time (ms)")
            yield Input(value="1", id="hw-ms", type="number")
            yield Label("Keyboard model")
            yield Input(placeholder="e.g. Wooting 60HE", id="hw-keyboard")
            yield Button("Calculate Gear Score", id="calc-score", variant="success")
            yield Static(id="gear-score")
            yield Static(id="gear-recs", classes="code")
            yield Static("Tip: In CS2 console, confirm with `m_rawinput 1` and check DPI in your mouse software.", classes="subtitle")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id != "calc-score":
            return
        try:
            poll = int(self.query_one("#hw-pollrate", Input).value or "0")
            dpi = int(self.query_one("#hw-dpi", Input).value or "0")
            hz = int(self.query_one("#hw-hz", Input).value or "0")
            ms = float(self.query_one("#hw-ms", Input).value or "999")
            pad = self.query_one("#hw-mousepad-size", Input).value.lower()
            cloth = self.query_one("#hw-cloth", Checkbox).value
        except Exception:
            notify(self.app, "Invalid input values", True)
            return

        score = 0
        recs = []
        if poll >= 1000: score += 20
        else: recs.append("- Use a mouse with 1000Hz+ polling rate for lower input latency.")
        if dpi == 400: score += 15
        else: recs.append("- 400 DPI is the most common pro baseline; adjust sens to keep eDPI in range.")
        if hz >= 144: score += 20
        else: recs.append("- A 144Hz+ monitor improves motion clarity and tracking.")
        large_pad = False
        try:
            parts = pad.replace(" ", "").split("x")
            if len(parts) == 2 and int(parts[0]) >= 900 and int(parts[1]) >= 400:
                large_pad = True
        except Exception:
            pass
        if large_pad: score += 15
        else: recs.append("- Use a large mousepad (>=900x400mm) for low-sens arm aim.")
        if cloth: score += 15
        else: recs.append("- Cloth mousepads are standard for consistent control.")
        if ms <= 1: score += 15
        else: recs.append("- Aim for 1ms response time monitor for less ghosting.")

        color = "good" if score >= 75 else "warn" if score >= 50 else "bad"
        self.query_one("#gear-score", Static).update(f"Gear Score: [{color}]{score}/100[/{color}]")
        self.query_one("#gear-recs", Static).update("\n".join(recs) if recs else "Great setup! No major gear gaps found.")
