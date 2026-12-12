"""
app.py
Gradio web interface for the Scholarship Shortlist Merge Sort Visualizer (CISC 121).
Imports validation, scoring, and step-recording Merge Sort from sorter.py.
"""

import html
import random
import gradio as gr

from sorter import (
    MAX_GPA,
    VOLUNTEER_CAP,
    merge_sort_with_steps,
    validate_and_score,
)

# Preset datasets (unsorted, stored as strings so users can freely test invalid entries too)
SAMPLE_8 = [
    ["Maya", "3.8", "75", "84"],
    ["Liam", "4.3", "150", "90"],
    ["Ethan", "3.2", "60", "74"],
    ["Aria", "4.0", "200", "88"],   # Tests the 150h volunteer cap
    ["Noah", "3.8", "75", "84"],    # Exact tie with Maya (tests Merge Sort stability)
    ["Sofia", "3.9", "40", "78"],
    ["Priya", "4.1", "120", "86"],
    ["Devon", "3.6", "90", "95"],
]

SAMPLE_4 = [
    ["Maya", "3.8", "75", "84"],
    ["Liam", "4.3", "150", "90"],
    ["Noah", "3.8", "75", "84"],
    ["Aria", "4.0", "200", "88"],
]

RANDOM_NAMES = [
    "Aiden", "Chloe", "Farah", "Lucas", "Hana", "Owen",
    "Zara", "Mateo", "Nadia", "Caleb", "Meera", "Sam",
]

# Card palettes matching the README legend (explicit dark text keeps cards readable in dark mode)
CARD_STYLES = {
    "compare": ("#fef08a", "#ca8a04", "#713f12", "COMPARING"),   # Yellow
    "merged": ("#bbf7d0", "#16a34a", "#14532d", "MERGED"),       # Green
    "left": ("#bfdbfe", "#2563eb", "#1e3a8a", "LEFT HALF"),      # Blue
    "right": ("#fecaca", "#dc2626", "#7f1d1d", "RIGHT HALF"),    # Red
    "inactive": ("#e5e7eb", "#9ca3af", "#374151", "INACTIVE"),   # Gray
}

LEGEND_HTML = """
<div style="display:flex; flex-wrap:wrap; gap:10px; align-items:center;
            padding:10px 14px; border-radius:8px; background:#f8fafc;
            border:1px solid #cbd5e1; color:#0f172a; font-size:13px; margin-bottom:10px;">
  <strong style="margin-right:4px;">Colour Legend:</strong>
  <span><span style="display:inline-block; width:12px; height:12px; background:#bfdbfe;
        border:2px solid #2563eb; border-radius:3px; vertical-align:middle;"></span> Left half</span>
  <span><span style="display:inline-block; width:12px; height:12px; background:#fecaca;
        border:2px solid #dc2626; border-radius:3px; vertical-align:middle;"></span> Right half</span>
  <span><span style="display:inline-block; width:12px; height:12px; background:#fef08a;
        border:2px solid #ca8a04; border-radius:3px; vertical-align:middle;"></span> Comparing</span>
  <span><span style="display:inline-block; width:12px; height:12px; background:#bbf7d0;
        border:2px solid #16a34a; border-radius:3px; vertical-align:middle;"></span> Merged (high → low)</span>
  <span><span style="display:inline-block; width:12px; height:12px; background:#e5e7eb;
        border:2px solid #9ca3af; border-radius:3px; vertical-align:middle;"></span> Inactive</span>
</div>
"""

PLACEHOLDER_HTML = (
    LEGEND_HTML
    + """
<div style="padding:24px; text-align:center; border-radius:10px;
            border:1px dashed #94a3b8; background:#f8fafc; color:#475569;">
  Enter valid applicants above and click <strong>Run Merge Sort</strong> to start the simulation.
</div>
"""
)


def _in_range(index, bounds):
    """Return True if index falls inside the inclusive (start, end) tuple."""
    return bounds is not None and bounds[0] <= index <= bounds[1]


def _get_card_state(index, step):
    """Decide which colour group an applicant card belongs to in the current step."""
    compare = step["compare_indices"]
    if index in compare:
        return "compare"
    if _in_range(index, step["merged_range"]):
        return "merged"
    if _in_range(index, step["left_range"]):
        return "left"
    if _in_range(index, step["right_range"]):
        return "right"
    return "inactive"


def _format_hours(hours):
    """Format volunteer hours cleanly and label values capped at 150h."""
    text = f"{int(hours)}h" if hours.is_integer() else f"{hours:g}h"
    if hours > VOLUNTEER_CAP:
        text += " (cap)"
    return text


