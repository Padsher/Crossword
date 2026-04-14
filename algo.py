from word import WordService
from typing import Generator
from dataclasses import dataclass
from collections import defaultdict
import string
import random


@dataclass
class CrosswordWord:
    squares: list[tuple[int, int]]  # from start to end
    value: list[str | None]


class CrosswordState:
    def __init__(self, squares: dict[tuple[int, int], str | None]):
        self.squares = squares.copy()  # shallow copy is enough

    def print_state(self):
        max_column = max(column for row, column in self.squares.keys())
        for row in self.get_rows():
            line = [self.squares.get((row[0][0], column)) or "*" for column in range(0, max_column + 1)]
            print(" ".join(line))
    

    def get_rows(self) -> list[list[tuple[int, int]]]:
        min_row = min(row for row, column in self.squares.keys())
        max_row = max(row for row, column in self.squares.keys())

        all_rows = []

        for row in range(min_row, max_row + 1):
            row_points = [point for point in self.squares.keys() if point[0] == row]
            row_points.sort(key=lambda r: r[1])
            all_rows.append(row_points)

        return all_rows

    def get_columns(self) -> list[list[tuple[int, int]]]:
        min_column = min(column for row, column in self.squares.keys())
        max_column = max(column for row, column in self.squares.keys())

        all_columns = []

        for column in range(min_column, max_column + 1):
            column_points = [point for point in self.squares.keys() if point[1] == column]
            column_points.sort(key=lambda r: r[0])

            all_columns.append(column_points)

        return all_columns
    
    def get_words(self) -> list[CrosswordWord]:
        all_words = []

        for row in self.get_rows():
            word_points = []
            for point in row:
                if len(word_points) == 0:
                    word_points.append(point)
                elif word_points[-1][1] == point[1] - 1:
                    word_points.append(point)
                else:
                    all_words.append(CrosswordWord(
                        squares=word_points,
                        value=[self.squares[p] for p in word_points]
                    ))
                    word_points = []
            
            if len(word_points) > 0:
                all_words.append(CrosswordWord(
                    squares=word_points,
                    value=[self.squares[p] for p in word_points]
                ))

        # TODO Rewrite to remove logic copy
        for column in self.get_columns():
            word_points = []
            for point in column:
                if len(word_points) == 0:
                    word_points.append(point)
                elif word_points[-1][0] == point[0] - 1:
                    word_points.append(point)
                else:
                    all_words.append(CrosswordWord(
                        squares=word_points,
                        value=[self.squares[p] for p in word_points]
                    ))
                    word_points = []
            
            if len(word_points) > 0:
                all_words.append(CrosswordWord(
                    squares=word_points,
                    value=[self.squares[p] for p in word_points]
                ))
        
        return all_words
    
    def set_letter(self, point: tuple[int, int], letter: str) -> 'CrosswordState':
        new_state = CrosswordState(self.squares)
        new_state.squares[point] = letter
        return new_state


class CrosswordMaker:
    """
    Implementation based on dynamic programming
    """
    def __init__(self, word_service: WordService):
        self.word_service = word_service

    # Maximum recursion depth will be no more that amount of letters in crossword
    # so no need to rewrite it to stack safe recursion via generators
    def _fill_crossword(self, state: 'CrosswordState') -> CrosswordState | None:
        """
        Returns None if no solution exists
        """
        print("STATE")
        state.print_state()
        print("-" * 10)
        all_words = state.get_words()
        used_words = {"".join(word.value) for word in all_words if None not in word.value}
        unknown_words = [word for word in all_words if None in word.value]

        point_options = {point: set(string.ascii_uppercase) for point, v in state.squares.items() if v is None}
        if len(point_options) == 0:
            return state

        for word in unknown_words:
            word_points = {point: set() for point in word.squares if point in point_options}
            existing = self.word_service.get_words_by_mask(word.value, 10_000)
            for real_word in existing:
                if real_word in used_words:
                    continue
                for i, letter in enumerate(real_word):
                    point = word.squares[i]
                    if point in point_options:
                        word_points[point].add(letter)
            
            for point, word_option in word_points.items():
                point_options[point] = point_options[point] & word_option
        
        for options in point_options.values():
            if len(options) == 0:
                return None

        point_to_check, options = min(point_options.items(), key=lambda item: len(item[1]))
        for option in list(options):
            next_state = state.set_letter(point_to_check, option)
            result = self._fill_crossword(next_state)
            if result is not None:
                return result
        
        return None

    def get_crossword(self, template: list[tuple[int, int]]) -> CrosswordState | None:
        """
        Template: squares which are for letters allowed
        """
        state = CrosswordState({point: None for point in template})
        return self._fill_crossword(state)
