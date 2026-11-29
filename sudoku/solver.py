VALID_VALUES = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9}
INITIAL_DOMAIN = {1, 2, 3, 4, 5, 6, 7, 8, 9}
NUMBER_OF_EMPTY_SQUARES = {"easy" : 40, "intermediate" : 50, "hard" : 55}


class SudokuBoard:
    def __init__(self, board, domains=None):
        self.board = board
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
        return SudokuBoard(board, domains)

class SudokuSolver:
    def __init__(self):
        self.constraints_graph = self._generate_constarints_graph()
        self.board = None
    
    def validate(self, board):
        """
        check if a board is valid (not necessary solvable)
        return None if the board is valid or a list of all pair of squares breaking rules
        [((i1, j1), (i2, j2)), ....] 
        """
        pass

    def set_board(self, board):
        """
        set self.board to the intial board provided by the user
        return a copy of self.board  
        """
        pass

    def generate_solvable_board(self, difficulty):
        """
        generate a random solvable board and sets self.board to it
        return a copy of self.board 
        """
        pass

    def solve_with_steps(self, steps):
        """

        """
        pass
    
    def _generate_constarints_graph(self):
        """
        generate the adjacency list of the constaints graph
        constaints_graph[(i, j)] is a list of all pairs of indecies that must not have equal value to board[i][j]
        """
        pass
    
    def _bts(self, steps=None):
        """
        run backtracking search on the self.board
        log the search steps in "steps" if it's not None
        return true if the board is solvable and false otherwise
        """
        pass
    
    def _ac3(self, updated=None,steps=None):
        """

        """
        pass

