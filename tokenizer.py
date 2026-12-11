from models import Token, TokenType

class Tokenizer:
    def __init__(self, html):
        self.html = html
        self.pos = 0
        self.line = 1

    def _starts_tag(self):
        if self.pos + 1 >= len(self.html):
            return False
        next_char = self.html[self.pos + 1]
        return next_char.isalpha() or next_char in "/!"

    def _advance(self):
        char = self.html[self.pos]
        if char == "\n":
            self.line += 1
        self.pos += 1
        return char

    def _read_comment(self):
        start_line = self.line
        comment = ""
        while self.pos < len(self.html):
            comment += self._advance()
            if comment[4:].endswith("-->"):
                break
        if not comment[4:].endswith("-->"):
            return Token(TokenType.ERROR, comment, start_line)
        return Token(TokenType.COMMENT, comment, start_line)

    def _read_tag(self):
        start_line = self.line
        tag_name = ""
        quote = None  
        while self.pos < len(self.html):
            curr_char = self._advance()
            tag_name += curr_char
            if quote:
                if curr_char == quote:
                    quote = None          
            elif curr_char in "\"'":
                quote = curr_char        
            elif curr_char == ">":
                break
        if quote or not tag_name.endswith(">"):
            return Token(TokenType.ERROR, tag_name, start_line)
        if tag_name.upper().startswith("<!DOCTYPE"):
            return Token(TokenType.DOCTYPE, tag_name, start_line)
        is_close = tag_name.startswith("</")
        kind = TokenType.CLOSE_TAG if is_close else TokenType.OPEN_TAG
        parts = tag_name.strip("<>/ ").split()
        if not parts:
            return Token(TokenType.ERROR, tag_name, start_line)
        name = parts[0].lower()
        self_closing = tag_name.endswith("/>")
        return Token(kind, name, start_line, self_closing)
    
    def _read_text(self):
        start_line = self.line
        text = ""
        while (self.pos < len(self.html)) and (self.html[self.pos] != "<"):
            text += self._advance()
        return Token(TokenType.TEXT, text, start_line)

    def tokenize(self):
        tokens = []
        while self.pos < len(self.html):
            if self.html.startswith("<!--", self.pos):
                tokens.append(self._read_comment())
            elif self.html[self.pos] == "<":
                if self._starts_tag():
                    tokens.append(self._read_tag())
                else:
                    tokens.append(Token(TokenType.ERROR, "<", self.line))
                    self._advance()
            else:
                tokens.append(self._read_text())
        return tokens