def render_error(message):
    """Render a visible red error banner for failed input checks."""
    safe_msg = html.escape(message)
    return (
        f'<div style="padding:12px 16px; border-radius:8px; background:#fef2f2; '
        f'border:2px solid #dc2626; color:#991b1b; font-weight:600;">'
        f'Input Error: {safe_msg}</div>'
    )


def render_step_html(step, step_num, total_steps, top_n):
    """Build the HTML card strip for a single recorded Merge Sort snapshot."""
    is_done = step["phase"] == "done"
    phase_label = step["phase"].upper()
    caption = html.escape(step["message"])
    cards_html = []

    arr = step["array"]
    for idx, app in enumerate(arr):
        state = _get_card_state(idx, step)
        bg, border, text_col, tag = CARD_STYLES[state]
        name = html.escape(app["name"])
        score = f"{app['final_score']:.2f}"
        gpa = f"{app['gpa']:.2f}"
        hours = _format_hours(app["volunteer_hours"])
        essay = f"{app['essay_score']:g}"

        badge_text = "★ SHORTLISTED" if (is_done and idx < top_n) else tag
        badge_bg = "#15803d" if (is_done and idx < top_n) else "rgba(255,255,255,0.65)"
        badge_fg = "#ffffff" if (is_done and idx < top_n) else text_col

        cards_html.append(
            f"""
            <div style="min-width:132px; max-width:155px; flex:1 1 132px;
                        padding:10px; border-radius:10px; background:{bg};
                        border:2px solid {border}; color:#0f172a; text-align:center;
                        box-shadow:0 1px 2px rgba(0,0,0,0.06);">
              <div style="font-size:11px; font-weight:700; color:{text_col}; margin-bottom:2px;">
                #{idx + 1}
              </div>
              <div style="font-size:16px; font-weight:700; word-break:break-word;">
                {name}
              </div>
              <div style="font-size:20px; font-weight:800; color:{text_col}; margin:4px 0;">
                {score}
              </div>
              <div style="font-size:11px; color:#334155; line-height:1.35;">
                GPA {gpa} · {hours}<br>Essay {essay}
              </div>
              <div style="margin-top:6px; display:inline-block; padding:2px 7px;
                          border-radius:999px; font-size:10px; font-weight:700;
                          background:{badge_bg}; color:{badge_fg};">
                {badge_text}
              </div>
            </div>
            """
        )

        # Draw the Top N cutoff line once Merge Sort completes
        if is_done and idx + 1 == top_n and top_n < len(arr):
            cards_html.append(
                f"""
                <div style="display:flex; flex-direction:column; justify-content:center;
                            align-items:center; padding:0 4px;">
                  <div style="width:0; flex:1; border-left:3px dashed #0f172a;"></div>
                  <div style="font-size:10px; font-weight:800; color:#ffffff;
                              background:#0f172a; padding:3px 6px; border-radius:4px;
                              margin:4px 0; white-space:nowrap;">
                    TOP {top_n} CUTOFF
                  </div>
                  <div style="width:0; flex:1; border-left:3px dashed #0f172a;"></div>
                </div>
                """
            )

    return f"""
    {LEGEND_HTML}
    <div style="padding:14px; border-radius:10px; background:#f8fafc;
                border:1px solid #cbd5e1; color:#0f172a;">
      <div style="display:flex; justify-content:space-between; align-items:center;
                  flex-wrap:wrap; gap:8px; margin-bottom:8px;">
        <span style="font-weight:700; font-size:14px;">Step {step_num} of {total_steps}</span>
        <span style="font-size:11px; font-weight:700; padding:3px 8px;
                     border-radius:999px; background:#e2e8f0; color:#1e293b;">
          {phase_label}
        </span>
      </div>
      <div style="font-size:15px; margin-bottom:14px; color:#1e293b;">
        {caption}
      </div>
      <div style="display:flex; flex-wrap:wrap; gap:10px; align-items:stretch;">
        {''.join(cards_html)}
      </div>
    </div>
    """


