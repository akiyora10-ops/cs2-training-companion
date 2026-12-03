from __future__ import annotations

import copy

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.widgets import Button, Checkbox, ContentSwitcher, Input, Label, Select, Static

from ..config_utils import (
    compute_edpi,
    convert_sensitivity,
    edpi_color,
    generate_crosshair_code,
    generate_crosshair_commands,
    generate_full_config,
    generate_video_commands,
    generate_viewmodel_commands,
)
from ..data_utils import load_profiles, save_profile as persist_profile
from ..ui_helpers import copy_text, notify, save_text


class SettingsWizard(Vertical):
    """Step-by-step CS2 setup wizard.

    Each step is mounted up front inside a ContentSwitcher. That keeps values
    alive while navigating and avoids re-mounting inputs (the old wizard lost
    state when re-rendering).
    """

    TITLE = "Settings Wizard"
    STEPS = [
        ("step-mouse", "Mouse & DPI"),
        ("step-resolution", "Resolution & Aspect"),
        ("step-crosshair", "Crosshair"),
        ("step-video", "Video & Lighting"),
        ("step-viewmodel", "Viewmodel"),
        ("step-sensitivity", "Sensitivity Converter"),
        ("step-export", "Review & Export"),
    ]

    def __init__(self) -> None:
        super().__init__(id="settings-wizard")
        self.step_index = 0
        self.state = {
            "mouse": "Logitech G Pro X Superlight 2",
            "dpi": 400,
            "sensitivity": 1.0,
            "resolution": "1280x960",
            "aspect": "4:3 stretched",
            "crosshair": {
                "style": 4,
                "length": 5,
                "gap": 0,
                "thickness": 1,
                "alpha": 255,
                "dot": 0,
                "outline": 1,
                "recoil": 0,
                "color_r": 255,
                "color_g": 255,
                "color_b": 255,
            },
            "video_settings": {
                "mat_motion_blur_enabled": 0,
                "mat_vsync": 0,
                "r_dynamic": 0,
                "mat_antialias": 0,
                "cl_showfps": 1,
                "fps_max": 0,
            },
            "viewmodel": {
                "fov": 68,
                "offset_x": 2.5,
                "offset_y": 0,
                "offset_z": -1.5,
                "presetpos": 2,
            },
            "source_game": "CSGO",
            "source_dpi": 400.0,
            "source_sens": 1.0,
        }

    # ------------------------------------------------------------------ layout

    def compose(self) -> ComposeResult:
        yield Static("Settings Wizard", classes="title")
        yield Static(id="step-indicator", classes="subtitle")

        with ContentSwitcher(initial="step-mouse", id="step-switcher"):
            with VerticalScroll(id="step-mouse", classes="step"):
                yield Static("Step 1 - Mouse & DPI", classes="title")
                with Vertical(classes="panel"):
                    yield Label("Mouse model")
                    yield Input(value=self.state["mouse"], id="mouse-model")
                    with Horizontal(classes="field-row"):
                        with Vertical(classes="field"):
                            yield Label("DPI")
                            yield Input(value="400", id="wiz-dpi", type="integer")
                        with Vertical(classes="field"):
                            yield Label("In-game sensitivity")
                            yield Input(value="1.0", id="wiz-sens", type="number")
                    yield Static(id="edpi-status", classes="status")
                    yield Static(
                        "Most pros sit between 600 and 1000 eDPI. 400 DPI is the common baseline.",
                        classes="subtitle",
                    )

            with VerticalScroll(id="step-resolution", classes="step"):
                yield Static("Step 2 - Resolution & Aspect", classes="title")
                with Vertical(classes="panel"):
                    yield Label("Resolution")
                    yield Select(
                        [
                            ("1280x960 (4:3)", "1280x960"),
                            ("1024x768 (4:3)", "1024x768"),
                            ("1920x1080 (16:9)", "1920x1080"),
                            ("1680x1050 (16:10)", "1680x1050"),
                            ("2560x1440 (16:9)", "2560x1440"),
                        ],
                        value="1280x960",
                        id="resolution",
                    )
                    yield Label("Aspect ratio")
                    yield Select(
                        [
                            ("4:3 stretched", "4:3 stretched"),
                            ("4:3 black bars", "4:3 black bars"),
                            ("16:9 native", "16:9 native"),
                            ("16:10", "16:10"),
                        ],
                        value="4:3 stretched",
                        id="aspect",
                    )
                    yield Static(id="resolution-note", classes="subtitle")

            with VerticalScroll(id="step-crosshair", classes="step"):
                yield Static("Step 3 - Crosshair", classes="title")
                with Vertical(classes="panel"):
                    yield Label("Style")
                    yield Select(
                        [
                            ("Static cross", "4"),
                            ("Static circle", "3"),
                            ("Dynamic cross", "0"),
                            ("Dot only", "6"),
                        ],
                        value="4",
                        id="ch-style",
                    )
                    with Horizontal(classes="field-row"):
                        with Vertical(classes="field"):
                            yield Label("Length (px)")
                            yield Input(value="5", id="ch-length", type="integer")
                        with Vertical(classes="field"):
                            yield Label("Gap (px)")
                            yield Input(value="0", id="ch-gap", type="integer")
                        with Vertical(classes="field"):
                            yield Label("Thickness")
                            yield Input(value="1", id="ch-thickness", type="integer")
                        with Vertical(classes="field"):
                            yield Label("Alpha")
                            yield Input(value="255", id="ch-alpha", type="integer")
                    yield Label("Color preset")
                    yield Select(
                        [
                            ("White", "255,255,255"),
                            ("Green", "0,255,0"),
                            ("Cyan", "0,255,255"),
                            ("Yellow", "255,255,0"),
                            ("Magenta", "255,0,255"),
                            ("Red", "255,0,0"),
                        ],
                        value="255,255,255",
                        id="ch-color-preset",
                    )
                    with Horizontal(classes="field-row"):
                        with Vertical(classes="field"):
                            yield Label("Red")
                            yield Input(value="255", id="cr", type="integer")
                        with Vertical(classes="field"):
                            yield Label("Green")
                            yield Input(value="255", id="cg", type="integer")
                        with Vertical(classes="field"):
                            yield Label("Blue")
                            yield Input(value="255", id="cb", type="integer")
                    yield Checkbox("Outline", value=True, id="ch-outline")
                    yield Checkbox("Center dot", value=False, id="ch-dot")
                    yield Checkbox("Follow recoil", value=False, id="ch-recoil")
                    yield Static(id="crosshair-preview", classes="code")
                    yield Static(id="crosshair-meta", classes="subtitle")
                    yield Static(id="crosshair-code", classes="code")
                    with Horizontal():
                        yield Button("[Copy Crosshair Code]", id="copy-crosshair-code")
                        yield Button("[Copy Commands]", id="copy-crosshair-commands")

            with VerticalScroll(id="step-video", classes="step"):
                yield Static("Step 4 - Video & Lighting", classes="title")
                with Vertical(classes="panel"):
                    yield Checkbox("Motion blur (recommended OFF)", value=False, id="video-motion-blur")
                    yield Checkbox("VSync (recommended OFF)", value=False, id="video-vsync")
                    yield Checkbox("Dynamic lighting (recommended OFF)", value=False, id="video-dynamic")
                    yield Checkbox("Antialias (recommended OFF)", value=False, id="video-aa")
                    yield Checkbox("Show FPS counter (recommended ON)", value=True, id="video-fps-counter")
                    yield Label("FPS cap (0 = unlimited)")
                    yield Input(value="0", id="fps-max", type="integer")
                    yield Static(id="video-commands", classes="code")

            with VerticalScroll(id="step-viewmodel", classes="step"):
                yield Static("Step 5 - Viewmodel", classes="title")
                with Vertical(classes="panel"):
                    yield Label("Viewmodel FOV")
                    yield Input(value="68", id="vm-fov", type="integer")
                    with Horizontal(classes="field-row"):
                        with Vertical(classes="field"):
                            yield Label("Offset X")
                            yield Input(value="2.5", id="vm-x", type="number")
                        with Vertical(classes="field"):
                            yield Label("Offset Y")
                            yield Input(value="0", id="vm-y", type="number")
                        with Vertical(classes="field"):
                            yield Label("Offset Z")
                            yield Input(value="-1.5", id="vm-z", type="number")
                    with Horizontal():
                        yield Button("[Pro Standard]", id="vm-preset-pro")
                        yield Button("[Default]", id="vm-preset-default")
                        yield Button("[Low FOV]", id="vm-preset-low")
                    yield Static(id="viewmodel-commands", classes="code")

            with VerticalScroll(id="step-sensitivity", classes="step"):
                yield Static("Step 6 - Sensitivity Converter", classes="title")
                with Vertical(classes="panel"):
                    yield Label("Source game")
                    yield Select(
                        [
                            ("CS2 / CS:GO", "CSGO"),
                            ("VALORANT", "VALORANT"),
                            ("Overwatch 2", "OW2"),
                            ("Team Fortress 2", "TF2"),
                        ],
                        value="CSGO",
                        id="source-game",
                    )
                    with Horizontal(classes="field-row"):
                        with Vertical(classes="field"):
                            yield Label("Source DPI")
                            yield Input(value="400", id="src-dpi", type="integer")
                        with Vertical(classes="field"):
                            yield Label("Source sensitivity")
                            yield Input(value="1.0", id="src-sens", type="number")
                    yield Static("Formula: cs2_sens = source_edpi / your_dpi", classes="subtitle")
                    yield Static(id="conversion-result", classes="status")

            with VerticalScroll(id="step-export", classes="step"):
                yield Static("Step 7 - Review & Export", classes="title")
                with Vertical(classes="panel"):
                    yield Static(
                        "Review the generated crosshair share code and config below, then save or copy it.",
                        classes="subtitle",
                    )
                    yield Label("Settings profile")
                    yield Select(
                        [
                            ("Default", "Default"),
                            ("Aggressive", "Aggressive"),
                            ("Support", "Support"),
                            ("Utility", "Utility"),
                        ],
                        value="Default",
                        id="profile-select",
                    )
                    with Horizontal():
                        yield Button("[Save Profile]", id="profile-save", variant="success")
                        yield Button("[Load Profile]", id="profile-load")
                    yield Static(id="export-summary", classes="code")
                    yield Static(id="export-status", classes="subtitle")

        yield Static(id="wizard-message", classes="subtitle")
        with Horizontal(id="wizard-footer"):
            yield Button("[Back]", id="wizard-back")
            yield Button("[Next]", id="wizard-next", variant="primary")
            yield Button("[Save .cfg]", id="wizard-save", variant="success")
            yield Button("[Copy .cfg]", id="wizard-copy")

    # -------------------------------------------------------------- lifecycle

    def on_mount(self) -> None:
        saved = load_profiles().get("Default")
        if saved:
            self._apply_settings(saved)
        self._update_step_controls()
        self._refresh_previews()

    # ---------------------------------------------------------------- helpers

    def _apply_settings(self, settings: dict) -> None:
        merged = copy.deepcopy(self.state)
        for key, value in settings.items():
            if isinstance(value, dict) and isinstance(merged.get(key), dict):
                merged[key].update(value)
            else:
                merged[key] = value
        self.state = merged

        self.query_one("#mouse-model", Input).value = str(self.state.get("mouse", ""))
        self.query_one("#wiz-dpi", Input).value = str(self.state.get("dpi", 400))
        self.query_one("#wiz-sens", Input).value = str(self.state.get("sensitivity", 1.0))
        self.query_one("#resolution", Select).value = str(self.state.get("resolution", "1280x960"))
        self.query_one("#aspect", Select).value = str(self.state.get("aspect", "4:3 stretched"))

        ch = self.state.get("crosshair", {})
        self.query_one("#ch-style", Select).value = str(ch.get("style", 4))
        self.query_one("#ch-length", Input).value = str(ch.get("length", 5))
        self.query_one("#ch-gap", Input).value = str(ch.get("gap", 0))
        self.query_one("#ch-thickness", Input).value = str(ch.get("thickness", 1))
        self.query_one("#ch-alpha", Input).value = str(ch.get("alpha", 255))
        self.query_one("#cr", Input).value = str(ch.get("color_r", 255))
        self.query_one("#cg", Input).value = str(ch.get("color_g", 255))
        self.query_one("#cb", Input).value = str(ch.get("color_b", 255))
        self.query_one("#ch-outline", Checkbox).value = bool(ch.get("outline", 1))
        self.query_one("#ch-dot", Checkbox).value = bool(ch.get("dot", 0))
        self.query_one("#ch-recoil", Checkbox).value = bool(ch.get("recoil", 0))

        video = self.state.get("video_settings", {})
        self.query_one("#video-motion-blur", Checkbox).value = bool(video.get("mat_motion_blur_enabled", 0))
        self.query_one("#video-vsync", Checkbox).value = bool(video.get("mat_vsync", 0))
        self.query_one("#video-dynamic", Checkbox).value = bool(video.get("r_dynamic", 0))
        self.query_one("#video-aa", Checkbox).value = bool(video.get("mat_antialias", 0))
        self.query_one("#video-fps-counter", Checkbox).value = bool(video.get("cl_showfps", 1))
        self.query_one("#fps-max", Input).value = str(video.get("fps_max", 0))

        vm = self.state.get("viewmodel", {})
        self.query_one("#vm-fov", Input).value = str(vm.get("fov", 68))
        self.query_one("#vm-x", Input).value = str(vm.get("offset_x", 2.5))
        self.query_one("#vm-y", Input).value = str(vm.get("offset_y", 0))
        self.query_one("#vm-z", Input).value = str(vm.get("offset_z", -1.5))

        self.query_one("#source-game", Select).value = str(self.state.get("source_game", "CSGO"))
        self.query_one("#src-dpi", Input).value = str(self.state.get("source_dpi", 400))
        self.query_one("#src-sens", Input).value = str(self.state.get("source_sens", 1.0))

    def _input_text(self, control_id: str, default: str = "") -> str:
        try:
            return self.query_one(f"#{control_id}", Input).value
        except Exception:
            return default

    def _input_int(self, control_id: str, default: int, low: int, high: int) -> int:
        try:
            return max(low, min(high, int(float(self._input_text(control_id, str(default))))))
        except (TypeError, ValueError):
            return default

    def _input_float(self, control_id: str, default: float, low: float, high: float) -> float:
        try:
            return max(low, min(high, float(self._input_text(control_id, str(default)))))
        except (TypeError, ValueError):
            return default

    def _checkbox(self, control_id: str, default: bool) -> bool:
        try:
            return bool(self.query_one(f"#{control_id}", Checkbox).value)
        except Exception:
            return default

    def _select(self, control_id: str, default: str) -> str:
        try:
            value = self.query_one(f"#{control_id}", Select).value
            if value is Select.BLANK:
                return default
            return str(value)
        except Exception:
            return default

    def _sync_state(self) -> None:
        self.state["mouse"] = self._input_text("mouse-model", self.state["mouse"]).strip()
        self.state["dpi"] = self._input_int("wiz-dpi", 400, 1, 32000)
        self.state["sensitivity"] = self._input_float("wiz-sens", 1.0, 0.001, 100.0)
        self.state["resolution"] = self._select("resolution", self.state["resolution"])
        self.state["aspect"] = self._select("aspect", self.state["aspect"])

        ch = self.state["crosshair"]
        ch["style"] = int(self._select("ch-style", "4"))
        ch["length"] = self._input_int("ch-length", 5, 0, 255)
        ch["gap"] = self._input_int("ch-gap", 0, -3840, 3840)
        ch["thickness"] = self._input_int("ch-thickness", 1, 0, 32)
        ch["alpha"] = self._input_int("ch-alpha", 255, 0, 255)
        ch["color_r"] = self._input_int("cr", 255, 0, 255)
        ch["color_g"] = self._input_int("cg", 255, 0, 255)
        ch["color_b"] = self._input_int("cb", 255, 0, 255)
        ch["outline"] = 1 if self._checkbox("ch-outline", True) else 0
        ch["dot"] = 1 if self._checkbox("ch-dot", False) else 0
        ch["recoil"] = 1 if self._checkbox("ch-recoil", False) else 0

        video = self.state["video_settings"]
        video["mat_motion_blur_enabled"] = 1 if self._checkbox("video-motion-blur", False) else 0
        video["mat_vsync"] = 1 if self._checkbox("video-vsync", False) else 0
        video["r_dynamic"] = 1 if self._checkbox("video-dynamic", False) else 0
        video["mat_antialias"] = 1 if self._checkbox("video-aa", False) else 0
        video["cl_showfps"] = 1 if self._checkbox("video-fps-counter", True) else 0
        video["fps_max"] = self._input_int("fps-max", 0, 0, 1000)

        vm = self.state["viewmodel"]
        vm["fov"] = self._input_int("vm-fov", 68, 54, 90)
        vm["offset_x"] = self._input_float("vm-x", 2.5, -5.0, 5.0)
        vm["offset_y"] = self._input_float("vm-y", 0.0, -5.0, 5.0)
        vm["offset_z"] = self._input_float("vm-z", -1.5, -5.0, 5.0)

        self.state["source_game"] = self._select("source-game", "CSGO")
        self.state["source_dpi"] = self._input_float("src-dpi", 400.0, 1.0, 32000.0)
        self.state["source_sens"] = self._input_float("src-sens", 1.0, 0.001, 100.0)

    def _config(self) -> str:
        settings = {
            **self.state,
            "sensitivity": {"sensitivity": self.state["sensitivity"]},
        }
        return generate_full_config(settings)

    def _crosshair_preview(self, ch: dict) -> str:
        length = max(1, min(12, int(ch["length"])))
        gap = max(0, min(12, int(ch["gap"])))
        dot = bool(ch["dot"])
        color = f"#{int(ch['color_r']):02x}{int(ch['color_g']):02x}{int(ch['color_b']):02x}"
        arm = "─" * length
        spacer = " " * gap
        center = "●" if dot else " "
        horizontal = f"{arm}{spacer}{center}{spacer}{arm}"
        side = " " * (length + gap)
        vertical = f"[{color}]{side}│{side}[/]"
        return "\n".join([vertical, vertical, f"[{color}]{horizontal}[/]", vertical, vertical])

    def _update_step_controls(self) -> None:
        step_id, title = self.STEPS[self.step_index]
        self.query_one("#step-switcher", ContentSwitcher).current = step_id
        self.query_one("#step-indicator", Static).update(
            f"Step {self.step_index + 1} of {len(self.STEPS)} - {title}"
        )
        back = self.query_one("#wizard-back", Button)
        next_button = self.query_one("#wizard-next", Button)
        back.disabled = self.step_index == 0
        next_button.disabled = self.step_index == len(self.STEPS) - 1
        next_button.label = "[Finish]" if self.step_index == len(self.STEPS) - 1 else "[Next]"

    def _set_step(self, index: int) -> None:
        self._sync_state()
        self.step_index = max(0, min(index, len(self.STEPS) - 1))
        self._update_step_controls()
        self._refresh_previews()

    def _refresh_previews(self) -> None:
        self._sync_state()

        edpi = compute_edpi(self.state["dpi"], self.state["sensitivity"])
        color = edpi_color(edpi)
        self.query_one("#edpi-status", Static).update(
            f"eDPI: [{color}]{edpi:.0f}[/{color}]"
        )

        resolution = self.state["resolution"]
        aspect = self.state["aspect"]
        if "4:3" in aspect:
            note = "4:3 stretched makes player models wider; black bars keep a squarer image."
        elif "16:9" in aspect or resolution in {"1920x1080", "2560x1440"}:
            note = "16:9 gives a wider field of view and native UI proportions."
        else:
            note = "Use a resolution your GPU can hold consistently above your refresh rate."
        self.query_one("#resolution-note", Static).update(f"{resolution} | {aspect}\n{note}")

        ch = self.state["crosshair"]
        code = generate_crosshair_code(ch)
        self.query_one("#crosshair-preview", Static).update(self._crosshair_preview(ch))
        self.query_one("#crosshair-meta", Static).update(
            f"Style {ch['style']} | Length {ch['length']}px | Gap {ch['gap']}px | "
            f"Thickness {ch['thickness']} | Dot {'ON' if ch['dot'] else 'OFF'}"
        )
        self.query_one("#crosshair-code", Static).update(
            f"Share code: {code}\n\n{generate_crosshair_commands(ch)}"
        )

        self.query_one("#video-commands", Static).update(
            generate_video_commands(self.state["video_settings"])
        )
        self.query_one("#viewmodel-commands", Static).update(
            generate_viewmodel_commands(self.state["viewmodel"])
        )

        converted = convert_sensitivity(
            self.state["source_game"],
            self.state["source_dpi"],
            self.state["source_sens"],
            self.state["dpi"],
        )
        self.query_one("#conversion-result", Static).update(
            f"Use sensitivity: [green]{converted:.3f}[/green] at {self.state['dpi']} DPI"
        )

        self.query_one("#export-summary", Static).update(
            f"Crosshair share code:\n{code}\n\n{self._config()}"
        )

    # ----------------------------------------------------------------- events

    def on_input_changed(self, event: Input.Changed) -> None:
        self._refresh_previews()

    def on_checkbox_changed(self, event: Checkbox.Changed) -> None:
        self._refresh_previews()

    def on_select_changed(self, event: Select.Changed) -> None:
        if event.select.id == "ch-color-preset":
            try:
                red, green, blue = str(event.value).split(",")
                self.query_one("#cr", Input).value = red
                self.query_one("#cg", Input).value = green
                self.query_one("#cb", Input).value = blue
            except Exception:
                pass
        self._refresh_previews()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        button_id = event.button.id
        if button_id == "wizard-back":
            self._set_step(self.step_index - 1)
            return
        if button_id == "wizard-next":
            self._set_step(self.step_index + 1)
            return
        if button_id == "profile-save":
            self._sync_state()
            name = self._select("profile-select", "Default")
            persist_profile(name, copy.deepcopy(self.state))
            message = f"Profile saved: {name}"
            self.query_one("#export-status", Static).update(message)
            notify(self.app, message)
            return
        if button_id == "profile-load":
            name = self._select("profile-select", "Default")
            saved = load_profiles().get(name)
            if not saved:
                message = f"No saved profile named {name}"
                self.query_one("#export-status", Static).update(message)
                notify(self.app, message, True)
                return
            self._apply_settings(saved)
            self._refresh_previews()
            message = f"Profile loaded: {name}"
            self.query_one("#export-status", Static).update(message)
            notify(self.app, message)
            return
        if button_id == "wizard-save":
            ok, msg = save_text(self._config(), "my_config.cfg")
            self.query_one("#export-status", Static).update(msg)
            notify(self.app, msg, not ok)
            return
        if button_id == "wizard-copy":
            ok, msg = copy_text(self._config())
            self.query_one("#export-status", Static).update(msg)
            notify(self.app, msg, not ok)
            return
        if button_id == "copy-crosshair-code":
            code = generate_crosshair_code(self.state["crosshair"])
            ok, msg = copy_text(code)
            notify(self.app, msg, not ok)
            return
        if button_id == "copy-crosshair-commands":
            ok, msg = copy_text(generate_crosshair_commands(self.state["crosshair"]))
            notify(self.app, msg, not ok)
            return
        if button_id in {"vm-preset-pro", "vm-preset-default", "vm-preset-low"}:
            presets = {
                "vm-preset-pro": (68, 2.5, 0, -1.5, 2),
                "vm-preset-default": (68, 0, 0, 0, 1),
                "vm-preset-low": (54, 2.5, 0, -1.5, 2),
            }
            fov, x, y, z, pos = presets[button_id]
            self.query_one("#vm-fov", Input).value = str(fov)
            self.query_one("#vm-x", Input).value = str(x)
            self.query_one("#vm-y", Input).value = str(y)
            self.query_one("#vm-z", Input).value = str(z)
            self.state["viewmodel"].update({
                "fov": fov,
                "offset_x": x,
                "offset_y": y,
                "offset_z": z,
                "presetpos": pos,
            })
            self._refresh_previews()
