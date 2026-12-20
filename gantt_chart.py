"""
gantt_chart.py - Renderizado del diagrama de Gantt interactivo (Matplotlib).

Responsable: Carlos Carrero (KAN-17)
"""

from __future__ import annotations

from dataclasses import dataclass
import sys
from typing import Any

from matplotlib import colormaps, colors as mcolors
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.patches import Patch, Rectangle

from core.algorithms.base import GanttSegment

IDLE_LABEL = "IDLE"

# Paleta base compartida con ui/results_display.py (KAN-18)
_LIGHT_THEME = {
    "fig_bg": "#FFFFFF",
    "ax_bg": "#F8FAFC",
    "fg": "#0F172A",
    "muted": "#475569",
    "edge": "#0F172A",
    "grid": "#CBD5E1",
    "tooltip_bg": "#FFFFFF",
    "idle": "#CBD5E1",
}

_DARK_THEME = {
    "fig_bg": "#1E1E2E",
    "ax_bg": "#2A2A3C",
    "fg": "#F1F5F9",
    "muted": "#94A3B8",
    "edge": "#0F172A",
    "grid": "#475569",
    "tooltip_bg": "#1E1E2E",
    "idle": "#475569",
}

_LIGHT_PALETTE = (
    "#2563EB",
    "#F59E0B",
    "#10B981",
    "#6366F1",
    "#EC4899",
    "#06B6D4",
    "#EF4444",
    "#84CC16",
    "#F97316",
    "#14B8A6",
)

_DARK_PALETTE = (
    "#60A5FA",
    "#FBBF24",
    "#34D399",
    "#A78BFA",
    "#F472B6",
    "#22D3EE",
    "#F87171",
    "#A3E635",
    "#FB923C",
    "#2DD4BF",
)


@dataclass(frozen=True)
class _ParsedSegment:
    """Representación normalizada de un bloque de ejecución."""

    label: str
    start: float
    end: float

    @property
    def duration(self) -> float:
        """Duración efectiva del segmento."""
        return max(0.0, self.end - self.start)

    @property
    def is_idle(self) -> bool:
        """Indica si el segmento corresponde a CPU ociosa."""
        return self.label == IDLE_LABEL


@dataclass(frozen=True)
class GanttSummary:
    """Métricas agregadas derivadas directamente de los segmentos."""

    start_time: float
    end_time: float
    makespan: float
    busy_time: float
    idle_time: float
    cpu_utilization: float
    context_switches: int
    segment_count: int
    process_totals: dict[str, float]


def _fmt_num(value: float) -> str:
    """Formatea enteros sin decimales y flotantes a 1 decimal."""
    return str(int(value)) if float(value).is_integer() else f"{value:.1f}"


def _resolve_dark_mode(dark_mode: bool | None) -> bool:
    """Resuelve el tema claro/oscuro según parámetro o CustomTkinter."""
    if dark_mode is not None:
        return dark_mode

    ctk_mod = sys.modules.get("customtkinter")
    if ctk_mod is not None and hasattr(ctk_mod, "get_appearance_mode"):
        try:
            return str(ctk_mod.get_appearance_mode()).lower() == "dark"
        except (AttributeError, RuntimeError, TypeError, ValueError):
            return False
    return False


def _extract_segment(seg: GanttSegment) -> _ParsedSegment:
    """Extrae y normaliza (etiqueta, inicio, fin) de un GanttSegment."""
    pid: Any = getattr(
        seg,
        "pid",
        getattr(seg, "process_id", getattr(seg, "process", None)),
    )
    start = float(getattr(seg, "start", getattr(seg, "start_time", 0.0)))
    end = float(getattr(seg, "end", getattr(seg, "end_time", start)))

    pid_str = "" if pid is None else str(pid).strip()
    if not pid_str or pid_str.upper() == IDLE_LABEL:
        label = IDLE_LABEL
    else:
        label = pid_str

    return _ParsedSegment(label=label, start=start, end=end)


def _normalize_segments(
    segments: list[GanttSegment],
) -> list[_ParsedSegment]:
    """Ordena segmentos válidos y rellena huecos (incluido t=0) con IDLE."""
    valid = [
        parsed
        for parsed in (_extract_segment(s) for s in segments)
        if parsed.duration > 0
    ]
    if not valid:
        return []

    valid.sort(key=lambda item: (item.start, item.end))
    normalized: list[_ParsedSegment] = []

    if valid[0].start > 0:
        normalized.append(
            _ParsedSegment(label=IDLE_LABEL, start=0.0, end=valid[0].start)
        )

    for seg in valid:
        if normalized and seg.start > normalized[-1].end:
            normalized.append(
                _ParsedSegment(
                    label=IDLE_LABEL,
                    start=normalized[-1].end,
                    end=seg.start,
                )
            )
        normalized.append(seg)

    return normalized


