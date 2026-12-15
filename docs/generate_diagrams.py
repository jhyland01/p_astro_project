#!/usr/bin/env python3
"""Generate Keynote/Raschka-style vector SVG architecture diagram for p_astro_project.

Standalone pure-Python script (standard library only).
Outputs:
    docs/diagrams/p_astro_inference_pipeline.svg
"""

from __future__ import annotations

import html
import math
import pathlib
from typing import Iterable, List, Optional, Sequence, Tuple


FONT_STACK = "Inter, -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"

PALETTE = {
    "io":        ("#E8F1FD", "#3B82F6", "#0F172A"),
    "norm":      ("#FEF3C7", "#D97706", "#78350F"),
    "attn":      ("#D9F5EE", "#0D9488", "#0F172A"),
    "ffn":       ("#E8EAFC", "#4F46E5", "#0F172A"),
    "accent":    ("#F1E8FF", "#7C3AED", "#2E1065"),
    "highlight": ("#FFEDD5", "#EA580C", "#431407"),
    "green":     ("#DCFCE7", "#16A34A", "#14532D"),
    "slate":     ("#EEF2F6", "#475569", "#0F172A"),
    "container": ("#F8FAFC", "#CBD5E1", "#475569"),
}

ARROW_MARKERS = {
    "arrow":       "#334155",
    "arrowTeal":   "#0D9488",
    "arrowPurple": "#7C3AED",
    "arrowOrange": "#EA580C",
    "arrowBlue":   "#3B82F6",
    "arrowGreen":  "#16A34A",
}


