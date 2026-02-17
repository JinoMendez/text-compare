"""Self-contained HTML report generation with side-by-side panels."""

import html
import os
from .models import Sentence, MatchGroup, ComparisonResult

# 12-color palette (distinguishable, accessible)
COLORS = [
    '#FFADAD', '#FFD6A5', '#FDFFB6', '#CAFFBF',
    '#9BF6FF', '#A0C4FF', '#BDB2FF', '#FFC6FF',
    '#FFB5C2', '#F0E68C', '#B5EAD7', '#C7CEEA',
]


def _build_highlight_map(
    sentences: list[Sentence],
    groups: list[MatchGroup],
    side: int,
) -> dict[int, int]:
    """Map sentence index → group color_index for one side."""
    mapping = {}
    for g in groups:
        indices = g.sent1_indices if side == 1 else g.sent2_indices
        for idx in indices:
            mapping[idx] = g.color_index
    return mapping


def _render_text_panel(
    sentences: list[Sentence],
    highlight_map: dict[int, int],
    groups: list[MatchGroup],
    side: int,
) -> str:
    """Render sentences as HTML spans with highlight colors."""
    parts = []
    for sent in sentences:
        escaped = html.escape(sent.text)
        if sent.index in highlight_map:
            ci = highlight_map[sent.index]
            # Find which group this belongs to for data attribute
            group_id = -1
            for gi, g in enumerate(groups):
                indices = g.sent1_indices if side == 1 else g.sent2_indices
                if sent.index in indices:
                    group_id = gi
                    break
            parts.append(
                f'<span class="match" data-group="{group_id}" '
                f'style="background-color:{COLORS[ci]}">'
                f'{escaped}</span>'
            )
        else:
            parts.append(f'<span>{escaped}</span>')
    return ' '.join(parts)


def generate_report(result: ComparisonResult, output_path: str | None = None) -> str:
    """Generate a self-contained HTML report.

    If output_path is given, writes to file. Always returns the HTML string.
    """
    dir1 = 'rtl' if result.file1_is_rtl else 'ltr'
    dir2 = 'rtl' if result.file2_is_rtl else 'ltr'

    hl1 = _build_highlight_map(result.file1_sentences, result.groups, side=1)
    hl2 = _build_highlight_map(result.file2_sentences, result.groups, side=2)

    panel1 = _render_text_panel(result.file1_sentences, hl1, result.groups, side=1)
    panel2 = _render_text_panel(result.file2_sentences, hl2, result.groups, side=2)

    # Build match list for sidebar
    match_rows = []
    for gi, g in enumerate(groups := result.groups):
        r1 = g.sent1_range
        r2 = g.sent2_range
        match_rows.append(
            f'<div class="match-item" data-group="{gi}" '
            f'style="border-left: 4px solid {COLORS[g.color_index]}">'
            f'<strong>Group {gi + 1}</strong> '
            f'({g.avg_similarity:.0%} similar)<br>'
            f'File 1: sentences {r1[0]+1}-{r1[1]+1} &harr; '
            f'File 2: sentences {r2[0]+1}-{r2[1]+1}'
            f'</div>'
        )

    file1_name = html.escape(os.path.basename(result.file1_path))
    file2_name = html.escape(os.path.basename(result.file2_path))

    report_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Plagiarism Report: {file1_name} vs {file2_name}</title>