def compute_gantt_summary(segments: list[GanttSegment]) -> GanttSummary:
    """Calcula métricas resumen de ejecución a partir de los segmentos."""
    parsed = _normalize_segments(segments)
    if not parsed:
        return GanttSummary(
            start_time=0.0,
            end_time=0.0,
            makespan=0.0,
            busy_time=0.0,
            idle_time=0.0,
            cpu_utilization=0.0,
            context_switches=0,
            segment_count=0,
            process_totals={},
        )

    start_time = parsed[0].start
    end_time = max(seg.end for seg in parsed)
    makespan = max(0.0, end_time - start_time)

    busy_time = 0.0
    idle_time = 0.0
    process_totals: dict[str, float] = {}
    context_switches = 0
    last_process: str | None = None

    for seg in parsed:
        if seg.is_idle:
            idle_time += seg.duration
            continue

        busy_time += seg.duration
        process_totals[seg.label] = process_totals.get(seg.label, 0.0) + seg.duration
        if last_process is not None and seg.label != last_process:
            context_switches += 1
        last_process = seg.label

    cpu_util = (busy_time / makespan * 100.0) if makespan > 0 else 0.0

    return GanttSummary(
        start_time=start_time,
        end_time=end_time,
        makespan=makespan,
        busy_time=busy_time,
        idle_time=idle_time,
        cpu_utilization=cpu_util,
        context_switches=context_switches,
        segment_count=len(parsed),
        process_totals=dict(sorted(process_totals.items())),
    )


def _build_color_map(
    parsed: list[_ParsedSegment],
    dark_mode: bool,
) -> dict[str, Any]:
    """Asigna colores consistentes con ui/results_display.py."""
    unique_pids = sorted({s.label for s in parsed if not s.is_idle})
    base_palette = _DARK_PALETTE if dark_mode else _LIGHT_PALETTE
    if len(unique_pids) <= len(base_palette):
        palette: tuple[Any, ...] = base_palette
    else:
        palette = base_palette + tuple(colormaps["tab20"].colors)

    theme = _DARK_THEME if dark_mode else _LIGHT_THEME
    color_map: dict[str, Any] = {
        pid: palette[idx % len(palette)] for idx, pid in enumerate(unique_pids)
    }
    color_map[IDLE_LABEL] = theme["idle"]
    return color_map


def _pick_text_color(bg_color: Any) -> str:
    """Devuelve texto oscuro o blanco según luminancia para alto contraste."""
    red, green, blue = mcolors.to_rgb(bg_color)
    luminance = 0.299 * red + 0.587 * green + 0.114 * blue
    return "#0F172A" if luminance > 0.50 else "#FFFFFF"


def _configure_theme(
    fig: Figure,
    ax: Axes,
    dark_mode: bool,
) -> dict[str, str]:
    """Aplica la paleta compartida con results_display.py."""
    theme = _DARK_THEME if dark_mode else _LIGHT_THEME

    fig.patch.set_facecolor(theme["fig_bg"])
    ax.set_facecolor(theme["ax_bg"])
    ax.tick_params(colors=theme["fg"])
    ax.xaxis.label.set_color(theme["fg"])
    ax.yaxis.label.set_color(theme["fg"])
    ax.title.set_color(theme["fg"])

    for spine in ax.spines.values():
        spine.set_color(theme["grid"])
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    return theme


def _attach_hover_tooltip(
    fig: Figure,
    ax: Axes,
    bar_items: list[tuple[Rectangle, _ParsedSegment]],
    makespan: float,
    theme: dict[str, str],
) -> None:
    """Agrega un tooltip interactivo compatible con FigureCanvasTkAgg."""
    annot = ax.annotate(
        "",
        xy=(0.0, 0.0),
        xytext=(0, 8),
        textcoords="offset points",
        ha="center",
        va="bottom",
        fontsize=8.2,
        color=theme["fg"],
        bbox={
            "boxstyle": "round,pad=0.35",
            "fc": theme["tooltip_bg"],
            "ec": theme["grid"],
            "alpha": 0.96,
        },
        arrowprops={"arrowstyle": "->", "color": theme["muted"]},
        zorder=10,
    )
    annot.set_visible(False)

    def _on_hover(event: Any) -> None:
        if event.inaxes != ax:
            if annot.get_visible():
                annot.set_visible(False)
                if fig.canvas is not None:
                    fig.canvas.draw_idle()
            return

        x_min, x_max = ax.get_xlim()
        span = max(x_max - x_min, 1e-9)

        for rect, seg in bar_items:
            contains, _ = rect.contains(event)
            if not contains:
                continue

            center_x = seg.start + seg.duration / 2.0
            rel_pos = (center_x - x_min) / span
            if rel_pos < 0.18:
                annot.set_ha("left")
            elif rel_pos > 0.82:
                annot.set_ha("right")
            else:
                annot.set_ha("center")

            pct = (seg.duration / makespan * 100.0) if makespan > 0 else 0.0
            estado = "CPU ociosa" if seg.is_idle else f"Proceso {seg.label}"
            texto = (
                f"{estado} | {_fmt_num(seg.start)} -> {_fmt_num(seg.end)}\n"
                f"Duración: {_fmt_num(seg.duration)} ut ({pct:.1f}%)"
            )
            annot.xy = (center_x, 0.26)
            annot.set_text(texto)
            annot.set_visible(True)
            if fig.canvas is not None:
                fig.canvas.draw_idle()
            return

        if annot.get_visible():
            annot.set_visible(False)
            if fig.canvas is not None:
                fig.canvas.draw_idle()

    if fig.canvas is not None:
        cid = fig.canvas.mpl_connect("motion_notify_event", _on_hover)
        setattr(fig, "_gantt_hover_cid", cid)


