from __future__ import annotations

from typing import Any


def compute_edpi(dpi: int, sensitivity: float) -> float:
    return round(dpi * sensitivity, 2)


def edpi_color(edpi: float) -> str:
    if 600 <= edpi <= 1000:
        return "green"
    if (400 <= edpi < 600) or (1000 < edpi <= 1200):
        return "yellow"
    return "red"


def _clamp_int(value: Any, low: int, high: int, default: int) -> int:
    try:
        return max(low, min(high, int(float(value))))
    except (TypeError, ValueError):
        return default


def _clamp_float(value: Any, low: float, high: float, default: float) -> float:
    try:
        return max(low, min(high, float(value)))
    except (TypeError, ValueError):
        return default


def crosshair_object(cfg: dict[str, Any]):
    """Build a csxhair Crosshair from the app's crosshair dictionary.

    ``csxhair`` encodes the current CS2 ``CS...`` share-code format. The app
    still accepts older ``size``-style dictionaries by mapping them to the
    newer pixel-based ``length`` field.
    """
    from csxhair import Crosshair

    length = cfg.get("length")
    if length is None:
        length = max(1, int(round(_clamp_float(cfg.get("size", 2), 0, 255, 2) * 2)))

    return Crosshair(
        red=_clamp_int(cfg.get("color_r", cfg.get("red", 255)), 0, 255, 255),
        green=_clamp_int(cfg.get("color_g", cfg.get("green", 255)), 0, 255, 255),
        blue=_clamp_int(cfg.get("color_b", cfg.get("blue", 255)), 0, 255, 255),
        alpha=_clamp_int(cfg.get("alpha", 255), 0, 255, 255),
        recoil=bool(cfg.get("recoil", 0)),
        draw_outline=_clamp_int(cfg.get("outline", cfg.get("drawoutline", 1)), 0, 2, 1),
        outline_red=_clamp_int(cfg.get("outline_r", 0), 0, 255, 0),
        outline_green=_clamp_int(cfg.get("outline_g", 0), 0, 255, 0),
        outline_blue=_clamp_int(cfg.get("outline_b", 0), 0, 255, 0),
        outline_alpha=_clamp_int(cfg.get("outline_alpha", 255), 0, 255, 255),
        dynamic_splitdist=_clamp_int(cfg.get("dynamic_splitdist", 0), 0, 127, 0),
        dynamic_spread_limit=_clamp_int(cfg.get("dynamic_spread_limit", 0), 0, 255, 0),
        dynamic_splitalpha_innermod=_clamp_float(cfg.get("inner_split_alpha", 1.0), 0.0, 1.0, 1.0),
        dynamic_splitalpha_outermod=_clamp_float(cfg.get("outer_split_alpha", 0.35), 0.3, 1.0, 0.35),
        dynamic_maxdist_split_ratio=_clamp_float(cfg.get("split_ratio", 0.0), 0.0, 1.0, 0.0),
        thickness=_clamp_int(cfg.get("thickness", 1), 0, 32, 1),
        style=_clamp_int(cfg.get("style", 4), 0, 9, 4),
        dot=bool(cfg.get("dot", 0)),
        t=bool(cfg.get("t", 0)),
        gap=_clamp_int(cfg.get("gap", 0), -3840, 3840, 0),
        length=_clamp_int(length, 0, 255, 5),
        ironsight_usecrosshaircolor=bool(cfg.get("ironsight_usecrosshaircolor", 0)),
        ironsight_dot_scale=_clamp_float(cfg.get("ironsight_dot_scale", 1.0), 0.1, 2.0, 1.0),
        screen_height=_clamp_int(cfg.get("screen_height", 1080), 1, 65535, 1080),
    )


def generate_crosshair_code(cfg: dict[str, Any]) -> str:
    try:
        return crosshair_object(cfg).encode()
    except Exception:
        # Fallback for environments without csxhair.
        style = cfg.get("style", 4)
        size = cfg.get("size", cfg.get("length", 2))
        gap = cfg.get("gap", 0)
        thickness = cfg.get("thickness", 1)
        dot = 1 if cfg.get("dot", 0) else 0
        outline = 1 if cfg.get("outline", 0) else 0
        return f"CSGO-style:{style}:{size}:{gap}:{thickness}:{dot}:{outline}"


