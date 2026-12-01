from collections import deque
from random import sample

VALID_VALUES = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9}
INITIAL_DOMAIN = {1, 2, 3, 4, 5, 6, 7, 8, 9}
NUMBER_OF_EMPTY_SQUARES = {"easy" : 40, "intermediate" : 50, "hard" : 55}


class SudokuState:
    def __init__(self, board, domains=None):
        self.board = [row[:] for row in board]
        if domains is not None:
            self.domains = domains
        else:
            self.domains = []
            for row in board:
                row_domains = []
                for square in row:
                    if square == 0:
                        row_domains.append(set(INITIAL_DOMAIN))
                    else:
                        row_domains.append({square})
                self.domains.append(row_domains)

    def copy(self):
        board = [self.board[i][:] for i in range(9)]
        domains = []
        for row_domains in self.domains:
            domains.append([row_domains[i].copy() for i in range(9)])
        return SudokuState(board, domains)

class SudokuSolver:
    def __init__(self):
        self.constraints_graph = self._generate_constraints_graph()
        self.state= None
    
    def validate(self, board):
        """
        check if a board is valid (not necessary solvable)
        return None if the board is valid or a list of all pair of squares breaking rules
        [((i1, j1), (i2, j2)), ....] 
        """

        invalid_pairs = []
        seen_pairs = set()

        for r in range(9):
            for c in range(9):
                val = board[r][c]

                if val == 0:
                    continue

                if val not in VALID_VALUES:
                    raise Exception(f"Error: Illegal value at index {(r, c)} : {val}")

                for nr, nc in self.constraints_graph[(r, c)]:
                    if board[nr][nc] == val:
                        pair = tuple(sorted([(r, c), (nr, nc)]))
                        if pair not in seen_pairs:
                            seen_pairs.add(pair)
                            invalid_pairs.append(((r, c), (nr, nc)))

        return invalid_pairs if invalid_pairs else None

    def set_board(self, board):
        """
        set self.state to the intial board provided by the user
        return a copy of self.state  
        """
        if self.validate(board) is not None:
            raise Exception("Error: Board must be valid before being set")
        self.state  = SudokuState(board)
        return self.state.copy()

    def generate_solvable_board(self, difficulty):
        """
        generate a random solvable board and sets self.state to it
        return a copy of self.state 
        """
        if difficulty not in NUMBER_OF_EMPTY_SQUARES:
            raise Exception(f'Error: "difficulty" must be one of: {list(NUMBER_OF_EMPTY_SQUARES.keys())}')
        board = [[0] * 9 for _ in range(9)]
        for i in range(3):
            permutation = sample(range(1, 10), 9)
            for j in range(len(permutation)):
                board[i * 3 + j // 3][i * 3 + j % 3] = permutation[j]
        
        self.state = SudokuState(board)
        self._ac3()
        self._bts()
        board = self.state.board

        for index in sample(range(81), NUMBER_OF_EMPTY_SQUARES[difficulty]):
            board[index // 9][index % 9] = 0
        
        self.state = SudokuState(board)
        return self.state.copy()

    def solve_with_steps(self, steps):
        """
        solve the game while logging the solving algorithm steps
        return true if the game is solvable and false otherwise
        """
        return self._solve(steps=steps)
    
    def is_solvable(self):
        """
        check if the game is solvable without modifying it
        return true if the game is solvable and false otherwise  
        """
        saved_state = self.state.copy()
        solvable = self._solve()
        self.state = saved_state
        return solvable

    def check_move(self, index, value):
        """
        take a move from the user and play it then check if the game if solvable
        return true if the game is solvable after playing the move and false otherwise
        """
        board = self.state.board
        board[index[0]][index[1]] = value
        self.set_board(board)
        return self.is_solvable()

    def _solve(self, steps=None):
        """
        solve the game
        log solving steps in "steps" if it's not None
        return true if the game is solvable and false otherwise
        """
        if self.state is None:
            raise Exception("Error: Board must be set before solving")
        ac3_check = self._ac3(steps=steps)
        return ac3_check and self._bts(steps=steps)

    def _generate_constraints_graph(self):
        """
        generate the adjacency list of the constraints graph
        constraints_graph[(i, j)] is a list of all pairs of indecies that must not have equal value to board[i][j]
        """
        constraints_graph = {}
        #We use dictionary and the cell is the key and value is the list of binary constraints

        for r in range(9):
            for c in range(9):
                neighbors = set()
                #we use set to prevent the repetition of pairs

                # the cells in the same row
                for col in range(9):
                    if col != c:
                        neighbors.add((r, col))

                # the cells in the same column
                for row in range(9):
                    if row != r:
                        neighbors.add((row, c))

                # We divide the board to 9 boxes , using the index of row and column , we define the exactly box
                box_row_start = (r // 3) * 3
                box_col_start = (c // 3) * 3
                for box_row in range(box_row_start, box_row_start + 3):
                    for box_col in range(box_col_start, box_col_start + 3):
                        if (box_row, box_col) != (r, c):
                            neighbors.add((box_row, box_col))

                constraints_graph[(r, c)] = list(neighbors)

        return constraints_graph
    def _bts(self, steps=None):
        """
        run backtracking search on the self.state
        log the search steps in "steps" if it's not None
        return true if the board is solvable and false otherwise
        """
        board = self.state.board
        domains = self.state.domains

        # search for the first empty cell
        empty_cell = None
        for row in range(9):
            for col in range(9):
                if board[row][col] == 0:
                    empty_cell = (row, col)
                    break
            if empty_cell is not None:
                break

        # if board if full , game is solved
        if empty_cell is None:
            return True

        r, c = empty_cell
        
        for val in sorted(domains[r][c]):
            
            # save a copy to make backtracking easy if this assigned value has conflict
            saved_state = self.state.copy()

            self.state.board[r][c] = val
            self.state.domains[r][c] = {val}

            if steps is not None:
                steps.append(("assign", (r, c), val))

            ac3_check = self._ac3(updated_index=(r, c), steps=steps)
 
            if ac3_check and self._bts(steps=steps):
                return True

            self.state = saved_state
            if steps is not None:
                steps.append(("backtrack", (r, c), val))

        return False
    
    def _ac3(self, updated_index=None,steps=None):
        """
        check arc consistency of self.state 
        assign squares when its domains shrink to one value
        log the checking steps in "steps" if it's not None
        return false if the board is not solvable and true if it might be solvable
        """
        arcs = deque()
        arcs_set = set()
        if updated_index is not None:
            for neighbor in self.constraints_graph[updated_index]:
                arcs.append((neighbor, updated_index))
                arcs_set.add((neighbor, updated_index))
        else:
            for node in self.constraints_graph:
                for neighbor in self.constraints_graph[node]:
                    arcs.append((neighbor, node))
                    arcs_set.add((neighbor, node))

        while arcs:
            arc = arcs.popleft()
            arcs_set.remove(arc)
            i1, j1 = arc[0]
            i2, j2 = arc[1]
            head_domain = self.state.domains[i1][j1]
            tail_domain = self.state.domains[i2][j2]

            

            if len(tail_domain) > 1 or head_domain.isdisjoint(tail_domain): # No change will happen
                removed_value = None
                if steps is not None:
                    steps.append(("AC3_check", arc[0], arc[1], removed_value)) 
                continue

            removed_value = (head_domain & tail_domain).pop()
            if steps is not None:
                steps.append(("AC3_check", arc[0], arc[1], removed_value))

            head_domain -= tail_domain

            if len(head_domain) == 0:
                if steps is not None:
                    steps.append(("AC3_dead_end", arc[0], arc[1]))
                return False
            
            if len(head_domain) == 1:
                assigned_value = list(head_domain)[0]
                self.state.board[i1][j1] = assigned_value
                if steps is not None:
                    steps.append(("AC3_assign", arc[0], assigned_value))

            for neighbor in self.constraints_graph[arc[0]]:
                if neighbor == arc[1] or (neighbor, arc[0]) in arcs_set:
                    continue
                arcs.append((neighbor, arc[0]))
                arcs_set.add((neighbor, arc[0]))
        return True            

            