<style>
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    background: #f5f5f5;
    color: #333;
}}
.header {{
    background: #2c3e50;
    color: white;
    padding: 20px 30px;
}}
.header h1 {{ font-size: 1.4em; margin-bottom: 8px; }}
.stats {{
    display: flex;
    gap: 30px;
    flex-wrap: wrap;
}}
.stat {{
    background: rgba(255,255,255,0.1);
    padding: 8px 16px;
    border-radius: 6px;
    font-size: 0.9em;
}}
.stat strong {{ color: #3498db; }}
.container {{
    display: flex;
    height: calc(100vh - 130px);
}}
.sidebar {{
    width: 280px;
    min-width: 280px;
    background: #fff;
    border-right: 1px solid #ddd;
    overflow-y: auto;
    padding: 15px;
}}
.sidebar h3 {{
    margin-bottom: 12px;
    color: #2c3e50;
    font-size: 1em;
}}
.match-item {{
    padding: 8px 12px;
    margin-bottom: 8px;
    border-radius: 4px;
    cursor: pointer;
    font-size: 0.85em;
    background: #fafafa;
    transition: background 0.2s;
}}
.match-item:hover {{ background: #eee; }}
.match-item.active {{ background: #dbeafe; }}
.panels {{
    flex: 1;
    display: flex;
    gap: 0;
    overflow: hidden;
}}
.panel {{
    flex: 1;
    overflow-y: auto;
    padding: 20px 25px;
    background: #fff;
    line-height: 1.8;
    font-size: 1em;
}}
.panel:first-child {{ border-right: 2px solid #e0e0e0; }}
.panel-header {{
    position: sticky;
    top: 0;
    background: #fff;
    padding: 10px 0;
    border-bottom: 1px solid #eee;
    margin-bottom: 15px;
    font-weight: bold;
    color: #2c3e50;
    z-index: 10;
}}
.panel[dir="rtl"] {{
    font-family: 'Traditional Arabic', 'Simplified Arabic', 'Amiri', 'Noto Naskh Arabic',
                 'Segoe UI', Tahoma, sans-serif;
}}
.match {{
    padding: 2px 4px;
    border-radius: 3px;
    cursor: pointer;
    transition: outline 0.2s;
}}
.match.active-highlight {{
    outline: 3px solid #e74c3c;
    outline-offset: 1px;
}}
@media (max-width: 900px) {{
    .container {{ flex-direction: column; height: auto; }}
    .sidebar {{ width: 100%; min-width: unset; border-right: none; border-bottom: 1px solid #ddd; max-height: 200px; }}
    .panels {{ flex-direction: column; }}
    .panel {{ min-height: 40vh; }}
    .panel:first-child {{ border-right: none; border-bottom: 2px solid #e0e0e0; }}
}}
</style>
</head>
<body>

<div class="header">
    <h1>Plagiarism Detection Report</h1>
    <div class="stats">
        <div class="stat">Overall similarity: <strong>{result.similarity_pct:.1f}%</strong></div>
        <div class="stat">File 1 matched: <strong>{result.file1_matched_sentences}/{len(result.file1_sentences)}</strong> sentences</div>
        <div class="stat">File 2 matched: <strong>{result.file2_matched_sentences}/{len(result.file2_sentences)}</strong> sentences</div>
        <div class="stat">Match groups: <strong>{len(result.groups)}</strong></div>
    </div>
</div>

<div class="container">
    <div class="sidebar">
        <h3>Matched Passages</h3>
        {''.join(match_rows) if match_rows else '<p style="color:#999;font-size:0.9em">No matches found.</p>'}
    </div>
    <div class="panels">
        <div class="panel" dir="{dir1}">
            <div class="panel-header">{file1_name}</div>
            {panel1}
        </div>
        <div class="panel" dir="{dir2}">
            <div class="panel-header">{file2_name}</div>
            {panel2}
        </div>
    </div>
</div>

<script>
(function() {{
    const matchItems = document.querySelectorAll('.match-item');
    const matchSpans = document.querySelectorAll('.match');

    function clearActive() {{
        matchItems.forEach(el => el.classList.remove('active'));
        matchSpans.forEach(el => el.classList.remove('active-highlight'));
    }}

    function activateGroup(groupId) {{
        clearActive();
        const item = document.querySelector('.match-item[data-group="' + groupId + '"]');
        if (item) item.classList.add('active');

        const spans = document.querySelectorAll('.match[data-group="' + groupId + '"]');
        spans.forEach(el => {{
            el.classList.add('active-highlight');
        }});

        // Scroll first match in each panel into view
        const panels = document.querySelectorAll('.panel');
        panels.forEach(panel => {{
            const first = panel.querySelector('.match[data-group="' + groupId + '"]');
            if (first) first.scrollIntoView({{ behavior: 'smooth', block: 'center' }});
        }});
    }}

    matchItems.forEach(item => {{
        item.addEventListener('click', function() {{
            activateGroup(this.dataset.group);
        }});
    }});

    matchSpans.forEach(span => {{
        span.addEventListener('click', function() {{
            activateGroup(this.dataset.group);
        }});
    }});
}})();
</script>

</body>
</html>"""

    if output_path:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report_html)

    return report_html
