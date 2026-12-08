"""F11: EXPLAIN ANALYZE of lab query q1 under H0 (default) and H1 (enable_nestloop off), read from the lab plan files.

The plan files are read at render time, so the figure follows the latest recording of the lab. One data unit is one inch,
and the figure is drawn at the size it has on the slide, so a font size in pt is its slide size.
"""
import json
from pathlib import Path

from _draw import box, label, new_axes, save_diagram, text_size
from style import BAD, BAD_TINT, CLASSIC, CLASSIC_TINT, INK, MUTED, plt

PLAN_DIR = Path(__file__).resolve().parents[2] / "lab-work-work" / "prototype" / "data" / "plans"
PANELS = [("q1_H0.json", "H0: default settings"), ("q1_H1.json", "H1: SET enable_nestloop = off")]
JOINS = {"Nested Loop", "Hash Join", "Merge Join"}
PANEL_W, FONT, LINE_MAX = 6.5, 12, 2.0
PAD_X, PAD_Y, LEVEL_GAP, HEADER_H, FOOTER_H = 0.1, 0.07, 0.28, 0.75, 0.45
LINE_H = FONT * 1.2 / 72

measure_ax = new_axes(1, 1)[1]
panels = []
for file_name, title in PANELS:
    explain = json.loads((PLAN_DIR / file_name).read_text(encoding="utf-8"))
    nodes = []           # one dict per node: plan node, depth, slot, children
    leaf_count = [0]

    def place(node, depth):
        children = [place(child, depth + 1) for child in node.get("Plans", [])]
        slot = sum(nodes[c]["slot"] for c in children) / len(children) if children else leaf_count[0]
        leaf_count[0] += 0 if children else 1
        nodes.append({"node": node, "depth": depth, "slot": slot, "children": children})
        return len(nodes) - 1

    place(explain["Plan"], 0)
    for entry in nodes:
        node = entry["node"]
        name = node["Node Type"] + (f" {node['Relation Name']}" if "Relation Name" in node else "")
        if text_size(measure_ax, name, FONT)[0] > LINE_MAX:
            name = name.replace(f" {node['Relation Name']}", f"\n{node['Relation Name']}")
        actual = node["Actual Rows"] * node["Actual Loops"]
        estimated = f"est {node['Plan Rows']:,}"
        actual_text = f"actual {actual:,}"
        stats = f"{estimated} | {actual_text}"
        if text_size(measure_ax, stats, FONT)[0] > LINE_MAX:
            stats = f"{estimated}\n{actual_text}"
        entry["text"] = f"{name}\n{stats}"
        entry["size"] = text_size(measure_ax, entry["text"], FONT)
    panels.append((explain, title, nodes, leaf_count[0]))
plt.close(measure_ax.figure)

depth_count = max(entry["depth"] for _, _, nodes, _ in panels for entry in nodes) + 1
level_height = [max(entry["size"][1] + 2 * PAD_Y for _, _, nodes, _ in panels for entry in nodes if entry["depth"] == depth)
                for depth in range(depth_count)]
level_top = [HEADER_H + sum(level_height[:depth]) + LEVEL_GAP * depth for depth in range(depth_count)]
HEIGHT = HEADER_H + sum(level_height) + LEVEL_GAP * (depth_count - 1) + FOOTER_H

fig, ax = new_axes(2 * PANEL_W, HEIGHT)
for panel, (explain, title, nodes, leaf_count) in enumerate(panels):
    left = panel * PANEL_W
    slot_w = (PANEL_W - 0.2) / leaf_count
    top_join = next(entry for entry in sorted(nodes, key=lambda entry: entry["depth"]) if entry["node"]["Node Type"] in JOINS)
    for entry in nodes:
        entry["x"] = left + 0.1 + (entry["slot"] + 0.5) * slot_w
        entry["top"] = level_top[entry["depth"]]
        entry["height"] = entry["size"][1] + 2 * PAD_Y
    for entry in nodes:
        for child in entry["children"]:
            ax.plot([entry["x"], nodes[child]["x"]], [HEIGHT - entry["top"] - entry["height"], HEIGHT - nodes[child]["top"]],
                    color=INK, lw=1.3, zorder=1)
    for entry in nodes:
        is_top_join = entry is top_join
        box(ax, entry["x"], HEIGHT - entry["top"] - entry["height"] / 2, entry["size"][0] + 2 * PAD_X, entry["height"],
            entry["text"], edge=BAD if is_top_join else CLASSIC, fill=BAD_TINT if is_top_join else CLASSIC_TINT,
            fontsize=FONT, lw=2.2 if is_top_join else 1.3)

    join = top_join["node"]
    ratio = join["Actual Rows"] * join["Actual Loops"] / join["Plan Rows"]
    label(ax, left + PANEL_W / 2, HEIGHT - 0.2, title, fontsize=14, weight="bold")
    label(ax, left + PANEL_W / 2, HEIGHT - 0.55, f"execution time {explain['Execution Time']:,.0f} ms", fontsize=13)
    label(ax, left + PANEL_W / 2, 0.2, f"top join ({join['Node Type']}): actual rows = {ratio:,.0f} x estimate",
          fontsize=FONT, color=BAD)

ax.plot([PANEL_W, PANEL_W], [0.05, HEIGHT - 0.05], color=MUTED, lw=1.0)
save_diagram(fig, "F11_explain_analyze")
