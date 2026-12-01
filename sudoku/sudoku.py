import tkinter as tk
from tkinter import scrolledtext
from game import SudokuRunner


SAMPLE_CUSTOM_BOARD = [
    [7, 9, 0, 0, 1, 3, 6, 0, 0],
    [4, 0, 0, 0, 7, 0, 3, 0, 0],
    [1, 0, 0, 2, 4, 0, 9, 7, 5],
    [5, 0, 0, 6, 0, 0, 2, 0, 7],
    [0, 7, 0, 0, 0, 1, 8, 0, 0],
    [8, 0, 6, 9, 2, 0, 5, 0, 0],
    [6, 0, 1, 0, 0, 2, 0, 5, 3],
    [3, 0, 0, 0, 0, 0, 4, 0, 9],
    [0, 2, 4, 0, 3, 5, 0, 0, 0],
]

THEMES = {
    "light": {
        "bg_window": "#F6F7F9", "bg_card": "#FFFFFF", "border": "#E4E7EC", "divider": "#D0D5DD",
        "text_primary": "#101828", "text_secondary": "#475467", "text_muted": "#667085",
        "accent": "#3B5BDB", "accent_hover": "#364FC7", "accent_soft": "#EEF2FF",
        "pill_track": "#EEF1F5", "pill_active_bg": "#FFFFFF", "pill_active_fg": "#101828", "pill_inactive_fg": "#667085",
        "btn_sec_bg": "#EEF1F5", "btn_sec_fg": "#101828", "btn_sec_active": "#E2E8F0",
        "grid_thin": "#D0D5DD", "grid_thick": "#1D2939",
        "cell_given_bg": "#F2F4F7", "cell_given_fg": "#101828", "cell_open_bg": "#FFFFFF",
        "cell_crosshair_bg": "#F8FAFC", "cell_same_num_bg": "#E0E7FF", "cell_selected_bg": "#EEF2FF",
        "cell_user_fg": "#1D4ED8", "cell_domain_fg": "#667085",
        "arc_head_bg": "#FEF3C7", "arc_tail_bg": "#E0F2FE",
        "ac3_assign_bg": "#DCFCE7", "ac3_assign_fg": "#15803D",
        "bts_assign_bg": "#EDE9FE", "bts_assign_fg": "#6D28D9",
        "backtrack_bg": "#FFE4E6", "conflict_bg": "#FECDD3", "conflict_fg": "#BE123C",
        "removed_chip_bg": "#FECDD3", "removed_chip_fg": "#BE123C", "arrow_color": "#D97706",
        "badge_Ready": ("#F2F4F7", "#344054"), "badge_AC-3": ("#FEF3C7", "#B45309"),
        "badge_Placed": ("#DCFCE7", "#15803D"), "badge_Guess": ("#EDE9FE", "#6D28D9"),
        "badge_Backtrack": ("#FFE4E6", "#BE123C"), "badge_Dead End": ("#FECDD3", "#9F1239"),
        "badge_No Solution": ("#FEE2E2", "#991B1B"),
        "banner_success": ("#ECFDF5", "#065F46", "#A7F3D0"),
        "banner_warning": ("#FFFBEB", "#92400E", "#FDE68A"),
        "banner_error": ("#FFF1F2", "#9F1239", "#FECDD3"),
    },
    "dark": {
        "bg_window": "#0F172A", "bg_card": "#1E293B", "border": "#334155", "divider": "#334155",
        "text_primary": "#F8FAFC", "text_secondary": "#CBD5E1", "text_muted": "#94A3B8",
        "accent": "#6366F1", "accent_hover": "#4F46E5", "accent_soft": "#312E81",
        "pill_track": "#0F172A", "pill_active_bg": "#334155", "pill_active_fg": "#F8FAFC", "pill_inactive_fg": "#94A3B8",
        "btn_sec_bg": "#334155", "btn_sec_fg": "#F8FAFC", "btn_sec_active": "#475569",
        "grid_thin": "#334155", "grid_thick": "#94A3B8",
        "cell_given_bg": "#172033", "cell_given_fg": "#F8FAFC", "cell_open_bg": "#1E293B",
        "cell_crosshair_bg": "#243146", "cell_same_num_bg": "#312E81", "cell_selected_bg": "#2E3A59",
        "cell_user_fg": "#93C5FD", "cell_domain_fg": "#94A3B8",
        "arc_head_bg": "#78350F", "arc_tail_bg": "#0C4A6E",
        "ac3_assign_bg": "#14532D", "ac3_assign_fg": "#86EFAC",
        "bts_assign_bg": "#4C1D95", "bts_assign_fg": "#DDD6FE",
        "backtrack_bg": "#881337", "conflict_bg": "#7F1D1D", "conflict_fg": "#FCA5A5",
        "removed_chip_bg": "#991B1B", "removed_chip_fg": "#FECACA", "arrow_color": "#FBBF24",
        "badge_Ready": ("#334155", "#E2E8F0"), "badge_AC-3": ("#78350F", "#FDE68A"),
        "badge_Placed": ("#14532D", "#86EFAC"), "badge_Guess": ("#4C1D95", "#DDD6FE"),
        "badge_Backtrack": ("#881337", "#FECDD3"), "badge_Dead End": ("#7F1D1D", "#FECACA"),
        "badge_No Solution": ("#991B1B", "#FEE2E2"),
        "banner_success": ("#064E3B", "#A7F3D0", "#065F46"),
        "banner_warning": ("#78350F", "#FDE68A", "#92400E"),
        "banner_error": ("#7F1D1D", "#FECACA", "#991B1B"),
    },
}


def cell_label(coord):
    return f"R{coord[0] + 1}C{coord[1] + 1}"


def domain_label(values):
    return "{" + ", ".join(str(v) for v in sorted(values)) + "}" if values else "∅"


