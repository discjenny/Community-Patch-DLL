import json
import re
import sys
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from tkinter import font as tkfont
from pathlib import Path
import xml.etree.ElementTree as ET

APP_TITLE = "Smart AI Handicap Editor"
SMART_HANDICAP_TYPE = "HANDICAP_AI_SMART_ONLY"
DIFFICULTY_ORDER = [
    "HANDICAP_SETTLER",
    "HANDICAP_CHIEFTAIN",
    "HANDICAP_WARLORD",
    "HANDICAP_PRINCE",
    "HANDICAP_KING",
    "HANDICAP_EMPEROR",
    "HANDICAP_IMMORTAL",
    "HANDICAP_DEITY",
]
DIFFICULTY_LABELS = {
    "HANDICAP_SETTLER": "Settler",
    "HANDICAP_CHIEFTAIN": "Chieftain",
    "HANDICAP_WARLORD": "Warlord",
    "HANDICAP_PRINCE": "Prince",
    "HANDICAP_KING": "King",
    "HANDICAP_EMPEROR": "Emperor",
    "HANDICAP_IMMORTAL": "Immortal",
    "HANDICAP_DEITY": "Deity",
}

SKIP_TAGS = {
    "Type",
    "Description",
    "Help",
    "PortraitIndex",
    "IconAtlas",
    "ID",
}


def load_data_files() -> tuple[dict, dict]:
    if getattr(sys, "frozen", False):
        base_dir = Path(sys._MEIPASS)  # type: ignore[attr-defined]
    else:
        base_dir = Path(__file__).resolve().parent
    data_dir = base_dir / "data"
    defaults_path = data_dir / "handicap_defaults.json"
    desc_path = data_dir / "knob_descriptions.json"

    defaults = json.loads(defaults_path.read_text(encoding="utf-8")) if defaults_path.exists() else {}
    descriptions = json.loads(desc_path.read_text(encoding="utf-8")) if desc_path.exists() else {}
    return defaults, descriptions


def resolve_modpack_dir(selected: Path) -> tuple[Path, Path] | None:
    # Expect the ZMP_MODSPACK folder; find the modpack inside it.
    modpack = selected / "Mods" / "(1) Community Patch (v 148)"
    modpack_file = modpack / "Database Changes" / "Difficulty" / "CoreDifficultyChanges.xml"
    if modpack_file.exists():
        return selected, modpack

    return None


def choose_modpack_dir(root: tk.Tk) -> tuple[Path, Path] | None:
    while True:
        selected = filedialog.askdirectory(title="Select ZMP_MODSPACK folder")
        if not selected:
            return None
        resolved = resolve_modpack_dir(Path(selected))
        if resolved:
            return resolved
        messagebox.showerror(
            "Invalid folder",
            "Could not find Mods/(1) Community Patch (v 148)/Database Changes/Difficulty/CoreDifficultyChanges.xml.\n"
            "Please select the ZMP_MODSPACK folder.",
        )


def parse_ai_row(xml_text: str) -> tuple[list[str], dict[str, int | str]]:
    m = re.search(
        r"<Row>\s*<Type>" + re.escape(SMART_HANDICAP_TYPE) + r"</Type>.*?</Row>",
        xml_text,
        flags=re.S,
    )
    if not m:
        raise ValueError(f"{SMART_HANDICAP_TYPE} row not found.")

    row_text = m.group(0)
    # Parse with ElementTree to preserve tag order
    row_elem = ET.fromstring(row_text)

    order: list[str] = []
    values: dict[str, int | str] = {}
    for child in list(row_elem):
        tag = child.tag
        if tag in SKIP_TAGS:
            continue
        order.append(tag)
        raw = (child.text or "").strip()
        if raw == "":
            values[tag] = ""
        else:
            try:
                values[tag] = int(raw)
            except ValueError:
                values[tag] = raw

    return order, values


