"""High-level game controller and step-by-step solver playback state machine."""

from time import perf_counter
from solver import SudokuSolver, SudokuState



class TracePlayer:
    """Replays recorded AC-3 and Backtracking steps over a puzzle state."""

    def __init__(self, initial_state, steps, solved):
        self.initial_state = initial_state.copy()
        self.steps = list(steps)
        self.solved = solved
        self.reset()

    def reset(self):
        self.state = self.initial_state.copy()
        self.cursor = 0
        self.branch_stack = []   # Snapshots saved before each search guess for backtracking
        self.history = []        # Viewer undo stack for stepping backward in the UI
        self.current_step = None

    @property
    def can_step_back(self):
        return len(self.history) > 0

    def has_next(self, granularity="assignments"):
        """Return True if at least one visible step remains ahead of `self.cursor`."""
        mode = self._effective_granularity(granularity)
        return any(self._is_visible(step, mode) for step in self.steps[self.cursor:])

    def progress(self, granularity="assignments"):
        """Return (completed_visible_steps, total_visible_steps) for `granularity`."""
        mode = self._effective_granularity(granularity)
        done = sum(1 for step in self.steps[:self.cursor] if self._is_visible(step, mode))
        total = sum(1 for step in self.steps if self._is_visible(step, mode))
        return done, total

    def step_forward(self, granularity="assignments"):
        """Apply solver events until reaching the next event visible at `granularity`."""
        mode = self._effective_granularity(granularity)
        if not self.has_next(mode):
            return self.current_step

        # Save current viewer state so step_back() can revert multi-step skips cleanly
        self.history.append((
            self.cursor,
            self.state.copy(),
            [st.copy() for st in self.branch_stack],
            self.current_step,
        ))

        while self.cursor < len(self.steps):
            step = self.steps[self.cursor]
            self.cursor += 1
            self._apply(step)

            if self._is_visible(step, mode):
                self.current_step = step
                # If no visible steps remain, flush trailing propagation so the board completes
                if not self.has_next(mode):
                    while self.cursor < len(self.steps):
                        self._apply(self.steps[self.cursor])
                        self.cursor += 1
                break

        return self.current_step

    def step_back(self):
        """Restore the state prior to the previous visible step."""
        if self.history:
            self.cursor, self.state, self.branch_stack, self.current_step = self.history.pop()
        return self.current_step

    def _effective_granularity(self, granularity):
        """Fall back to 'assignments' if 'bts' is selected on a pure-AC3 solve."""
        if granularity == "bts" and not any(self._is_visible(s, "bts") for s in self.steps):
            return "assignments"
        return granularity

    def _apply(self, step):
        """Mutate `self.state` to reflect a single raw solver event."""
        kind = step[0]
        if kind == "AC3_check" and step[3] is not None:
            r, c = step[1]
            self.state.domains[r][c].discard(step[3])
        elif kind == "AC3_assign":
            (r, c), val = step[1], step[2]
            self.state.board[r][c] = val
            self.state.domains[r][c] = {val}
        elif kind == "assign":
            (r, c), val = step[1], step[2]
            self.branch_stack.append(self.state.copy())
            self.state.board[r][c] = val
            self.state.domains[r][c] = {val}
        elif kind == "backtrack" and self.branch_stack:
            self.state = self.branch_stack.pop()

    @staticmethod
    def _is_visible(step, granularity):
        """Determine whether a step should pause playback at the selected detail level."""
        kind = step[0]
        if granularity == "all":
            return True
        if granularity == "reductions":
            return not (kind == "AC3_check" and step[3] is None)
        if granularity == "assignments":
            return kind != "AC3_check"
        return kind not in ("AC3_check", "AC3_assign")


