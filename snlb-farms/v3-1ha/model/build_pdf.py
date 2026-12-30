#!/usr/bin/env python3
"""Build the December 2026 SNLB Farms 1-hectare plan as a print-ready A4 PDF."""
from __future__ import annotations

from pathlib import Path

import markdown
from weasyprint import HTML

ROOT = Path(__file__).resolve().parents[1]
MD_PATH = ROOT / "SNLB_Farms_Comprehensive_Feasibility_Study_1ha.md"
OUT_PDF = ROOT / "SNLB_Farms_Comprehensive_Feasibility_Study_1ha.pdf"
OUT_HTML = ROOT / "build" / "im.html"

CSS = r"""
@page {
  size: A4;
  margin: 16mm 14mm 18mm 14mm;
  @top-left {
    content: "SNLB Farms  ·  Comprehensive Feasibility Study  ·  December 2026";
    font-family: Inter, "Noto Sans", "DejaVu Sans", sans-serif;
    font-size: 7.5pt;
    color: #5a656c;
  }
  @top-right {
    content: "CONFIDENTIAL";
    font-family: Inter, "Noto Sans", "DejaVu Sans", sans-serif;
    font-size: 7.5pt;
    font-weight: 700;
    color: #8a1f1f;
    letter-spacing: 0.08em;
  }
  @bottom-left {
    content: "December 2026  ·  ₦8 million  ·  1 ha start  ·  Ogun → Mile 12";
    font-family: Inter, "Noto Sans", "DejaVu Sans", sans-serif;
    font-size: 7.5pt;
    color: #5a656c;
  }
  @bottom-right {
    content: "Page " counter(page);
    font-family: Inter, "Noto Sans", "DejaVu Sans", sans-serif;
    font-size: 7.5pt;
    color: #1f2a30;
  }
}
@page :first {
  margin: 0;
  @top-left { content: none; }
  @top-right { content: none; }
  @bottom-left { content: none; }
  @bottom-right { content: none; }
}
html, body {
  font-family: Inter, "Noto Sans", "DejaVu Sans", sans-serif;
  font-size: 9.4pt;
  line-height: 1.42;
  color: #1c2428;
}
.cover {
  page: first;
  page-break-after: always;
  min-height: 297mm;
  background: #14261f;
  color: #f4efe4;
  padding: 22mm 20mm 18mm 20mm;
}
.cover h1 { font-size: 26pt; line-height: 1.15; margin: 8mm 0 3mm; color: #f4efe4; }
.cover h1 span { display: block; font-size: 14pt; font-weight: 500; color: #c4a35a; margin-top: 3mm; }
.cover p, .cover dd { color: #f4efe4; }
.eyebrow { letter-spacing: 0.12em; text-transform: uppercase; font-size: 8.5pt; color: #c4a35a; }
.rule { height: 1px; background: #c4a35a; margin: 6mm 0; }
.lede { font-size: 11pt; line-height: 1.45; }
.cover dl { margin-top: 10mm; }
.cover dt { color: #c4a35a; font-size: 8pt; letter-spacing: 0.06em; text-transform: uppercase; margin-top: 3mm; }
.cover dd { margin: 0.6mm 0 0; }
.foot { margin-top: 16mm; display: flex; justify-content: space-between; font-size: 8.5pt; color: #d7c7a1; }
h1, h2, h3 { color: #1b4d3e; page-break-after: avoid; }
h2 { font-size: 13.5pt; margin-top: 7mm; border-bottom: 1px solid #d5ddd8; padding-bottom: 1mm; }
h3 { font-size: 11pt; margin-top: 4.5mm; }
table { width: 100%; border-collapse: collapse; margin: 2.5mm 0 4mm; font-size: 8.3pt; }
th, td { border: 1px solid #d5ddd8; padding: 1.4mm 1.8mm; vertical-align: top; }
th { background: #eef4f0; text-align: left; }
img { max-width: 100%; }
"""


def md_to_body_html(text: str) -> str:
    lines = text.splitlines()
    if lines and lines[0].startswith("# "):
        lines = lines[1:]
    if lines and lines[0].startswith("# "):
        lines = lines[1:]
    text = "\n".join(lines)
    return markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists", "nl2br"])


COVER = """
<section class="cover">
  <p class="eyebrow">Confidential · Promoters and farm-management company</p>
  <h1>SNLB Farms<span>Comprehensive Feasibility Study — December 2026</span></h1>
  <div class="rule"></div>
  <p class="lede">₦8 million opening capital. The farm starts on 1 hectare. Scarcity season as the first cycle in 2027. Cycle 1 leases 3 acres at ₦30,000 per acre. Fifteen percent of net profit to the farm management company, then half of the remainder reinvested and half held as buffer. An optional ₦80 million injection after Cycle 1 can accelerate the road to 100 hectares.</p>
  <dl>
    <dt>Starting point</dt><dd>1 hectare, scarcity harvest July–September 2027</dd>
    <dt>Cultivation start</dt><dd>Nursery 1–7 April 2027; transplant 1–7 May 2027</dd>
    <dt>Path</dt><dd>1 → 3 → 4 → 14 → 18 → 58 → 74 → 100 ha, reached in Cycle 8; Cycle 5 if the ₦80 million is injected</dd>
    <dt>Planning NPV</dt><dd>₦2.86 billion at 18%, five years, no terminal value; ₦5.12 billion with the optional injection</dd>
  </dl>
  <div class="foot">
    <span>Ogun State → Mile 12, Lagos</span>
    <span>SNLB ENTERPRISE BN 6922259</span>
  </div>
</section>
"""


def main() -> None:
    source = MD_PATH.read_text(encoding="utf-8")
    body = md_to_body_html(source)
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <title>SNLB Farms — Comprehensive Feasibility Study, 1 hectare start, December 2026</title>
  <style>{CSS}</style>
</head>
<body>
{COVER}
<main>
{body}
</main>
</body>
</html>
"""
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(html, encoding="utf-8")
    HTML(string=html, base_url=str(ROOT)).write_pdf(OUT_PDF)
    print(f"Wrote {OUT_PDF} ({OUT_PDF.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