def closest_difficulty(tag: str, value: int, defaults: dict) -> tuple[str, int | None]:
    prince_idx = DIFFICULTY_ORDER.index("HANDICAP_PRINCE")
    best_type = None
    best_diff = None
    best_distance_to_prince = None

    for idx, diff_type in enumerate(DIFFICULTY_ORDER):
        diff_vals = defaults.get(diff_type, {})
        diff_val = diff_vals.get(tag)
        if not isinstance(diff_val, int):
            continue
        diff = abs(value - diff_val)
        dist_to_prince = abs(idx - prince_idx)
        if best_diff is None or diff < best_diff:
            best_type = diff_type
            best_diff = diff
            best_distance_to_prince = dist_to_prince
        elif diff == best_diff:
            if best_distance_to_prince is None or dist_to_prince < best_distance_to_prince:
                best_type = diff_type
                best_distance_to_prince = dist_to_prince
            elif dist_to_prince == best_distance_to_prince and idx < DIFFICULTY_ORDER.index(best_type):
                best_type = diff_type

    if best_type is None:
        return "N/A", None

    return DIFFICULTY_LABELS.get(best_type, best_type), defaults[best_type][tag]


def update_core_difficulty_file(xml_path: Path, values: dict[str, int]) -> None:
    text = xml_path.read_text(encoding="utf-8")
    m = re.search(
        r"<Row>\s*<Type>" + re.escape(SMART_HANDICAP_TYPE) + r"</Type>.*?</Row>",
        text,
        flags=re.S,
    )
    if not m:
        raise ValueError(f"{SMART_HANDICAP_TYPE} row not found in {xml_path}.")

    row_text = m.group(0)
    new_row = row_text
    missing = []
    for tag, value in values.items():
        pattern = rf"(<{re.escape(tag)}>)(.*?)(</{re.escape(tag)}>)"
        if not re.search(pattern, new_row, flags=re.S):
            missing.append(tag)
            continue
        replacement = r"\g<1>" + str(value) + r"\g<3>"
        new_row = re.sub(pattern, replacement, new_row, count=1, flags=re.S)

    if missing:
        raise ValueError(f"Missing tags in {SMART_HANDICAP_TYPE}: {', '.join(missing)}")

    new_text = text[: m.start()] + new_row + text[m.end() :]
    xml_path.write_text(new_text, encoding="utf-8")


