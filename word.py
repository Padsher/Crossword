from collections import defaultdict
import random


class WordService:
    """
    mask is list with letter and None, None means any letter
    """
    def __init__(self, words: list[str]):
        self.words = words
        self.inverse_index: dict[tuple[str, int], set[int]] = defaultdict(set)
        self.length_index: dict[int, set[int]] = defaultdict(set)

        for word_num, w in enumerate(words):
            for i, letter in enumerate(w):
                self.inverse_index[(letter, i)].add(word_num)
            
            self.length_index[len(w)].add(word_num)

    def get_words_by_mask(self, mask: list[str | None], limit: int) -> list[str]:
        word_nums = self.length_index[len(mask)]
        for i, letter in enumerate(mask):
            if letter is not None:
                word_nums = word_nums & self.inverse_index[(letter, i)]

        batch = random.sample(list(word_nums), min(limit, len(word_nums)))
        return [self.words[i] for i in batch]


def get_word_service() -> WordService:
    with open("./collins.txt", "r") as f:
        words = f.read().splitlines()
    return WordService(words)