def generate_crosshair_commands(cfg: dict[str, Any]) -> str:
    try:
        return "\n".join(crosshair_object(cfg).convars)
    except Exception:
        # Fallback to the older command names if csxhair is unavailable.
        dot = 1 if cfg.get("dot", 0) else 0
        outline = 1 if cfg.get("outline", 0) else 0
        color = cfg.get("color", "5")
        lines = [
            f"cl_crosshairstyle {cfg.get('style', 4)}",
            f"cl_crosshairsize {cfg.get('size', 2)}",
            f"cl_crosshairgap {cfg.get('gap', -3)}",
            f"cl_crosshairthickness {cfg.get('thickness', 1)}",
            f"cl_crosshairdot {dot}",
            f"cl_crosshair_drawoutline {outline}",
            f"cl_crosshaircolor {color}",
            f"cl_crosshaircolor_r {cfg.get('color_r', 255)}",
            f"cl_crosshaircolor_g {cfg.get('color_g', 255)}",
            f"cl_crosshaircolor_b {cfg.get('color_b', 255)}",
            f"cl_crosshairalpha {cfg.get('alpha', 255)}",
        ]
        return "\n".join(lines)


def generate_viewmodel_commands(vm: dict[str, Any]) -> str:
    return "\n".join([
        f"viewmodel_fov {vm.get('fov', 68)}",
        f"viewmodel_offset_x {vm.get('offset_x', 2.5)}",
        f"viewmodel_offset_y {vm.get('offset_y', 0)}",
        f"viewmodel_offset_z {vm.get('offset_z', -1.5)}",
        f"viewmodel_presetpos {vm.get('presetpos', 2)}",
    ])


def generate_video_commands(video: dict[str, Any]) -> str:
    return "\n".join([
        f"mat_motion_blur_enabled {video.get('mat_motion_blur_enabled', 0)}",
        f"mat_vsync {video.get('mat_vsync', 0)}",
        f"r_dynamic {video.get('r_dynamic', 0)}",
        f"mat_antialias {video.get('mat_antialias', 0)}",
        f"cl_showfps {video.get('cl_showfps', 1)}",
        f"fps_max {video.get('fps_max', 0)}",
    ])


def generate_full_config(settings: dict[str, Any]) -> str:
    lines: list[str] = ["// CS2 Training Companion - Generated Config", ""]
    crosshair = settings.get("crosshair", {})
    lines.append("// Crosshair")
    lines.append(f"// Share code: {generate_crosshair_code(crosshair)}")
    lines.append(generate_crosshair_commands(crosshair))
    lines.append("")
    lines.append("// Viewmodel")
    lines.append(generate_viewmodel_commands(settings.get("viewmodel", {})))
    lines.append("")
    lines.append("// Video / Lighting")
    lines.append(generate_video_commands(settings.get("video_settings", {})))
    lines.append("")
    lines.append("// Sensitivity")
    sens = settings.get("sensitivity", {})
    lines.append(f"sensitivity {sens.get('sensitivity', 1.0)}")
    lines.append("")
    lines.append("// Other recommended")
    lines.append("cl_interp 0")
    lines.append("cl_interp_ratio 1")
    lines.append("rate 786432")
    lines.append("cl_updaterate 128")
    lines.append("cl_cmdrate 128")
    return "\n".join(lines)


def convert_sensitivity(source_game: str, source_dpi: float, source_sens: float, user_dpi: float) -> float:
    # Convert a source eDPI into the sensitivity needed at the user's CS2 DPI.
    factors = {
        "CSGO": 1.0,
        "CS2": 1.0,
        "VALORANT": 0.314,
        "OW2": 0.33,
        "TF2": 1.0,
    }
    factor = factors.get(source_game.upper(), 1.0)
    source_edpi = source_dpi * source_sens * factor
    if user_dpi <= 0:
        return 0.0
    return round(source_edpi / user_dpi, 3)
