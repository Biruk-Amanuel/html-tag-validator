import sys
from tokenizer import Tokenizer
from validator import validate

def read_file(path):
    try:
        with open(path, encoding="utf-8-sig") as file:
            return file.read()
    except FileNotFoundError:
        print(f"Error: file not found: {path}")
    except IsADirectoryError:
        print(f"Error: {path} is a directory, not a file")
    except PermissionError:
        print(f"Error: no permission to read {path}")
    except UnicodeDecodeError:
        print(f"Error: {path} is not valid UTF-8 text")
    except OSError as error:
        print(f"Error: could not read {path}: {error.strerror or error}")
    return None

def main(argv):
    if len(argv) != 2:
        print("Usage: python main.py <file.html>")
        return 2
    html = read_file(argv[1])
    if html is None:
        return 1
    result = validate(Tokenizer(html).tokenize())
    if result.is_valid:
        print(result.message)
        return 0
    print(f"Line {result.error_line}: {result.message}")
    return 1

if __name__ == "__main__":
    sys.exit(main(sys.argv))