def format_status(status):
    level, code, data = status
    if not code:
        return level, ""
    if code == "fix_conflicts":
        return level, f"Fix the {data} duplicate conflict(s) highlighted in red first."
    if code == "conflicts":
        return level, f"{data} duplicate conflict(s) highlighted in red."
    if code == "duplicate":
        r, c, val = data
        return level, f"Duplicate {val} at {cell_label((r, c))} — conflicts highlighted in red."
    if code == "unsolvable_board":
        return level, "No solution exists for this board."
    if code == "unsolvable_start":
        return level, "No solution exists for this starting board."
    if code == "unsolvable_vis":
        return level, "No solution exists for this board — step through to see every branch fail."
    if code == "dead_end_board":
        return level, f"Dead end: no solution possible from this board ({data:.2f} ms)."
    if code == "dead_end_move":
        r, c, ms = data
        return level, f"Dead end at {cell_label((r, c))} — no solution possible from here ({ms:.2f} ms)."
    if code == "on_track_board":
        return level, f"Still on track — solution exists ({data:.2f} ms)."
    if code == "on_track_move":
        r, c, ms = data
        return level, f"Good move — still on track ({ms:.2f} ms)"
    if code == "completed":
        return level, "Puzzle completed!"
    if code == "completed_great":
        return level, "Puzzle completed — great job!"
    return level, ""


def describe_step(player, granularity):
    """Convert the current TracePlayer step into visual highlights and text."""
    step = player.current_step
    if step is None:
        return {
            "badge": "Ready",
            "summary": "Press Play (Space) or Next (→) to start.",
            "domain": "",
            "highlights": {},
            "head": None,
            "tail": None,
            "removed": None,
        }

    kind = step[0]
    is_unsolvable_end = (not player.solved) and (not player.has_next(granularity))

    if kind == "AC3_check":
        _, head, tail, removed = step
        after = player.state.domains[head[0]][head[1]]
        tail_dom = player.state.domains[tail[0]][tail[1]]
        if removed is not None:
            before = after | {removed}
            summary = f"{cell_label(head)}: ruled out {removed} (peer {cell_label(tail)})"
            dom = f"{domain_label(before)}  →  {domain_label(after)}"
        else:
            summary = f"{cell_label(head)} ← {cell_label(tail)}: no conflict"
            dom = f"{domain_label(after)}  (peer {domain_label(tail_dom)})"
        return {
            "badge": "AC-3", "summary": summary, "domain": dom,
            "highlights": {head: "arc_head", tail: "arc_tail"},
            "head": head, "tail": tail, "removed": removed,
        }

    if kind == "AC3_assign":
        _, cell, val = step
        return {
            "badge": "Placed", "summary": f"{cell_label(cell)} = {val}  (only option left)",
            "domain": f"{{{val}}}", "highlights": {cell: "ac3_assign"},
            "head": cell, "tail": None, "removed": None,
        }

    if kind == "AC3_dead_end":
        _, head, tail = step
        badge = "No Solution" if is_unsolvable_end else "Dead End"
        summary = (
            f"No solution exists — {cell_label(head)} has no valid digits left."
            if is_unsolvable_end
            else f"{cell_label(head)}: no options left (blocked by {cell_label(tail)})"
        )
        return {
            "badge": badge, "summary": summary, "domain": "∅",
            "highlights": {head: "dead_end", tail: "arc_tail"},
            "head": head, "tail": tail, "removed": None,
        }

    if kind == "assign":
        _, cell, val = step
        return {
            "badge": "Guess", "summary": f"{cell_label(cell)} = {val}  (trying branch)",
            "domain": f"{{{val}}}", "highlights": {cell: "bts_assign"},
            "head": cell, "tail": None, "removed": None,
        }

    if kind == "backtrack":
        _, cell, val = step
        if is_unsolvable_end:
            return {
                "badge": "No Solution",
                "summary": "No solution exists — every branch ended in a dead end.",
                "domain": "", "highlights": {cell: "dead_end"},
                "head": cell, "tail": None, "removed": None,
            }
        return {
            "badge": "Backtrack",
            "summary": f"{cell_label(cell)} ≠ {val}  (reverted dead-end branch)",
            "domain": "", "highlights": {cell: "backtrack"},
            "head": cell, "tail": None, "removed": None,
        }

    return {
        "badge": kind, "summary": str(step), "domain": "",
        "highlights": {}, "head": None, "tail": None, "removed": None,
    }


def format_trace_log(player):
    lines = []
    depth = 0
    for idx, step in enumerate(player.steps, start=1):
        kind = step[0]
        indent = "  " * depth
        if kind == "AC3_check" and step[3] is not None:
            lines.append(f"{idx:04d} | {indent}AC-3 Revise   {cell_label(step[1])} <- {cell_label(step[2])} : removed {step[3]}")
        elif kind == "AC3_assign":
            lines.append(f"{idx:04d} | {indent}AC-3 Placed   {cell_label(step[1])} = {step[2]}")
        elif kind == "AC3_dead_end":
            lines.append(f"{idx:04d} | {indent}AC-3 DeadEnd  {cell_label(step[1])} blocked by {cell_label(step[2])}")
        elif kind == "assign":
            lines.append(f"{idx:04d} | {indent}BTS Guess     {cell_label(step[1])} = {step[2]}")
            depth += 1
        elif kind == "backtrack":
            depth = max(0, depth - 1)
            lines.append(f"{idx:04d} | {'  ' * depth}BTS Backtrack {cell_label(step[1])} != {step[2]}")

    if not player.solved:
        lines.append("---- | RESULT: Unsolvable board — no valid assignment exists.")
    return "\n".join(lines) if lines else "No reductions or search branches occurred."


