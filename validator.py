from models import TagEntry, TokenType, ValidationResult
from stack import Stack

VOID_ELEMENTS = {"br", "hr", "img", "meta", "link", "input"}
STRUCTURAL_ELEMENTS = {"html", "head", "body"}

def _fail(message, line):
    return ValidationResult(False, message, line)

def _shorten(text, limit=30):
    text = text.replace("\n", " ")
    return text if len(text) <= limit else text[:limit] + "..."

def _first_text_line(token):
    stripped = token.value.lstrip()
    leading = token.value[: len(token.value) - len(stripped)]
    return token.line + leading.count("\n")

def _is_html_doctype(value):
    # value looks like "<!DOCTYPE html>"; compare words ignoring letter case
    return [word.lower() for word in value[2:-1].split()] == ["doctype", "html"]

def _error_message(token):
    if token.value.startswith("<!--"):
        return "Unclosed comment"
    if token.value == "<":
        return "Unescaped '<' in text, write it as &lt;"
    return f"Malformed tag: {_shorten(token.value)}"

def validate(tokens):
    stack = Stack()
    doctype_seen = False
    html_seen = False
    head_seen = False
    body_seen = False

    for token in tokens:
        top = stack.peek().name if not stack.is_empty() else None

        if token.kind == TokenType.ERROR:
            return _fail(_error_message(token), token.line)

        elif token.kind == TokenType.DOCTYPE:
            if doctype_seen:
                return _fail("Only one <!DOCTYPE html> is allowed", token.line)
            if not _is_html_doctype(token.value):
                return _fail("The doctype must be <!DOCTYPE html>", token.line)
            doctype_seen = True

        elif token.kind == TokenType.TEXT:
            if token.value.strip() == "":
                continue  # whitespace is allowed everywhere
            line = _first_text_line(token)
            if top is None:
                return _fail("Text is not allowed outside <html>", line)
            if top == "html":
                return _fail("Text is not allowed directly inside <html>", line)
            if top == "head":
                return _fail("Text is not allowed directly inside <head>", line)

        elif token.kind == TokenType.OPEN_TAG:
            name = token.value
            if name == "html":
                if html_seen:
                    return _fail("Only one <html> root is allowed", token.line)
                if not doctype_seen:
                    return _fail("Missing <!DOCTYPE html> before <html>", token.line)
                html_seen = True
            elif top is None:
                if html_seen:
                    return _fail(f"Unexpected <{name}> after </html>", token.line)
                if not doctype_seen:
                    return _fail("Missing <!DOCTYPE html> before <html>", token.line)
                return _fail(f"Expected <html>, found <{name}>", token.line)
            elif top == "html":
                if not head_seen:
                    expected = "head"
                elif not body_seen:
                    expected = "body"
                else:
                    expected = None
                if name != expected:
                    if expected is None:
                        return _fail(
                            f"<{name}> is not allowed here, <html> already "
                            "has <head> and <body>",
                            token.line,
                        )
                    return _fail(f"Expected <{expected}>, found <{name}>", token.line)
                if name == "head":
                    head_seen = True
                else:
                    body_seen = True
            elif name in STRUCTURAL_ELEMENTS:
                return _fail(f"<{name}> is not allowed here", token.line)

            if name not in VOID_ELEMENTS:
                stack.push(TagEntry(name, token.line))

        elif token.kind == TokenType.CLOSE_TAG:
            name = token.value
            if name in VOID_ELEMENTS:
                return _fail(
                    f"</{name}> is not allowed, {name} is a void element", token.line
                )
            if stack.is_empty():
                return _fail(
                    f"Unexpected </{name}>, it was never opened", token.line
                )
            open_tag = stack.peek()
            if open_tag.name != name:
                return _fail(
                    f"Expected </{open_tag.name}>, found </{name}>", token.line
                )
            stack.pop()
            if name == "html":
                if not head_seen:
                    return _fail("<html> is missing its <head>", token.line)
                if not body_seen:
                    return _fail("<html> is missing its <body>", token.line)

    if not stack.is_empty():
        leftover = stack.peek()
        return _fail(f"Unclosed <{leftover.name}>", leftover.line)
    if not doctype_seen:
        return _fail("Missing <!DOCTYPE html>", 1)
    if not html_seen:
        return _fail("Missing <html> root", 1)
    return ValidationResult(True, "Valid HTML under the assignment rules")