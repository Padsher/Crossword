from algo import CrosswordMaker
from word import get_word_service, WordService

def main():
    word_service = get_word_service()
    maker = CrosswordMaker(word_service)

    template = []
    current_row = 0

    print("Input template line by line, _ means square for letter, use * for black square. Hit enter two time to end template")
    while True:
        value = input()
        if len(value) == 0:
            break
            
        for i, char in enumerate(value):
            if char == "_":
                template.append((current_row, i))
            
        current_row += 1
    
    result = maker.get_crossword(template)

    if result is None:
        print("No crossword possible")
        return
    
    print("RESULT")
    result.print_state()


if __name__ == "__main__":
    main()