class PillSelector(tk.Frame):
    def __init__(self, parent, options, initial_value, on_change, theme, padx=11, pady=4, font_size=9):
        super().__init__(parent, bg=theme["pill_track"], padx=3, pady=3)
        self.value = initial_value
        self.on_change = on_change
        self.theme = theme
        self.pills = {}

        for val, text in options:
            lbl = tk.Label(self, text=text, font=("Segoe UI", font_size, "bold"), padx=padx, pady=pady, cursor="hand2")
            lbl.pack(side="left", padx=1)
            lbl.bind("<Button-1>", lambda _e, v=val: self._choose(v))
            self.pills[val] = lbl

        self.apply_theme(theme)

    def apply_theme(self, theme):
        self.theme = theme
        self.configure(bg=theme["pill_track"])
        for val, lbl in self.pills.items():
            active = val == self.value
            lbl.configure(
                bg=theme["pill_active_bg"] if active else theme["pill_track"],
                fg=theme["pill_active_fg"] if active else theme["pill_inactive_fg"],
            )

    def _choose(self, value):
        if value != self.value:
            self.value = value
            self.apply_theme(self.theme)
            self.on_change(value)


class SudokuCanvas(tk.Canvas):
    def __init__(self, parent, theme):
        super().__init__(
            parent, width=540, height=540,
            bg=theme["cell_open_bg"], highlightthickness=2, highlightbackground=theme["grid_thick"],
        )
        self.theme = theme
        self.board_px = 540
        self.cell_px = 60
        self.selected_cell = (0, 0)
        self._last_args = None
        self.bind("<Button-1>", self._on_click)

    def resize_board(self, target_px):
        snapped = (max(450, min(765, int(target_px))) // 9) * 9
        if snapped != self.board_px:
            self.board_px = snapped
            self.cell_px = snapped // 9
            self.configure(width=snapped, height=snapped)
            if self._last_args:
                self.render(*self._last_args)

    def move_selection(self, dr, dc):
        r, c = self.selected_cell
        self.selected_cell = ((r + dr) % 9, (c + dc) % 9)
        if self._last_args:
            self.render(*self._last_args)

    def _on_click(self, event):
        if self._last_args and not self._last_args[5]:
            return
        self.selected_cell = (min(8, max(0, event.y // self.cell_px)), min(8, max(0, event.x // self.cell_px)))
        if self._last_args:
            self.render(*self._last_args)

    def render(self, state, initial_board, conflict_cells, step_info=None, show_candidates=False, allow_cursor=True, theme=None):
        if theme is not None:
            self.theme = theme
        self._last_args = (state, initial_board, conflict_cells, step_info, show_candidates, allow_cursor, self.theme)
        t = self.theme
        self.configure(bg=t["cell_open_bg"], highlightbackground=t["grid_thick"])
        self.delete("all")

        cs = self.cell_px
        highlights = step_info["highlights"] if step_info else {}
        removed_val = step_info["removed"] if step_info else None
        arc_head = step_info["head"] if step_info else None
        arc_tail = step_info["tail"] if step_info else None

        sel_r, sel_c = self.selected_cell if allow_cursor else (-1, -1)
        sel_digit = state.board[sel_r][sel_c] if sel_r >= 0 else 0
        digit_font = max(16, int(cs * 0.36))
        cand_font = max(7, int(cs * 0.14))

        for r in range(9):
            for c in range(9):
                x0, y0 = c * cs, r * cs
                x1, y1 = x0 + cs, y0 + cs
                val = state.board[r][c]
                is_given = initial_board[r][c] != 0
                role = highlights.get((r, c))

                in_crosshair = sel_r >= 0 and (r == sel_r or c == sel_c or (r // 3 == sel_r // 3 and c // 3 == sel_c // 3))
                same_num = sel_r >= 0 and sel_digit != 0 and val == sel_digit

                bg = t["cell_open_bg"]
                if (r, c) in conflict_cells:
                    bg = t["conflict_bg"]
                elif role in ("dead_end", "backtrack"):
                    bg = t["backtrack_bg"]
                elif role == "arc_head":
                    bg = t["arc_head_bg"]
                elif role == "arc_tail":
                    bg = t["arc_tail_bg"]
                elif role == "ac3_assign":
                    bg = t["ac3_assign_bg"]
                elif role == "bts_assign":
                    bg = t["bts_assign_bg"]
                elif (r, c) == (sel_r, sel_c):
                    bg = t["cell_selected_bg"]
                elif same_num:
                    bg = t["cell_same_num_bg"]
                elif is_given:
                    bg = t["cell_given_bg"]
                elif in_crosshair:
                    bg = t["cell_crosshair_bg"]

                self.create_rectangle(x0, y0, x1, y1, fill=bg, outline="")

                if val != 0:
                    fg = (
                        t["conflict_fg"] if (r, c) in conflict_cells
                        else t["cell_given_fg"] if is_given
                        else t["ac3_assign_fg"] if role == "ac3_assign"
                        else t["bts_assign_fg"] if role == "bts_assign"
                        else t["cell_user_fg"]
                    )
                    self.create_text((x0 + x1) / 2, (y0 + y1) / 2, text=str(val), fill=fg,
                                     font=("Segoe UI", digit_font, "bold" if is_given else "normal"))
                elif show_candidates and not is_given:
                    domain = state.domains[r][c]
                    sub = cs / 3
                    for d in range(1, 10):
                        just_removed = (r, c) == arc_head and removed_val == d
                        if d not in domain and not just_removed:
                            continue
                        dr, dc = divmod(d - 1, 3)
                        dx, dy = x0 + dc * sub + sub / 2, y0 + dr * sub + sub / 2
                        if just_removed:
                            self.create_rectangle(x0 + dc * sub + 2, y0 + dr * sub + 2,
                                                  x0 + (dc + 1) * sub - 2, y0 + (dr + 1) * sub - 2,
                                                  fill=t["removed_chip_bg"], outline="")
                            self.create_text(dx, dy, text=str(d), fill=t["removed_chip_fg"], font=("Segoe UI", cand_font, "bold"))
                        else:
                            self.create_text(dx, dy, text=str(d), fill=t["cell_domain_fg"], font=("Segoe UI", cand_font))

        for i in range(1, 9):
            pos, is_box = i * cs, i % 3 == 0
            w, color = (2.5, t["grid_thick"]) if is_box else (1, t["grid_thin"])
            self.create_line(pos, 0, pos, self.board_px, width=w, fill=color)
            self.create_line(0, pos, self.board_px, pos, width=w, fill=color)

        if sel_r >= 0:
            sx0, sy0 = sel_c * cs + 2, sel_r * cs + 2
            self.create_rectangle(sx0, sy0, sx0 + cs - 4, sy0 + cs - 4, outline=t["accent"], width=2.5)

        if arc_head and arc_tail:
            hr, hc = arc_head
            tr, tc = arc_tail
            self.create_line(tc * cs + cs / 2, tr * cs + cs / 2, hc * cs + cs / 2, hr * cs + cs / 2,
                             fill=t["arrow_color"], width=2.2, arrow=tk.LAST, arrowshape=(9, 11, 4), dash=(4, 3))


class SudokuApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Sudoku CSP")
        self.minsize(960, 680)

        self.runner = SudokuRunner()
        self.theme_name = "light"
        self.is_playing = False
        self.is_fullscreen = False
        self._after_id = None

        self.granularity_var = tk.StringVar(value="assignments")
        self.show_candidates_var = tk.BooleanVar(value=False)
        self.warn_dead_ends_var = tk.BooleanVar(value=True)
        self.speed_ms_var = tk.IntVar(value=420)

        self._cards, self._sec_buttons, self._pri_buttons, self._numpad_btns = [], [], [], []
        self._build_layout()
        self._apply_theme()
        self._bind_shortcuts()

        self.update_idletasks()
        w, h = 1020, 720
        self.geometry(f"{w}x{h}+{max(0, (self.winfo_screenwidth() - w) // 2)}+{max(0, (self.winfo_screenheight() - h) // 2)}")

        self.runner.start_random("easy", "visualize")
        self.canvas.selected_cell = self.runner.first_editable()
        self._sync_ui()

    @property
    def t(self):
        return THEMES[self.theme_name]

    def _bind_shortcuts(self):
        self.bind_all("<F11>", self._toggle_fullscreen)
        self.bind_all("<Escape>", self._exit_fullscreen)
        self.bind_all("<space>", self._on_space)
        self.bind_all("<Left>", lambda e: self._on_arrow(e, 0, -1))
        self.bind_all("<Right>", lambda e: self._on_arrow(e, 0, 1))
        self.bind_all("<Up>", lambda e: self._on_arrow(e, -1, 0))
        self.bind_all("<Down>", lambda e: self._on_arrow(e, 1, 0))
        self.bind_all("<Control-z>", self._on_undo_key)
        self.bind_all("<Control-Z>", self._on_undo_key)
        self.bind_all("<Key>", self._on_key)
        self.bind("<Configure>", self._on_resize)

    def _is_main_event(self, event):
        return event is None or event.widget.winfo_toplevel() is self

    def _toggle_theme(self):
        self.theme_name = "dark" if self.theme_name == "light" else "light"
        self.theme_btn.configure(text="☀ Light" if self.theme_name == "dark" else "☾ Dark")
        self._apply_theme()
        self._sync_ui()

    def _toggle_fullscreen(self, _e=None):
        self.is_fullscreen = not self.is_fullscreen
        self.attributes("-fullscreen", self.is_fullscreen)
        self.fs_btn.configure(text="Exit Fullscreen" if self.is_fullscreen else "⛶ Fullscreen")
        return "break"

    def _exit_fullscreen(self, _e=None):
        if self.is_fullscreen:
            self.is_fullscreen = False
            self.attributes("-fullscreen", False)
            self.fs_btn.configure(text="⛶ Fullscreen")
            return "break"

    def _on_resize(self, event):
        if event.widget is self:
            self.canvas.resize_board(min(event.height - 245, event.width - 430))

    def _on_space(self, event=None):
        if not self._is_main_event(event):
            return
        if self.runner.stage == "visualizing":
            self._on_toggle_play()
            return "break"
        if self.runner.stage in ("custom_setup", "interactive", "completed"):
            self._enter_digit(*self.canvas.selected_cell, 0)
            return "break"

    def _on_arrow(self, event, dr, dc):
        if not self._is_main_event(event):
            return
        if self.runner.stage == "visualizing":
            if dr == 0 and dc == 1:
                self._on_step_forward()
            elif dr == 0 and dc == -1:
                self._on_step_back()
            return "break"
        if self.runner.stage in ("custom_setup", "interactive", "completed"):
            self.canvas.move_selection(dr, dc)
            return "break"

    def _on_undo_key(self, event=None):
        if self._is_main_event(event) and self.runner.can_undo:
            self._on_undo()
            return "break"

    def _on_key(self, event):
        if not self._is_main_event(event):
            return
        ch = event.char or ""
        if self.runner.stage == "visualizing":
            if ch.lower() == "r":
                self._on_reset_vis()
            return
        if self.runner.stage in ("custom_setup", "interactive", "completed"):
            r, c = self.canvas.selected_cell
            if len(ch) == 1 and ch in "123456789":
                self._enter_digit(r, c, int(ch))
            elif event.keysym in ("BackSpace", "Delete") or ch == "0":
                self._enter_digit(r, c, 0)
            elif ch.lower() == "u" and self.runner.can_undo:
                self._on_undo()

    def _make_card(self, parent, padx=14, pady=12):
        card = tk.Frame(parent, highlightthickness=1, padx=padx, pady=pady)
        self._cards.append(card)
        return card

    def _pri_btn(self, parent, text, cmd):
        btn = tk.Button(parent, text=text, command=cmd, font=("Segoe UI", 9, "bold"), fg="white",
                        activeforeground="white", relief="flat", padx=12, pady=4, takefocus=False, cursor="hand2")
        self._pri_buttons.append(btn)
        return btn

    def _sec_btn(self, parent, text, cmd, font_size=9):
        btn = tk.Button(parent, text=text, command=cmd, font=("Segoe UI", font_size),
                        relief="flat", padx=10, pady=4, takefocus=False, cursor="hand2")
        self._sec_buttons.append(btn)
        return btn

    def _build_layout(self):
        self.shell = tk.Frame(self)
        self.shell.pack(fill="both", expand=True)
        self.container = tk.Frame(self.shell, padx=20, pady=14)
        self.container.place(relx=0.5, rely=0.5, anchor="center")

        # Header: Title | Game Controls | Display Controls
        self.header = tk.Frame(self.container)
        self.header.pack(fill="x", pady=(0, 10))
        self.title_lbl = tk.Label(self.header, text="Sudoku CSP", font=("Segoe UI", 17, "bold"))
        self.title_lbl.pack(side="left")

        self.display_group = tk.Frame(self.header)
        self.display_group.pack(side="right")
        self.theme_btn = self._sec_btn(self.display_group, "☾ Dark", self._toggle_theme)
        self.theme_btn.pack(side="left", padx=(0, 6))
        self.fs_btn = self._sec_btn(self.display_group, "⛶ Fullscreen", self._toggle_fullscreen)
        self.fs_btn.pack(side="left")

        self.header_divider = tk.Frame(self.header, width=1, height=24)
        self.header_divider.pack(side="right", padx=14)

        self.game_group = tk.Frame(self.header)
        self.game_group.pack(side="right")
        self.source_control = PillSelector(
            self.game_group, [("generated", "Random Puzzle"), ("custom", "Custom Board")],
            "generated", self._on_source_changed, self.t,
        )
        self.source_control.pack(side="left", padx=(0, 10))
        self.mode_control = PillSelector(
            self.game_group, [("visualize", "Watch AI Solve"), ("interactive", "Play Yourself")],
            "visualize", self._on_mode_changed, self.t,
        )
        self.mode_control.pack(side="left")

        # Contextual Action Strip
        self.context_bar = self._make_card(self.container, padx=12, pady=8)
        self.context_bar.pack(fill="x", pady=(0, 8))

        self.generated_bar = tk.Frame(self.context_bar)
        self.diff_control = PillSelector(
            self.generated_bar, [("easy", "Easy"), ("intermediate", "Intermediate"), ("hard", "Hard")],
            "easy", self._on_difficulty_changed, self.t,
        )
        self.diff_control.pack(side="left")
        self._pri_btn(self.generated_bar, "New Puzzle", self._on_new_puzzle).pack(side="right")

        self.custom_bar = tk.Frame(self.context_bar)
        self.custom_status_lbl = tk.Label(self.custom_bar, font=("Segoe UI", 9, "bold"))
        self.custom_status_lbl.pack(side="left")
        self.custom_start_btn = self._pri_btn(self.custom_bar, "Start", self._on_custom_action)
        self.custom_start_btn.pack(side="right", padx=(6, 0))
        self.custom_clear_btn = self._sec_btn(self.custom_bar, "Clear", self._on_clear_custom)
        self.custom_clear_btn.pack(side="right", padx=4)
        self.custom_sample_btn = self._sec_btn(self.custom_bar, "Sample", self._on_load_sample)
        self.custom_sample_btn.pack(side="right", padx=4)

        # Alert Banner
        self.banner_frame = tk.Frame(self.container, highlightthickness=1, padx=12, pady=6)
        self.banner_label = tk.Label(self.banner_frame, text="", font=("Segoe UI", 9, "bold"), anchor="w")
        self.banner_label.pack(fill="x")

        # Workspace
        self.workspace = tk.Frame(self.container)
        self.workspace.pack(fill="both", expand=True, pady=(4, 0))

        self.left_col = tk.Frame(self.workspace)
        self.left_col.pack(side="left", padx=(0, 18))
        self.canvas = SudokuCanvas(self.left_col, theme=self.t)
        self.canvas.pack()

        self.numpad_frame = tk.Frame(self.left_col)
        for d in range(1, 10):
            btn = tk.Button(self.numpad_frame, text=str(d), font=("Segoe UI", 11, "bold"), relief="flat",
                            highlightthickness=1, width=3, pady=4, takefocus=False, cursor="hand2",
                            command=lambda val=d: self._enter_digit(*self.canvas.selected_cell, val))
            btn.pack(side="left", padx=2)
            self._numpad_btns.append(btn)
        erase_btn = self._sec_btn(self.numpad_frame, "⌫", lambda: self._enter_digit(*self.canvas.selected_cell, 0), font_size=11)
        erase_btn.configure(width=3)
        erase_btn.pack(side="left", padx=(6, 0))

        # Sidebar
        self.sidebar = tk.Frame(self.workspace, width=350)
        self.sidebar.pack(side="left", fill="both", expand=True)
        self.sidebar.pack_propagate(False)

        # Overview Card
        self.metrics_card = self._make_card(self.sidebar, padx=14, pady=10)
        self.metrics_card.pack(fill="x", pady=(0, 10))
        self.stage_var, self.progress_var, self.timing_var = tk.StringVar(), tk.StringVar(), tk.StringVar()

        self.metrics_top = tk.Frame(self.metrics_card)
        self.metrics_top.pack(fill="x")
        self.stage_lbl = tk.Label(self.metrics_top, textvariable=self.stage_var, font=("Segoe UI", 10, "bold"))
        self.stage_lbl.pack(side="left")
        self.progress_lbl = tk.Label(self.metrics_top, textvariable=self.progress_var, font=("Segoe UI", 9, "bold"))
        self.progress_lbl.pack(side="right")
        self.timing_lbl = tk.Label(self.metrics_card, textvariable=self.timing_var, font=("Segoe UI", 8), anchor="w")
        self.timing_lbl.pack(fill="x", pady=(3, 0))

        # Visualizer Panels
        self.vis_container = tk.Frame(self.sidebar)
        self.play_card = self._make_card(self.vis_container, padx=14, pady=10)
        self.play_card.pack(fill="x", pady=(0, 10))

        self.play_btn_row = tk.Frame(self.play_card)
        self.play_btn_row.pack(fill="x", pady=(0, 8))
        self._sec_btn(self.play_btn_row, "Reset", self._on_reset_vis).pack(side="left", expand=True, fill="x", padx=(0, 3))
        self.back_btn = self._sec_btn(self.play_btn_row, "◀", self._on_step_back, font_size=11)
        self.back_btn.pack(side="left", expand=True, fill="x", padx=2)
        self.play_btn = self._pri_btn(self.play_btn_row, "Play", self._on_toggle_play)
        self.play_btn.pack(side="left", expand=True, fill="x", padx=2)
        self.step_btn = self._sec_btn(self.play_btn_row, "▶", self._on_step_forward, font_size=11)
        self.step_btn.pack(side="left", expand=True, fill="x", padx=(3, 0))

        self.speed_row = tk.Frame(self.play_card)
        self.speed_row.pack(fill="x", pady=(0, 8))
        self.slow_lbl = tk.Label(self.speed_row, text="Slow", font=("Segoe UI", 8))
        self.slow_lbl.pack(side="left")
        self.speed_scale = tk.Scale(self.speed_row, from_=850, to=20, orient="horizontal", variable=self.speed_ms_var,
                                    showvalue=False, highlightthickness=0, sliderlength=16, takefocus=False)
        self.speed_scale.pack(side="left", fill="x", expand=True, padx=6)
        self.fast_lbl = tk.Label(self.speed_row, text="Fast", font=("Segoe UI", 8))
        self.fast_lbl.pack(side="right")

        self.granularity_control = PillSelector(
            self.play_card,
            [("all", "All"), ("reductions", "Reductions"), ("assignments", "Assignments"), ("bts", "BTS")],
            "assignments", self._on_granularity_changed, self.t, padx=7, pady=3, font_size=8,
        )
        self.granularity_control.pack(fill="x", pady=(0, 6))

        self.cand_check = tk.Checkbutton(self.play_card, text="Show candidates (1–9)", variable=self.show_candidates_var,
                                         command=self._sync_ui, font=("Segoe UI", 9), takefocus=False, anchor="w")
        self.cand_check.pack(fill="x")

        self.step_card = self._make_card(self.vis_container, padx=14, pady=10)
        self.step_card.pack(fill="x", pady=(0, 10))
        self.top_step_row = tk.Frame(self.step_card)
        self.top_step_row.pack(fill="x", pady=(0, 4))
        self.step_badge_lbl = tk.Label(self.top_step_row, text="Ready", font=("Segoe UI", 8, "bold"), padx=8, pady=2)
        self.step_badge_lbl.pack(side="left")
        self.trace_btn = tk.Button(self.top_step_row, text="Search Log", font=("Segoe UI", 8, "bold"), relief="flat",
                                   takefocus=False, cursor="hand2", command=self._on_open_trace_window)
        self.trace_btn.pack(side="right")

        self.step_summary_var, self.step_domain_var = tk.StringVar(), tk.StringVar()
        self.step_summary_lbl = tk.Label(self.step_card, textvariable=self.step_summary_var, font=("Segoe UI", 9, "bold"),
                                         anchor="w", wraplength=315, justify="left")
        self.step_summary_lbl.pack(fill="x")
        self.step_domain_lbl = tk.Label(self.step_card, textvariable=self.step_domain_var, font=("Consolas", 9),
                                        anchor="w", wraplength=315, justify="left")
        self.step_domain_lbl.pack(fill="x", pady=(3, 0))

        # Interactive Panel
        self.interactive_card = self._make_card(self.sidebar, padx=14, pady=10)
        self.dead_end_check = tk.Checkbutton(self.interactive_card, text="Warn on dead ends", variable=self.warn_dead_ends_var,
                                             command=self._on_toggle_warnings, font=("Segoe UI", 9, "bold"), takefocus=False, anchor="w")
        self.dead_end_check.pack(fill="x", pady=(0, 8))

        self.inter_btn_row = tk.Frame(self.interactive_card)
        self.inter_btn_row.pack(fill="x")
        self.undo_btn = self._sec_btn(self.inter_btn_row, "Undo", self._on_undo)
        self.undo_btn.pack(side="left", expand=True, fill="x", padx=(0, 4))
        self._sec_btn(self.inter_btn_row, "Reset Board", self._on_reset_interactive).pack(side="left", expand=True, fill="x", padx=(4, 0))

        # Legend Card
        self.legend_card = self._make_card(self.sidebar, padx=12, pady=8)
        self._legend_items = []
        specs = [("cell_given_bg", "Given"), ("arc_head_bg", "Target (Xi)"), ("arc_tail_bg", "Peer (Xj)"),
                 ("ac3_assign_bg", "AC-3 Placed"), ("bts_assign_bg", "Guess"), ("backtrack_bg", "Dead End")]
        for idx, (key, text) in enumerate(specs):
            r, c = divmod(idx, 3)
            cell = tk.Frame(self.legend_card)
            cell.grid(row=r, column=c, sticky="w", padx=4, pady=2)
            swatch = tk.Label(cell, width=2, highlightthickness=1)
            swatch.pack(side="left", padx=(0, 5))
            lbl = tk.Label(cell, text=text, font=("Segoe UI", 8))
            lbl.pack(side="left")
            self._legend_items.append((cell, swatch, lbl, key))

    def _apply_theme(self):
        t = self.t
        self.configure(bg=t["bg_window"])
        for f in (self.shell, self.container, self.header, self.display_group, self.game_group,
                  self.workspace, self.left_col, self.numpad_frame, self.sidebar, self.vis_container):
            f.configure(bg=t["bg_window"])

        self.title_lbl.configure(bg=t["bg_window"], fg=t["text_primary"])
        self.header_divider.configure(bg=t["divider"])
        for card in self._cards:
            card.configure(bg=t["bg_card"], highlightbackground=t["border"])
        for inner in (self.generated_bar, self.custom_bar, self.metrics_top, self.play_btn_row,
                      self.speed_row, self.top_step_row, self.inter_btn_row):
            inner.configure(bg=t["bg_card"])

        for btn in self._pri_buttons:
            btn.configure(bg=t["accent"], activebackground=t["accent_hover"])
        for btn in self._sec_buttons:
            btn.configure(bg=t["btn_sec_bg"], fg=t["btn_sec_fg"], activebackground=t["btn_sec_active"])
        for btn in self._numpad_btns:
            btn.configure(bg=t["bg_card"], fg=t["cell_user_fg"], activebackground=t["accent_soft"], highlightbackground=t["border"])

        self.custom_status_lbl.configure(bg=t["bg_card"], fg=t["text_secondary"])
        self.stage_lbl.configure(bg=t["bg_card"], fg=t["text_primary"])
        self.progress_lbl.configure(bg=t["bg_card"], fg=t["accent"])
        self.timing_lbl.configure(bg=t["bg_card"], fg=t["text_muted"])
        self.slow_lbl.configure(bg=t["bg_card"], fg=t["text_muted"])
        self.fast_lbl.configure(bg=t["bg_card"], fg=t["text_muted"])
        self.speed_scale.configure(bg=t["bg_card"], troughcolor=t["pill_track"])

        for chk in (self.cand_check, self.dead_end_check):
            chk.configure(bg=t["bg_card"], fg=t["text_primary"], selectcolor=t["bg_card"],
                          activebackground=t["bg_card"], activeforeground=t["text_primary"])

        self.trace_btn.configure(bg=t["bg_card"], fg=t["accent"], activebackground=t["accent_soft"])
        self.step_summary_lbl.configure(bg=t["bg_card"], fg=t["text_primary"])
        self.step_domain_lbl.configure(bg=t["bg_card"], fg=t["text_secondary"])

        for cell, swatch, lbl, key in self._legend_items:
            cell.configure(bg=t["bg_card"])
            swatch.configure(bg=t[key], highlightbackground=t["grid_thin"])
            lbl.configure(bg=t["bg_card"], fg=t["text_secondary"])

        for pill in (self.source_control, self.mode_control, self.diff_control, self.granularity_control):
            pill.apply_theme(t)

    def _on_source_changed(self, source):
        self._stop_autoplay()
        mode = self.mode_control.value
        if source == "generated":
            self.runner.start_random(self.diff_control.value, mode)
            self.canvas.selected_cell = self.runner.first_editable()
        else:
            self.runner.open_custom(mode)
            self.canvas.selected_cell = (0, 0)
        self._sync_ui()

    def _on_mode_changed(self, mode):
        self._stop_autoplay()
        if self.runner.stage == "custom_setup":
            self.runner.mode = mode
        else:
            self.runner.mode = mode
            self.runner.working_board = [row[:] for row in self.runner.initial_board]
            self.runner.invalid_pairs = []
            self.runner._launch()
            self.canvas.selected_cell = self.runner.first_editable()
        self._sync_ui()

    def _on_difficulty_changed(self, diff):
        self._stop_autoplay()
        self.runner.start_random(diff, self.mode_control.value)
        self.canvas.selected_cell = self.runner.first_editable()
        self._sync_ui()

    def _on_granularity_changed(self, val):
        self.granularity_var.set(val)
        self._sync_ui()

    def _on_new_puzzle(self):
        self._stop_autoplay()
        self.runner.start_random(self.diff_control.value, self.mode_control.value)
        self.canvas.selected_cell = self.runner.first_editable()
        self._sync_ui()

    def _on_custom_action(self):
        self._stop_autoplay()
        mode = self.mode_control.value
        if self.runner.stage == "custom_setup":
            if self.runner.start_custom(mode):
                self.canvas.selected_cell = self.runner.first_editable()
        else:
            self.runner.open_custom(mode, self.runner.working_board)
        self._sync_ui()

    def _on_load_sample(self):
        self._stop_autoplay()
        self.runner.open_custom(self.mode_control.value, SAMPLE_CUSTOM_BOARD)
        self.canvas.selected_cell = (0, 0)
        self._sync_ui()

    def _on_clear_custom(self):
        self._stop_autoplay()
        self.runner.open_custom(self.mode_control.value)
        self.canvas.selected_cell = (0, 0)
        self._sync_ui()

    def _on_toggle_warnings(self):
        self.runner.set_warn_dead_ends(self.warn_dead_ends_var.get())
        self._sync_ui()

    def _on_undo(self):
        self.runner.undo()
        self._sync_ui()

    def _on_reset_interactive(self):
        self.runner.reset_moves()
        self.canvas.selected_cell = self.runner.first_editable()
        self._sync_ui()

    def _enter_digit(self, r, c, value):
        self.runner.set_cell(r, c, value)
        self._sync_ui()

    def _on_toggle_play(self):
        if not self.runner.player:
            return
        if self.is_playing:
            self._stop_autoplay()
        else:
            if not self.runner.player.has_next(self.granularity_var.get()):
                self.runner.player.reset()
            self.is_playing = True
            self.play_btn.configure(text="Pause", bg="#D97706")
            self._autoplay_tick()

    def _stop_autoplay(self):
        self.is_playing = False
        if self._after_id is not None:
            self.after_cancel(self._after_id)
            self._after_id = None
        self.play_btn.configure(text="Play", bg=self.t["accent"])

    def _autoplay_tick(self):
        gran = self.granularity_var.get()
        if not self.is_playing or not self.runner.player:
            return
        if not self.runner.player.has_next(gran):
            self._stop_autoplay()
            self._sync_ui()
            return
        self.runner.player.step_forward(gran)
        self._sync_ui()
        if not self.runner.player.has_next(gran):
            self._stop_autoplay()
        else:
            self._after_id = self.after(self.speed_ms_var.get(), self._autoplay_tick)

    def _on_step_forward(self):
        self._stop_autoplay()
        if self.runner.player:
            self.runner.player.step_forward(self.granularity_var.get())
            self._sync_ui()

    def _on_step_back(self):
        self._stop_autoplay()
        if self.runner.player:
            self.runner.player.step_back()
            self._sync_ui()

    def _on_reset_vis(self):
        self._stop_autoplay()
        if self.runner.player:
            self.runner.player.reset()
            self._sync_ui()

    def _on_open_trace_window(self):
        if not self.runner.player:
            return
        t = self.t
        win = tk.Toplevel(self)
        win.title("AC-3 & Backtracking Search Log")
        win.geometry("620x460")
        win.configure(bg=t["bg_window"])
        txt = scrolledtext.ScrolledText(win, font=("Consolas", 9), wrap="none", relief="flat",
                                        bg=t["bg_card"], fg=t["text_primary"], padx=12, pady=12)
        txt.pack(fill="both", expand=True, padx=12, pady=12)
        txt.insert("1.0", format_trace_log(self.runner.player))
        txt.configure(state="disabled")

    def _sync_ui(self):
        t = self.t
        if self.runner.source == "generated":
            self.custom_bar.pack_forget()
            self.generated_bar.pack(fill="x")
        else:
            self.generated_bar.pack_forget()
            self.custom_bar.pack(fill="x")
            in_setup = self.runner.stage == "custom_setup"
            self.custom_start_btn.configure(text="Start" if in_setup else "Edit Board")
            self.custom_status_lbl.configure(text="Enter Custom Board" if in_setup else "Custom Board Locked")
            if in_setup:
                self.custom_sample_btn.pack(side="right", padx=4)
                self.custom_clear_btn.pack(side="right", padx=4)
            else:
                self.custom_sample_btn.pack_forget()
                self.custom_clear_btn.pack_forget()

        level, msg = format_status(self.runner.status)
        if msg:
            bg_b, fg_b, bd_b = t.get(f"banner_{level}", t["banner_success"])
            self.banner_frame.configure(bg=bg_b, highlightbackground=bd_b)
            self.banner_label.configure(text=msg, bg=bg_b, fg=fg_b)
            self.banner_frame.pack(fill="x", pady=(0, 8), after=self.context_bar)
        else:
            self.banner_frame.pack_forget()

        stage_names = {"custom_setup": "Board Editor", "visualizing": "AI Solver",
                       "interactive": "Play Yourself", "completed": "Completed"}
        self.stage_var.set(stage_names.get(self.runner.stage, ""))

        player = self.runner.player
        gran = self.granularity_var.get()
        step_info = describe_step(player, gran) if player else None

        if self.runner.stage == "visualizing" and player:
            done, total = player.progress(gran)
            self.progress_var.set(f"{done} / {total}")
            self.timing_var.set(f"Solve time: {self.runner.elapsed_ms:.2f} ms")
        else:
            self.progress_var.set(f"{self.runner.filled_count()} / 81")
            if self.runner.warn_dead_ends or self.runner.stage == "custom_setup":
                self.timing_var.set(f"Check time: {self.runner.elapsed_ms:.2f} ms")
            else:
                self.timing_var.set("Chill mode (rule checks only)")

        if self.runner.stage == "visualizing" and player and step_info:
            self.numpad_frame.pack_forget()
            self.interactive_card.pack_forget()
            self.vis_container.pack(fill="x")
            self.legend_card.pack(fill="x", side="bottom")

            self.back_btn.configure(state="normal" if player.can_step_back else "disabled")
            self.step_btn.configure(state="normal" if player.has_next(gran) else "disabled")
            badge_bg, badge_fg = t.get(f"badge_{step_info['badge']}", t["badge_Ready"])
            self.step_badge_lbl.configure(text=step_info["badge"], bg=badge_bg, fg=badge_fg)
            self.step_summary_var.set(step_info["summary"])
            self.step_domain_var.set(step_info["domain"])
        else:
            self.vis_container.pack_forget()
            self.legend_card.pack_forget()
            self.numpad_frame.pack(pady=(10, 0))
            if self.runner.stage in ("interactive", "completed"):
                self.interactive_card.pack(fill="x")
                self.undo_btn.configure(state="normal" if self.runner.can_undo else "disabled")
            else:
                self.interactive_card.pack_forget()

        self.canvas.render(
            state=self.runner.display_state(),
            initial_board=self.runner.initial_board,
            conflict_cells=self.runner.conflict_cells(),
            step_info=step_info,
            show_candidates=self.show_candidates_var.get() and self.runner.stage == "visualizing",
            allow_cursor=self.runner.stage in ("custom_setup", "interactive", "completed"),
            theme=t,
        )


if __name__ == "__main__":
    SudokuApp().mainloop()