def _build_summary(ranked, top_n):
    """Explain the Top N shortlist cutoff and point out any tied scores."""
    cutoff_app = ranked[top_n - 1]
    cutoff_name = html.escape(cutoff_app["name"])
    cutoff_score = f"{cutoff_app['final_score']:.2f}"

    lines = [
        f"Shortlisted the <strong>top {top_n} of {len(ranked)}</strong> applicant(s). "
        f"The cutoff score is <strong>{cutoff_score} / 100</strong> ({cutoff_name})."
    ]

    # Highlight adjacent ties to demonstrate Merge Sort stability
    tie_notes = []
    for i in range(len(ranked) - 1):
        first, second = ranked[i], ranked[i + 1]
        if first["final_score"] == second["final_score"]:
            tie_notes.append(
                f"{html.escape(first['name'])} &amp; {html.escape(second['name'])} "
                f"({first['final_score']:.2f})"
            )
    if tie_notes:
        lines.append(
            "<strong>Tie stability note:</strong> Exact tie detected between "
            + ", ".join(tie_notes)
            + " — Merge Sort kept their original input order."
        )

    # Note if any applicant exceeded the volunteer hours cap
    capped = [html.escape(a["name"]) for a in ranked if a["volunteer_hours"] > VOLUNTEER_CAP]
    if capped:
        lines.append(
            f"<strong>Volunteer cap applied ({int(VOLUNTEER_CAP)}h max):</strong> "
            + ", ".join(capped)
            + "."
        )

    return (
        '<div style="padding:12px 16px; border-radius:8px; background:#f0fdf4; '
        'border:1px solid #86efac; color:#14532d; line-height:1.5;">'
        + "<br>".join(lines)
        + "</div>"
    )


def _parse_table_rows(table_data):
    """Convert Gradio table rows into applicant dictionaries, skipping totally blank rows."""
    if table_data is None:
        return []
    if hasattr(table_data, "values"):
        rows = table_data.values.tolist()
    else:
        rows = list(table_data)

    applicants = []
    for row in rows:
        padded = list(row) + ["", "", "", ""]
        name, gpa, hours, essay = padded[:4]
        # Skip rows where all four cells are empty (common when editing a table)
        if all(cell is None or str(cell).strip() == "" for cell in (name, gpa, hours, essay)):
            continue
        applicants.append({
            "name": name,
            "gpa": gpa,
            "volunteer_hours": hours,
            "essay_score": essay,
        })
    return applicants


def run_simulation(table_data, top_n_input):
    """Validate inputs, run Merge Sort, and update the visual player and ranking tables."""
    raw_applicants = _parse_table_rows(table_data)
    scored, top_n_int, error = validate_and_score(raw_applicants, top_n_input)

    if error is not None:
        return (
            [],
            0,
            render_error(error),
            PLACEHOLDER_HTML,
            gr.update(minimum=1, maximum=2, value=1, interactive=False),
            "",
            [],
            [],
        )

    ranked, steps = merge_sort_with_steps(scored)
    total_steps = len(steps)
    first_frame = render_step_html(steps[0], 1, total_steps, top_n_int)

    top_rows = []
    full_rows = []
    for rank, app in enumerate(ranked, start=1):
        hours_display = f"{int(app['volunteer_hours'])}" if app["volunteer_hours"].is_integer() else f"{app['volunteer_hours']:g}"
        base_row = [
            rank,
            app["name"],
            f"{app['final_score']:.2f}",
            f"{app['gpa']:.2f}",
            hours_display,
            f"{app['essay_score']:g}",
        ]
        if rank <= top_n_int:
            top_rows.append(base_row)
            full_rows.append(base_row + ["Shortlisted"])
        else:
            full_rows.append(base_row + ["Not shortlisted"])

    return (
        steps,
        top_n_int,
        "",
        first_frame,
        gr.update(minimum=1, maximum=total_steps, value=1, step=1, interactive=total_steps > 1),
        _build_summary(ranked, top_n_int),
        top_rows,
        full_rows,
    )


def show_step(step_num, steps, top_n):
    """Render whichever step the user drags the slider to."""
    if not steps:
        return PLACEHOLDER_HTML
    idx = max(0, min(int(step_num) - 1, len(steps) - 1))
    return render_step_html(steps[idx], idx + 1, len(steps), top_n)


def _jump(new_step, steps, top_n):
    """Clamp new_step within bounds and return updated slider value and HTML."""
    if not steps:
        return 1, PLACEHOLDER_HTML
    clamped = max(1, min(new_step, len(steps)))
    return clamped, render_step_html(steps[clamped - 1], clamped, len(steps), top_n)


def go_first(steps, top_n):
    return _jump(1, steps, top_n)


def go_prev(current_step, steps, top_n):
    return _jump(int(current_step) - 1, steps, top_n)


def go_next(current_step, steps, top_n):
    return _jump(int(current_step) + 1, steps, top_n)


def go_last(steps, top_n):
    return _jump(len(steps), steps, top_n)


