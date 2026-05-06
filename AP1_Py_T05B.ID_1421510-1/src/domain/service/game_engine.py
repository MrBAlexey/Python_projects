from typing import Optional, Tuple
from domain.model.board import ActiveMatch, MatchField
from .game_engine_int import MatchEngineInterface

HUMAN_PLAYER = 1
AI_PLAYER = -1
VACANT_CELL = 0

class MatchEngine(MatchEngineInterface):
    def calculate_move(self, match: ActiveMatch) -> Tuple[int, int]:
        working_field = match.field.duplicate()

        def detect_winner(field: MatchField) -> Optional[int]:
            size = field.field_size()
            matrix = field.to_matrix()
            
            # Horizontal lines
            for row_idx in range(size):
                row_sum = sum(matrix[row_idx])
                if row_sum == size:
                    return HUMAN_PLAYER
                if row_sum == -size:
                    return AI_PLAYER
            
            # Vertical lines
            for col_idx in range(size):
                col_sum = sum(matrix[row][col_idx] for row in range(size))
                if col_sum == size:
                    return HUMAN_PLAYER
                if col_sum == -size:
                    return AI_PLAYER
            
            # Main diagonal
            diag_sum = sum(matrix[i][i] for i in range(size))
            if diag_sum == size:
                return HUMAN_PLAYER
            if diag_sum == -size:
                return AI_PLAYER
            
            # Anti-diagonal
            anti_diag_sum = sum(matrix[i][size - 1 - i] for i in range(size))
            if anti_diag_sum == size:
                return HUMAN_PLAYER
            if anti_diag_sum == -size:
                return AI_PLAYER
            
            return None

        def minimax_algorithm(field: MatchField, player_turn: int, original_player: int) -> Tuple[int, Optional[Tuple[int, int]]]:
            victor = detect_winner(field)
            if victor is not None:
                return (1 if victor == original_player else -1, None)
            
            open_positions = field.available_moves()
            if not open_positions:
                return (0, None)

            best_position: Optional[Tuple[int, int]] = None
            
            if player_turn == original_player:  # Maximizing (AI)
                best_value = -999
                for row, col in open_positions:
                    field.update_cell(row, col, player_turn)
                    score, _ = minimax_algorithm(field, -player_turn, original_player)
                    field.update_cell(row, col, VACANT_CELL)
                    if score > best_value:
                        best_value = score
                        best_position = (row, col)
                return (best_value, best_position)
            else:  # Minimizing (Human)
                best_value = 999
                for row, col in open_positions:
                    field.update_cell(row, col, player_turn)
                    score, _ = minimax_algorithm(field, -player_turn, original_player)
                    field.update_cell(row, col, VACANT_CELL)
                    if score < best_value:
                        best_value = score
                        best_position = (row, col)
                return (best_value, best_position)

        _, best_move = minimax_algorithm(working_field, AI_PLAYER, AI_PLAYER)
        return best_move

    def verify_move(self, proposed_field: MatchField, current_match: ActiveMatch) -> bool:
        changed_positions = 0
        size = current_match.field.field_size()
        
        for row in range(size):
            for col in range(size):
                old_val = current_match.field.cell_value(row, col)
                new_val = proposed_field.cell_value(row, col)
                
                if old_val != new_val:
                    if old_val != VACANT_CELL:
                        return False
                    changed_positions += 1
        
        return changed_positions == 1

    def check_completion(self, match: ActiveMatch) -> Tuple[bool, Optional[int]]:
        field = match.field
        size = field.field_size()
        matrix = field.to_matrix()
        
        # Check rows
        for row in range(size):
            row_sum = sum(matrix[row])
            if row_sum == size:
                return True, HUMAN_PLAYER
            if row_sum == -size:
                return True, AI_PLAYER
        
        # Check columns
        for col in range(size):
            col_sum = sum(matrix[row][col] for row in range(size))
            if col_sum == size:
                return True, HUMAN_PLAYER
            if col_sum == -size:
                return True, AI_PLAYER
        
        # Check diagonals
        diag_sum = sum(matrix[i][i] for i in range(size))
        if diag_sum == size:
            return True, HUMAN_PLAYER
        if diag_sum == -size:
            return True, AI_PLAYER
        
        anti_diag_sum = sum(matrix[i][size - 1 - i] for i in range(size))
        if anti_diag_sum == size:
            return True, HUMAN_PLAYER
        if anti_diag_sum == -size:
            return True, AI_PLAYER
        
        # Check draw
        if not field.available_moves():
            return True, None
        
        return False, None