class SVGCanvas:
    """Minimal pure-Python vector canvas for Keynote/Raschka-style diagrams."""

    def __init__(self, width: int, height: int, bg_rx: int = 16):
        self.width = int(width)
        self.height = int(height)
        self.bg_rx = int(bg_rx)
        self.elements: List[str] = []

    def add(self, snippet: str) -> None:
        self.elements.append(snippet)

    def header(
        self,
        title: str,
        subtitle: Optional[str] = None,
        x: float = 32,
        y: float = 34,
    ) -> None:
        self.text(x, y, title, size=17.5, weight=700, color="#0F172A", anchor="start")
        if subtitle:
            self.text(x, y + 22, subtitle, size=11.5, weight=500, color="#64748B", anchor="start")

    def text(
        self,
        x: float,
        y: float,
        content: str,
        size: float = 13,
        weight: int = 600,
        color: str = "#0F172A",
        anchor: str = "middle",
    ) -> None:
        self.add(
            f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" '
            f'dominant-baseline="central" font-family="{FONT_STACK}" '
            f'font-size="{size}" font-weight="{weight}" fill="{color}">'
            f'{html.escape(content)}</text>'
        )

    def box(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        label: str,
        style: str = "slate",
        sublabel: Optional[str] = None,
        rx: float = 8,
        font_size: float = 11.8,
        stroke_width: float = 1.5,
        dashed: bool = False,
        shadow: bool = True,
    ) -> Tuple[float, float, float, float]:
        fill, stroke, fg = PALETTE[style]
        dash = ' stroke-dasharray="5,4"' if dashed else ""
        filt = ' filter="url(#softShadow)"' if shadow else ""
        self.add(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
            f'rx="{rx}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{stroke_width}"{dash}{filt}/>'
        )
        cx = x + w / 2.0
        if sublabel:
            self.text(cx, y + h * 0.36, label, size=font_size, weight=600, color=fg)
            self.text(cx, y + h * 0.72, sublabel, size=font_size - 2.2, weight=500, color="#64748B")
        else:
            self.text(cx, y + h / 2.0, label, size=font_size, weight=600, color=fg)
        return (x, y, w, h)

    def norm_bar(
        self,
        x: float,
        y: float,
        w: float,
        label: str,
        h: float = 28,
        style: str = "norm",
    ) -> Tuple[float, float, float, float]:
        return self.box(
            x, y, w, h, label, style=style, rx=5.5, font_size=10.8, stroke_width=1.3, shadow=False
        )

    def container(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        title: Optional[str] = None,
        badge: Optional[str] = None,
        fill: str = "#F8FAFC",
        stroke: str = "#CBD5E1",
        rx: float = 12,
        dashed: bool = False,
        title_color: str = "#475569",
    ) -> Tuple[float, float, float, float]:
        dash = ' stroke-dasharray="6,4"' if dashed else ""
        self.add(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
            f'rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="1.4"{dash}/>'
        )
        if title:
            self.text(x + 12, y + 17, title, size=10.5, weight=700, color=title_color, anchor="start")
        if badge:
            bw = max(42, len(badge) * 6.4 + 16)
            bx = x + w - bw - 10
            by = y + 7
            self.add(
                f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="20" '
                f'rx="10" fill="#FFFFFF" stroke="{stroke}" stroke-width="1.2"/>'
            )
            self.text(bx + bw / 2.0, by + 10, badge, size=9.6, weight=700, color=title_color)
        return (x, y, w, h)

    def arrow(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        color: str = "#334155",
        width: float = 1.6,
        dashed: bool = False,
        marker: Optional[str] = "arrow",
    ) -> None:
        dash = ' stroke-dasharray="4,3"' if dashed else ""
        m_attr = f' marker-end="url(#{marker})"' if marker else ""
        self.add(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{color}" stroke-width="{width}" stroke-linecap="round"{dash}{m_attr}/>'
        )

    def path(
        self,
        d: str,
        color: str = "#334155",
        width: float = 1.6,
        dashed: bool = False,
        marker: Optional[str] = "arrow",
    ) -> None:
        dash = ' stroke-dasharray="4,3"' if dashed else ""
        m_attr = f' marker-end="url(#{marker})"' if marker else ""
        self.add(
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" '
            f'stroke-linecap="round" stroke-linejoin="round"{dash}{m_attr}/>'
        )

    def elbow(
        self,
        points: Sequence[Tuple[float, float]],
        radius: float = 8.0,
        color: str = "#334155",
        width: float = 1.6,
        dashed: bool = False,
        marker: Optional[str] = "arrow",
    ) -> None:
        if len(points) < 2:
            return
        if len(points) == 2:
            self.arrow(
                points[0][0], points[0][1], points[1][0], points[1][1],
                color=color, width=width, dashed=dashed, marker=marker,
            )
            return

        cmds = [f"M {points[0][0]:.1f} {points[0][1]:.1f}"]
        for i in range(1, len(points) - 1):
            p0, p1, p2 = points[i - 1], points[i], points[i + 1]
            v1 = (p1[0] - p0[0], p1[1] - p0[1])
            v2 = (p2[0] - p1[0], p2[1] - p1[1])
            len1 = math.hypot(*v1)
            len2 = math.hypot(*v2)
            r = min(radius, len1 * 0.45, len2 * 0.45)
            if r < 0.5 or len1 < 1e-6 or len2 < 1e-6:
                cmds.append(f"L {p1[0]:.1f} {p1[1]:.1f}")
                continue
            sx = p1[0] - (v1[0] / len1) * r
            sy = p1[1] - (v1[1] / len1) * r
            ex = p1[0] + (v2[0] / len2) * r
            ey = p1[1] + (v2[1] / len2) * r
            cmds.append(f"L {sx:.1f} {sy:.1f} Q {p1[0]:.1f} {p1[1]:.1f} {ex:.1f} {ey:.1f}")
        cmds.append(f"L {points[-1][0]:.1f} {points[-1][1]:.1f}")
        self.path(" ".join(cmds), color=color, width=width, dashed=dashed, marker=marker)

    def pill_label(
        self,
        cx: float,
        cy: float,
        label: str,
        color: str = "#475569",
        bg: str = "#FFFFFF",
        stroke: str = "#E2E8F0",
        min_w: float = 34.0,
        font_size: float = 9.6,
    ) -> None:
        w = max(min_w, len(label) * (font_size * 0.58) + 14)
        h = 19
        self.add(
            f'<rect x="{cx - w / 2:.1f}" y="{cy - h / 2:.1f}" width="{w:.1f}" height="{h}" '
            f'rx="9.5" fill="{bg}" stroke="{stroke}" stroke-width="1.0"/>'
        )
        self.text(cx, cy, label, size=font_size, weight=600, color=color)

    def legend(
        self,
        items: Iterable[Tuple[str, str]],
        y: float,
        x: float = 32,
    ) -> None:
        items_list = list(items)
        usable_w = self.width - 2 * x
        step = usable_w / max(1, len(items_list))
        for i, (st, lbl) in enumerate(items_list):
            lx = x + i * step
            fill, stroke, _ = PALETTE[st]
            self.add(
                f'<rect x="{lx:.1f}" y="{y - 6:.1f}" width="12" height="12" '
                f'rx="3" fill="{fill}" stroke="{stroke}" stroke-width="1.3"/>'
            )
            self.text(lx + 18, y, lbl, size=10.5, weight=500, color="#64748B", anchor="start")

    def render(self) -> str:
        markers = []
        for mid, col in ARROW_MARKERS.items():
            markers.append(
                f'    <marker id="{mid}" viewBox="0 0 10 10" refX="8.5" refY="5" '
                f'markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">\n'
                f'      <path d="M 0 1.2 L 9 5 L 0 8.8 z" fill="{col}"/>\n'
                f'    </marker>'
            )
        defs = (
            '  <defs>\n'
            '    <filter id="softShadow" x="-8%" y="-8%" width="116%" height="122%">\n'
            '      <feDropShadow dx="0" dy="1.5" stdDeviation="2.0" flood-color="#0F172A" flood-opacity="0.06"/>\n'
            '    </filter>\n'
            + "\n".join(markers)
            + '\n  </defs>'
        )
        bg = (
            f'  <rect x="1" y="1" width="{self.width - 2}" height="{self.height - 2}" '
            f'rx="{self.bg_rx}" fill="#FFFFFF" stroke="#E2E8F0" stroke-width="1.5"/>'
        )
        body = "\n  ".join(self.elements)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width} {self.height}" '
            f'width="{self.width}" height="{self.height}">\n'
            f'{defs}\n{bg}\n  {body}\n</svg>\n'
        )

    def save(self, path: str | pathlib.Path) -> pathlib.Path:
        out = pathlib.Path(path)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(self.render(), encoding="utf-8")
        return out