def make_random_dataset():
    """Generate 6 fresh random applicants so the app can be tested on new inputs."""
    names = random.sample(RANDOM_NAMES, 6)
    rows = []
    for name in names:
        gpa = f"{round(random.uniform(2.5, MAX_GPA), 1)}"
        hours = str(random.randrange(10, 185, 5))
        essay = str(random.randint(60, 99))
        rows.append([name, gpa, hours, essay])
    return rows, 3


with gr.Blocks(title="Scholarship Shortlist — Merge Sort Visualizer") as demo:
    steps_state = gr.State([])
    top_n_state = gr.State(3)

    gr.Markdown(
        """
        # Scholarship Shortlist — Merge Sort Visualizer
        Enter or edit applicants below, pick how many finalists to shortlist (**Top N**), and click
        **Run Merge Sort** to step through how applicants are ranked from **highest to lowest**.

        **Final Score (0–100):** `0.40 × (GPA / 4.3 × 100)` + `0.35 × Essay` + `0.25 × (min(Hours, 150) / 150 × 100)`
        """
    )

    with gr.Row():
        btn_sample_8 = gr.Button("Load Sample (8 Applicants)")
        btn_sample_4 = gr.Button("Load Small Demo (4 Applicants)")
        btn_random = gr.Button("Randomize 6 Applicants")
        btn_clear = gr.Button("Clear Table")

    applicant_table = gr.Dataframe(
        headers=["Name", "GPA (0.0–4.3)", "Volunteer Hours (>= 0)", "Essay Score (0–100)"],
        datatype=["str", "str", "str", "str"],
        value=SAMPLE_8,
        type="array",
        interactive=True,
        label="Applicants (click any cell to edit; use table controls to add or remove rows)",
    )

    with gr.Row():
        top_n_input = gr.Number(
            label="Top N (Shortlist Size — must be a whole number from 1 to applicant count)",
            value=3,
        )
        run_btn = gr.Button("Run Merge Sort", variant="primary")

    error_box = gr.HTML("")

    gr.Markdown("## Step-by-Step Merge Sort Simulation")
    visualizer = gr.HTML(PLACEHOLDER_HTML)

    step_slider = gr.Slider(
        minimum=1,
        maximum=2,
        value=1,
        step=1,
        label="Simulation Step",
        interactive=False,
    )

    with gr.Row():
        first_btn = gr.Button("⏮ First")
        prev_btn = gr.Button("◀ Previous")
        next_btn = gr.Button("Next ▶")
        last_btn = gr.Button("⏭ Final Result")

    gr.Markdown("## Shortlist & Full Ranking")
    summary_box = gr.HTML("")

    with gr.Row():
        top_n_table = gr.Dataframe(
            headers=["Rank", "Name", "Final Score", "GPA", "Hours", "Essay"],
            interactive=False,
            label="Top N Shortlist",
        )
        full_table = gr.Dataframe(
            headers=["Rank", "Name", "Final Score", "GPA", "Hours", "Essay", "Status"],
            interactive=False,
            label="Full Ranking",
        )

    # Wire up preset buttons
    btn_sample_8.click(lambda: (SAMPLE_8, 3), outputs=[applicant_table, top_n_input])
    btn_sample_4.click(lambda: (SAMPLE_4, 2), outputs=[applicant_table, top_n_input])
    btn_random.click(make_random_dataset, outputs=[applicant_table, top_n_input])
    btn_clear.click(lambda: ([["", "", "", ""]], 1), outputs=[applicant_table, top_n_input])

    # Wire up sort button and auto-run once when the page opens
    run_outputs = [
        steps_state,
        top_n_state,
        error_box,
        visualizer,
        step_slider,
        summary_box,
        top_n_table,
        full_table,
    ]
    run_btn.click(run_simulation, inputs=[applicant_table, top_n_input], outputs=run_outputs)
    demo.load(run_simulation, inputs=[applicant_table, top_n_input], outputs=run_outputs)

    # Wire up playback controls
    step_slider.input(show_step, inputs=[step_slider, steps_state, top_n_state], outputs=[visualizer])
    first_btn.click(go_first, inputs=[steps_state, top_n_state], outputs=[step_slider, visualizer])
    prev_btn.click(go_prev, inputs=[step_slider, steps_state, top_n_state], outputs=[step_slider, visualizer])
    next_btn.click(go_next, inputs=[step_slider, steps_state, top_n_state], outputs=[step_slider, visualizer])
    last_btn.click(go_last, inputs=[steps_state, top_n_state], outputs=[step_slider, visualizer])


if __name__ == "__main__":
    import os
    demo.launch(
        server_name="0.0.0.0",
        server_port=int(os.environ.get("PORT", 7860)),
    )