def build_ui(root: tk.Tk, zmp_dir: Path, modpack_dir: Path) -> None:
    defaults, descriptions = load_data_files()

    xml_path = modpack_dir / "Database Changes" / "Difficulty" / "CoreDifficultyChanges.xml"
    xml_text = xml_path.read_text(encoding="utf-8")
    order, values = parse_ai_row(xml_text)

    root.title(APP_TITLE)
    root.geometry("1024x720")

    top_frame = ttk.Frame(root)
    top_frame.pack(fill="x", padx=10, pady=8)
    ttk.Label(top_frame, text="ZMP_MODSPACK:").grid(row=0, column=0, sticky="w")
    ttk.Label(top_frame, text=str(zmp_dir)).grid(row=0, column=1, sticky="w", padx=(6, 0))
    ttk.Label(top_frame, text="Modpack:").grid(row=1, column=0, sticky="w", pady=(4, 0))
    ttk.Label(top_frame, text=str(modpack_dir)).grid(row=1, column=1, sticky="w", padx=(6, 0), pady=(4, 0))

    filter_frame = ttk.Frame(root)
    filter_frame.pack(fill="x", padx=10, pady=(0, 6))
    ttk.Label(filter_frame, text="Filter:").pack(side="left")
    filter_var = tk.StringVar()
    filter_entry = ttk.Entry(filter_frame, textvariable=filter_var, width=40)
    filter_entry.pack(side="left", padx=6)
    filter_entry.focus_set()

    canvas = tk.Canvas(root)
    scrollbar = ttk.Scrollbar(root, orient="vertical", command=canvas.yview)
    scroll_frame = ttk.Frame(canvas)

    scroll_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all")),
    )

    canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    vars_by_tag: dict[str, tk.StringVar] = {}
    initial_values: dict[str, str] = {tag: str(values.get(tag, "")) for tag in order}
    item_entries: list[tuple[str, ttk.Frame, ttk.Separator, str]] = []

    bold_font = tkfont.nametofont("TkDefaultFont").copy()
    bold_font.configure(weight="bold")

    def make_closest_text(tag: str, raw_value: str) -> str:
        try:
            val = int(raw_value)
        except ValueError:
            return "Closest: N/A"
        label, diff_val = closest_difficulty(tag, val, defaults)
        if diff_val is None:
            return "Closest: N/A"
        return f"Closest to {label} ({diff_val})"

    for tag in order:
        value = values.get(tag, "")
        desc = descriptions.get(tag, "No description available.")

        frame = ttk.Frame(scroll_frame, padding=(10, 8))
        frame.pack(fill="x", expand=True)

        header = ttk.Frame(frame)
        header.pack(fill="x")

        name_label = ttk.Label(header, text=tag, font=bold_font)
        name_label.pack(side="left")

        ttk.Label(header, text=" - ").pack(side="left")

        closest_label = ttk.Label(header, text=make_closest_text(tag, str(value)))
        closest_label.pack(side="left")

        var = tk.StringVar(value=str(value))
        vars_by_tag[tag] = var

        desc_label = ttk.Label(frame, text=desc, wraplength=850, justify="left")
        desc_label.pack(fill="x", pady=(4, 0))

        input_row = ttk.Frame(frame)
        input_row.pack(fill="x", pady=(6, 0))

        spin = tk.Spinbox(
            input_row,
            from_=-100000,
            to=100000,
            increment=1,
            textvariable=var,
            width=10,
        )
        spin.pack(side="left")

        def make_reset(t=tag, v=var):
            v.set(initial_values[t])

        reset_btn = ttk.Button(input_row, text="Reset", command=make_reset)
        reset_btn.pack(side="left", padx=8)

        def on_var_change(*_args, t=tag, v=var, lbl=closest_label):
            lbl.config(text=make_closest_text(t, v.get()))

        var.trace_add("write", on_var_change)

        separator = ttk.Separator(scroll_frame, orient="horizontal")
        separator.pack(fill="x", padx=10, pady=(2, 2))

        item_entries.append((tag, frame, separator, desc))

    def on_submit() -> None:
        new_values: dict[str, int] = {}
        invalid = []
        for tag, var in vars_by_tag.items():
            try:
                new_values[tag] = int(var.get())
            except ValueError:
                invalid.append(tag)
        if invalid:
            messagebox.showerror(
                "Invalid values",
                "These fields are not valid integers:\n" + ", ".join(invalid),
            )
            return

        try:
            update_core_difficulty_file(xml_path, new_values)
        except Exception as exc:
            messagebox.showerror("Update failed", str(exc))
            return

        messagebox.showinfo("Update complete", "Modpack values updated.")

    bottom = ttk.Frame(root)
    bottom.pack(fill="x", padx=10, pady=10)
    submit_btn = ttk.Button(bottom, text="Submit", command=on_submit)
    submit_btn.pack(side="right")

    def matches_filter(query: str, tag: str, desc: str) -> bool:
        q = query.strip().lower()
        if not q:
            return True
        text = f"{tag} {desc}".lower()
        return all(token in text for token in q.split())

    def apply_filter(*_args) -> None:
        query = filter_var.get()
        for tag, frame, sep, desc in item_entries:
            if matches_filter(query, tag, desc):
                if not frame.winfo_ismapped():
                    frame.pack(fill="x", expand=True)
                    sep.pack(fill="x", padx=10, pady=(2, 2))
            else:
                if frame.winfo_ismapped():
                    frame.pack_forget()
                    sep.pack_forget()

    filter_var.trace_add("write", apply_filter)


def main() -> None:
    root = tk.Tk()
    root.withdraw()
    resolved = choose_modpack_dir(root)
    if not resolved:
        return
    zmp_dir, modpack_dir = resolved

    root.deiconify()
    build_ui(root, zmp_dir, modpack_dir)
    root.mainloop()


if __name__ == "__main__":
    main()