def build_p_astro_diagram() -> SVGCanvas:
    c = SVGCanvas(width=1220, height=486)
    c.header(
        "P_astro Project — Hierarchical GW Population & Thresholding Pipeline",
        "GWTC-3 Power-Law + Peak Hyperposteriors · Gibbs BBH Sampling · Bilby H1/L1/V1 Injection · P_astro Rate & Purity",
    )

    # Column headers (y=84, cleanly above y=112 top rail)
    col_headers = [
        (128, "1. GWTC-3 Population Prior"),
        (368, "2. Gibbs Posterior Sampling"),
        (626, "3. Bilby Detector Simulation"),
        (876, "4. Rate & P_astro Statistic"),
        (1102, "5. Outputs & Explorer"),
    ]
    for cx, title in col_headers:
        c.text(cx, 84, title, size=11.5, weight=700, color="#334155")

    # ── Top Rail: GWTC-3 Data Release -> Astrophysical Rate (TAR) ─────────
    # Runs cleanly at y=112 above all containers (which start at y=136)
    c.elbow(
        [(128, 144), (128, 112), (876, 112), (876, 141)],
        radius=8,
        color="#3B82F6",
        marker="arrowBlue",
    )
    c.pill_label(
        502, 112,
        "GWTC-3 Power-Law + Peak Mass PPD & Rate Density",
        color="#1D4ED8",
        bg="#EFF6FF",
        stroke="#BFDBFE",
        font_size=9.5,
    )

    # ── Col 1: GWTC-3 Population Prior (x=28..228, w=200) ─────────────────
    c.box(28, 144, 200, 62, "GWTC-3 Data Release", style="io", sublabel="Power-Law + Peak (O1–O3)")
    c.box(28, 234, 200, 62, "Hyperposterior Draw", style="slate", sublabel="select_hyperposterior.py · Λ_j")
    c.arrow(128, 206, 128, 231, color="#334155")

    c.pill_label(128, 326, "nsets draws · z_max = 2.3", color="#475569", bg="#F8FAFC", stroke="#CBD5E1", font_size=9.4)
    c.arrow(128, 316, 128, 298, color="#94A3B8", width=1.2, dashed=True, marker=None)

    # ── Col 2: Gibbs Posterior Sampling (x=262..474, w=212) ───────────────
    c.container(262, 136, 212, 260, title="gibbs_sample.py", badge="×1000 / set")
    c.box(274, 168, 188, 54, "Mass Gibbs Step", style="accent", sublabel="m₁ → q | m₁ > m₂ (inv-CDF)")
    c.box(274, 242, 188, 54, "Spin & Redshift Draws", style="ffn", sublabel="Beta a₁,a₂ · ξ_spin tilt · z")
    c.box(274, 316, 188, 60, "Derived BBH Params", style="slate", sublabel="m₂ · χ_eff · χ_p → CSV")

    # Col 1 -> Col 2 & internal vertical flow
    c.elbow([(228, 265), (246, 265), (246, 195), (271, 195)], radius=6, color="#7C3AED", marker="arrowPurple")
    c.arrow(368, 222, 368, 239, color="#334155")
    c.arrow(368, 296, 368, 313, color="#334155")

    # ── Col 3: Bilby Detector Simulation (x=514..738, w=224) ──────────────
    c.container(514, 136, 224, 260, title="generate_SNRs_FARs.py", badge="Bilby")
    c.box(526, 168, 200, 54, "IMRPhenomPv2 Signal", style="attn", sublabel="Detector frame · extrinsic Ω")
    c.box(526, 242, 200, 54, "H1 / L1 / V1 Injection", style="attn", sublabel="Stationary PSD · 20–2048 Hz")
    c.norm_bar(526, 330, 200, "Network SNR  ρ_net", h=30)
    c.text(626, 377, "ρ_net = √(ρ_H1² + ρ_L1² + ρ_V1²)", size=9.6, weight=500, color="#64748B")

    # Col 2 -> Col 3 (clean gutter S-elbow) & internal vertical flow
    c.elbow([(462, 346), (494, 346), (494, 195), (523, 195)], radius=7, color="#0D9488", marker="arrowTeal")
    c.arrow(626, 222, 626, 239, color="#0D9488", marker="arrowTeal")
    c.arrow(626, 296, 626, 327, color="#0D9488", marker="arrowTeal")

    # ── Col 4: Rate & P_astro Computation (x=776..976, w=200) ─────────────
    c.box(776, 144, 200, 62, "Astrophysical Rate (TAR)", style="highlight", sublabel="Mass PPD + ⟨V(ρ)⟩ integral")
    c.box(776, 232, 200, 62, "P_astro Thresholding", style="accent", sublabel="TAR vs FAR · event_rate.ipynb")
    c.box(776, 318, 200, 62, "FAR Parameterisation", style="highlight", sublabel="Lynch et al. · FAR₈ e^−(ρ−8)/α")

    # Col 3 -> Col 4 (razor-straight horizontal from Network SNR into FAR Parameterisation)
    c.arrow(726, 345, 773, 345, color="#EA580C", marker="arrowOrange")
    # Symmetric vertical convergence into P_astro Thresholding
    c.arrow(876, 206, 876, 229, color="#EA580C", marker="arrowOrange")
    c.arrow(876, 318, 876, 297, color="#EA580C", marker="arrowOrange")

    # ── Col 5: Outputs & Explorer (x=1012..1192, w=180) ───────────────────
    c.box(
        1012, 232, 180, 62,
        "Detection Rate & Purity",
        style="green",
        sublabel="Expected rate vs P_astro cut",
    )
    c.box(
        1012, 318, 180, 62,
        "SQLite & Flask Explorer",
        style="slate",
        sublabel="create_database.py · Plotly UI",
        dashed=True,
        shadow=False,
    )

    # Col 4 -> Col 5 (two parallel straight horizontal arrows, zero crossings)
    c.arrow(976, 263, 1009, 263, color="#16A34A", marker="arrowGreen")
    c.arrow(976, 349, 1009, 349, color="#64748B", width=1.4, dashed=True, marker="arrow")

    # Legend (evenly distributed along bottom)
    c.legend(
        [
            ("io", "GWTC-3 Data Release"),
            ("accent", "Gibbs & P_astro Core"),
            ("ffn", "Spin / Redshift Priors"),
            ("attn", "Bilby Waveform & PSD"),
            ("norm", "Matched-Filter SNR"),
            ("highlight", "TAR / FAR Conversion"),
            ("green", "Rate & Purity Output"),
        ],
        y=450,
        x=32,
    )

    return c


def main() -> None:
    repo_root = pathlib.Path(__file__).resolve().parent.parent
    out_path = repo_root / "docs" / "diagrams" / "p_astro_inference_pipeline.svg"
    canvas = build_p_astro_diagram()
    canvas.save(out_path)
    print(f"Saved {out_path}")


if __name__ == "__main__":
    main()