class SudokuRunner:
    """Coordinates puzzle setup, interactive play, rule checks, and solver visualization."""

    def __init__(self):
        self.solver = SudokuSolver()
        self.source = "generated"       # "generated" | "custom"
        self.mode = "visualize"         # "visualize" | "interactive"
        self.stage = "visualizing"      # "custom_setup" | "visualizing" | "interactive" | "completed"
        self.difficulty = "easy"

        # Separate locked starting clues from user edits for protection and resets
        self.initial_board = [[0] * 9 for _ in range(9)]
        self.working_board = [[0] * 9 for _ in range(9)]
        self.move_history = []          # Stack of (r, c, prev_value) for interactive undo
        self.invalid_pairs = []
        self._out_of_sync = False       # True when working_board diverges from solver.state

        self.warn_dead_ends = True
        self.elapsed_ms = 0.0
        self.status = ("neutral", "", None)  # (severity_level, message_code, payload)
        self.player = None

    @property
    def can_undo(self):
        return self.stage in ("interactive", "completed") and len(self.move_history) > 0

    def start_random(self, difficulty, mode):
        """Generate a random puzzle and start the selected mode."""
        self.source = "generated"
        self.difficulty = difficulty
        self.mode = mode

        generated = self.solver.generate_solvable_board(difficulty)
        self.initial_board = [row[:] for row in generated.board]
        self.working_board = [row[:] for row in generated.board]
        self.move_history.clear()
        self.invalid_pairs = []
        self._out_of_sync = False
        self._launch()

    def open_custom(self, mode, board=None):
        """Enter the custom board editor with an empty or preloaded grid."""
        self.source = "custom"
        self.mode = mode
        self.stage = "custom_setup"
        self.player = None
        self.move_history.clear()

        template = board if board is not None else [[0] * 9 for _ in range(9)]
        self.initial_board = [[0] * 9 for _ in range(9)]
        self.working_board = [row[:] for row in template]
        self._check_custom()

    def start_custom(self, mode):
        """Validate and lock a custom board, then launch the selected mode."""
        self.mode = mode
        conflicts = self.solver.validate(self.working_board)
        if conflicts is not None:
            self.invalid_pairs = conflicts
            self._out_of_sync = True
            self.status = ("error", "fix_conflicts", len(conflicts))
            return False

        self.initial_board = [row[:] for row in self.working_board]
        self.move_history.clear()
        self._out_of_sync = False
        self.solver.set_board(self.initial_board)
        self._launch()
        return True

    def undo(self):
        """Revert the most recent interactive cell edit."""
        if self.can_undo:
            r, c, prev_val = self.move_history.pop()
            self._play_move(r, c, prev_val, record=False)

    def reset_moves(self):
        """Restore the initial puzzle state during interactive play."""
        if self.stage in ("interactive", "completed"):
            self.working_board = [row[:] for row in self.initial_board]
            self.move_history.clear()
            self.invalid_pairs = []
            self._out_of_sync = False
            self._launch()

    def set_warn_dead_ends(self, enabled):
        """Enable or disable live solvability checks during interactive play."""
        self.warn_dead_ends = enabled
        if self.stage not in ("interactive", "completed") or self.invalid_pairs:
            return
        if not enabled:
            self.status = ("neutral", "", None)
            return

        # Re-sync solver state before running a full solvability check
        self.solver.set_board(self.working_board)
        self._out_of_sync = False
        ok = self._timed_solvable()

        if not ok:
            self.status = ("warning", "dead_end_board", self.elapsed_ms)
        elif self._is_full():
            self.stage = "completed"
            self.status = ("success", "completed", None)
        else:
            self.status = ("success", "on_track_board", self.elapsed_ms)

    def set_cell(self, r, c, value):
        """Apply a digit (1-9) or clear (0) on an editable cell."""
        if value not in range(10) or not self.is_editable(r, c):
            return
        if self.stage == "custom_setup":
            self.working_board[r][c] = value
            self._check_custom()
        else:
            self._play_move(r, c, value, record=True)

    def is_editable(self, r, c):
        if self.stage == "custom_setup":
            return True
        return self.stage in ("interactive", "completed") and self.initial_board[r][c] == 0

    def first_editable(self):
        for r in range(9):
            for c in range(9):
                if self.is_editable(r, c):
                    return (r, c)
        return (0, 0)

    def display_state(self):
        if self.stage == "visualizing" and self.player is not None:
            return self.player.state
        return SudokuState(self.working_board)

    def conflict_cells(self):
        return {cell for pair in self.invalid_pairs for cell in pair}

    def filled_count(self):
        return sum(val != 0 for row in self.display_state().board for val in row)

    def _launch(self):
        """Initialize either step-by-step visualization or interactive play."""
        if self.mode == "visualize":
            self.stage = "visualizing"
            initial_state = self.solver.set_board(self.initial_board)
            steps = []
            t0 = perf_counter()
            ok = self.solver.solve_with_steps(steps)
            self.elapsed_ms = (perf_counter() - t0) * 1000.0

            self.player = TracePlayer(initial_state, steps, ok)
            self.status = ("neutral", "", None) if ok else ("warning", "unsolvable_vis", None)
        else:
            self.stage = "interactive"
            self.player = None
            self.move_history.clear()
            self.solver.set_board(self.initial_board)
            self._out_of_sync = False

            ok = self._timed_solvable()
            if not ok:
                self.status = ("warning", "unsolvable_start", None)
            elif self._is_full():
                self.stage = "completed"
                self.status = ("success", "completed", None)
            else:
                self.status = ("neutral", "", None)

    def _play_move(self, r, c, value, record):
        """Validate a user move in two tiers: immediate rule conflicts, then solvability."""
        prev_val = self.working_board[r][c]
        if prev_val == value:
            return
        if record:
            self.move_history.append((r, c, prev_val))

        self.working_board[r][c] = value

        # Tier 1: Check row, column, and 3x3 box uniqueness before invoking the CSP solver
        conflicts = self.solver.validate(self.working_board)
        if conflicts is not None:
            self.invalid_pairs = conflicts
            self._out_of_sync = True
            self.stage = "interactive"
            self.status = ("error", "duplicate", (r, c, value))
            return

        self.invalid_pairs = []
        if self._is_full():
            self.stage = "completed"
            self.status = ("success", "completed_great", None)
            return

        self.stage = "interactive"
        if not self.warn_dead_ends:
            self._out_of_sync = True
            self.status = ("neutral", "", None)
            return

        # Tier 2: Re-sync solver if previous edits bypassed it, then test solvability
        if self._out_of_sync:
            self.solver.set_board(self.working_board)
            self._out_of_sync = False

        t0 = perf_counter()
        ok = self.solver.check_move((r, c), value)
        self.elapsed_ms = (perf_counter() - t0) * 1000.0
        code = "on_track_move" if ok else "dead_end_move"
        level = "success" if ok else "warning"
        self.status = (level, code, (r, c, self.elapsed_ms))

    def _check_custom(self):
        """Validate the custom board editor state and check whether a solution exists."""
        conflicts = self.solver.validate(self.working_board)
        if conflicts is not None:
            self.invalid_pairs = conflicts
            self._out_of_sync = True
            self.status = ("error", "conflicts", len(conflicts))
            return

        self.invalid_pairs = []
        self._out_of_sync = False
        self.solver.set_board(self.working_board)
        ok = self._timed_solvable()
        self.status = ("neutral", "", None) if ok else ("warning", "unsolvable_board", None)

    def _timed_solvable(self):
        t0 = perf_counter()
        ok = self.solver.is_solvable()
        self.elapsed_ms = (perf_counter() - t0) * 1000.0
        return ok

    def _is_full(self):
        return all(val != 0 for row in self.working_board for val in row)