def build_gantt_figure(
    segments: list[GanttSegment],
    title: str = "Diagrama de Gantt",
    *,
    show_durations: bool = True,
    show_legend: bool = True,
    show_summary: bool = True,
    interactive: bool = True,
    dark_mode: bool | None = None,
    figsize: tuple[float, float] = (10.0, 4.0),
) -> Figure:
    """Genera y devuelve una figura de Matplotlib para CustomTkinter."""
    is_dark = _resolve_dark_mode(dark_mode)
    fig = Figure(figsize=figsize, dpi=100)
    ax = fig.add_subplot(111)
    theme = _configure_theme(fig, ax, is_dark)
    parsed = _normalize_segments(segments)

    if not parsed:
        ax.set_title(title, fontsize=11, fontweight="bold", pad=10)
        ax.text(
            0.5,
            0.5,
            "Sin segmentos para mostrar",
            ha="center",
            va="center",
            fontsize=10.5,
            color=theme["muted"],
            transform=ax.transAxes,
        )
        ax.set_xticks([])
        ax.set_yticks([])
        fig.tight_layout()
        return fig

    summary = compute_gantt_summary(segments)
    color_map = _build_color_map(parsed, is_dark)
    time_ticks: set[float] = set()
    bar_items: list[tuple[Rectangle, _ParsedSegment]] = []

    for seg in parsed:
        time_ticks.add(seg.start)
        time_ticks.add(seg.end)
        color = color_map[seg.label]

        bars = ax.barh(
            y=0,
            width=seg.duration,
            left=seg.start,
            height=0.52,
            color=color,
            edgecolor=theme["edge"],
            linewidth=1.0,
            hatch="//" if seg.is_idle else None,
            zorder=3,
        )
        bar_items.append((bars[0], seg))

        width_ratio = seg.duration / summary.makespan if summary.makespan > 0 else 0.0
        text_color = _pick_text_color(color)
        center_x = seg.start + seg.duration / 2.0

        if width_ratio >= 0.08:
            etiqueta = (
                f"{seg.label}\n({_fmt_num(seg.duration)} ut)"
                if show_durations
                else seg.label
            )
            ax.text(
                center_x,
                0,
                etiqueta,
                ha="center",
                va="center",
                fontsize=8.2,
                fontweight="bold",
                color=text_color,
                zorder=4,
            )
        elif width_ratio >= 0.035:
            ax.text(
                center_x,
                0,
                seg.label,
                ha="center",
                va="center",
                fontsize=7.4,
                fontweight="bold",
                color=text_color,
                zorder=4,
            )

    sorted_ticks = sorted(time_ticks)
    if len(sorted_ticks) > 20:
        step = max(1, len(sorted_ticks) // 15)
        display_ticks = sorted_ticks[::step]
        if sorted_ticks[-1] not in display_ticks:
            display_ticks.append(sorted_ticks[-1])
        rotation = 35
    else:
        display_ticks = sorted_ticks
        rotation = 0

    ax.set_xticks(display_ticks)
    ax.set_xticklabels(
        [_fmt_num(t) for t in display_ticks],
        fontsize=8.2,
        rotation=rotation,
    )
    ax.set_yticks([0])
    ax.set_yticklabels(["CPU"], fontsize=9.5, fontweight="bold")
    ax.set_ylim(-0.55, 0.78)
    ax.set_xlim(summary.start_time, summary.end_time)

    ax.set_xlabel("Unidades de tiempo (ut)", fontsize=9.0, labelpad=5)
    ax.grid(
        axis="x",
        linestyle="--",
        alpha=0.5,
        color=theme["grid"],
        zorder=0,
    )

    fig.suptitle(
        title,
        fontsize=11,
        fontweight="bold",
        color=theme["fg"],
        y=0.97,
    )

    if show_legend:
        handles = [
            Patch(
                facecolor=color_map[pid],
                edgecolor=theme["edge"],
                label=f"{pid} ({_fmt_num(total)} ut)",
            )
            for pid, total in summary.process_totals.items()
        ]
        if summary.idle_time > 0:
            handles.append(
                Patch(
                    facecolor=color_map[IDLE_LABEL],
                    edgecolor=theme["edge"],
                    hatch="//",
                    label=f"IDLE ({_fmt_num(summary.idle_time)} ut)",
                )
            )
        if handles:
            ncol = min(len(handles), 6)
            legend = ax.legend(
                handles=handles,
                loc="lower center",
                bbox_to_anchor=(0.5, 1.03),
                frameon=True,
                fontsize=8.0,
                ncol=ncol,
            )
            legend.get_frame().set_facecolor(theme["tooltip_bg"])
            legend.get_frame().set_edgecolor(theme["grid"])
            for text in legend.get_texts():
                text.set_color(theme["fg"])

    bottom_margin = 0.02
    if show_summary:
        resumen_txt = (
            f"Total: {_fmt_num(summary.makespan)} ut  |  "
            f"CPU activa: {_fmt_num(summary.busy_time)} ut "
            f"({summary.cpu_utilization:.1f}%)  |  "
            f"Ociosa: {_fmt_num(summary.idle_time)} ut  |  "
            f"Procesos: {len(summary.process_totals)}  |  "
            f"Cambios de proceso: {summary.context_switches}"
        )
        fig.text(
            0.5,
            0.04,
            resumen_txt,
            ha="center",
            va="center",
            fontsize=8.2,
            color=theme["muted"],
            bbox={
                "boxstyle": "round,pad=0.32",
                "fc": theme["ax_bg"],
                "ec": theme["grid"],
                "alpha": 0.92,
            },
        )
        bottom_margin = 0.13

    if interactive:
        _attach_hover_tooltip(fig, ax, bar_items, summary.makespan, theme)

    fig.tight_layout(rect=(0.01, bottom_margin, 0.99, 0.91))
    return fig


def _render_ascii_chunk(chunk: list[_ParsedSegment]) -> list[str]:
    """Construye una fila ASCII alineada con su línea de tiempo."""
    cells = [f" {seg.label} ({_fmt_num(seg.duration)} ut) " for seg in chunk]
    border = "+" + "+".join("-" * len(cell) for cell in cells) + "+"
    middle = "|" + "|".join(cells) + "|"

    tick_positions = [0]
    for cell in cells:
        tick_positions.append(tick_positions[-1] + len(cell) + 1)

    tick_values = [_fmt_num(chunk[0].start)] + [_fmt_num(seg.end) for seg in chunk]

    timeline = ""
    for pos, label in zip(tick_positions, tick_values):
        pad = max(0, pos - len(timeline))
        if timeline and pad == 0:
            pad = 1
        timeline += (" " * pad) + label

    return [border, middle, border, timeline]


def format_gantt_text(
    segments: list[GanttSegment],
    max_width: int = 72,
) -> str:
    """Versión textual detallada del diagrama de Gantt (consola/respaldo)."""
    parsed = _normalize_segments(segments)
    if not parsed:
        return "[Sin segmentos]"

    summary = compute_gantt_summary(segments)
    chunks: list[list[_ParsedSegment]] = []
    current_chunk: list[_ParsedSegment] = []
    current_width = 1

    for seg in parsed:
        cell_width = len(f" {seg.label} ({_fmt_num(seg.duration)} ut) ") + 1
        if current_chunk and current_width + cell_width > max_width:
            chunks.append(current_chunk)
            current_chunk = [seg]
            current_width = 1 + cell_width
        else:
            current_chunk.append(seg)
            current_width += cell_width

    if current_chunk:
        chunks.append(current_chunk)

    lines: list[str] = []
    for idx, chunk in enumerate(chunks):
        if idx > 0:
            lines.append("")
        lines.extend(_render_ascii_chunk(chunk))

    bursts = ", ".join(
        f"{pid}={_fmt_num(total)} ut" for pid, total in summary.process_totals.items()
    )
    lines.extend(
        [
            "",
            (
                f"Resumen: Total={_fmt_num(summary.makespan)} ut | "
                f"CPU={_fmt_num(summary.busy_time)} ut "
                f"({summary.cpu_utilization:.1f}%) | "
                f"IDLE={_fmt_num(summary.idle_time)} ut | "
                f"Cambios de proceso={summary.context_switches}"
            ),
        ]
    )
    if bursts:
        lines.append(f"CPU por proceso: {bursts}")

    return "\n".join(lines)
