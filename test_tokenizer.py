import unittest
from models import Token, TokenType
from tokenizer import Tokenizer

def tokenize(html):
    return Tokenizer(html).tokenize()

class TestBasics(unittest.TestCase):
    def test_empty_input_gives_no_tokens(self):
        self.assertEqual(tokenize(""), [])

    def test_plain_text_only(self):
        self.assertEqual(tokenize("Hello"), [Token(TokenType.TEXT, "Hello", 1)])

    def test_simple_paragraph(self):
        self.assertEqual(
            tokenize("<p>Hi</p>"),
            [
                Token(TokenType.OPEN_TAG, "p", 1),
                Token(TokenType.TEXT, "Hi", 1),
                Token(TokenType.CLOSE_TAG, "p", 1),
            ],
        )

    def test_nested_tags(self):
        kinds = [t.kind for t in tokenize("<div><p>Hi</p></div>")]
        self.assertEqual(
            kinds,
            [
                TokenType.OPEN_TAG,
                TokenType.OPEN_TAG,
                TokenType.TEXT,
                TokenType.CLOSE_TAG,
                TokenType.CLOSE_TAG,
            ],
        )

    def test_close_tag_is_not_self_closing(self):
        self.assertEqual(tokenize("</p>"), [Token(TokenType.CLOSE_TAG, "p", 1)])

class TestSelfClosingAndAttributes(unittest.TestCase):
    def test_self_closing_tags(self):
        for html in ["<br/>", "<br />"]:
            with self.subTest(html=html):
                self.assertEqual(
                    tokenize(html), [Token(TokenType.OPEN_TAG, "br", 1, True)]
                )

    def test_void_tag_without_slash_is_not_marked_self_closing(self):
        self.assertEqual(
            tokenize("<br>"), [Token(TokenType.OPEN_TAG, "br", 1, False)]
        )

    def test_attributes_do_not_end_up_in_the_name(self):
        cases = [
            ('<div class="box">', "div"),
            ("<a href='x'>", "a"),
            ('<input type="text" name="q"/>', "input"),
        ]
        for html, name in cases:
            with self.subTest(html=html):
                tokens = tokenize(html)
                self.assertEqual(len(tokens), 1)
                self.assertEqual(tokens[0].kind, TokenType.OPEN_TAG)
                self.assertEqual(tokens[0].value, name)

    def test_self_closing_with_attributes(self):
        self.assertEqual(
            tokenize('<img src="a.png" />'),
            [Token(TokenType.OPEN_TAG, "img", 1, True)],
        )


class TestQuotedAttributes(unittest.TestCase):
    def test_greater_than_inside_double_quotes(self):
        self.assertEqual(
            tokenize('<p title="3 > 2">'), [Token(TokenType.OPEN_TAG, "p", 1)]
        )

    def test_greater_than_inside_single_quotes(self):
        self.assertEqual(
            tokenize("<p title='3 > 2'>"), [Token(TokenType.OPEN_TAG, "p", 1)]
        )

    def test_other_quote_type_inside_a_quote_is_just_text(self):
        self.assertEqual(
            tokenize("<p title=\"it's > fine\">"),
            [Token(TokenType.OPEN_TAG, "p", 1)],
        )

    def test_tokenizing_continues_after_a_quoted_greater_than(self):
        self.assertEqual(
            tokenize('<p title="3 > 2">Hi</p>'),
            [
                Token(TokenType.OPEN_TAG, "p", 1),
                Token(TokenType.TEXT, "Hi", 1),
                Token(TokenType.CLOSE_TAG, "p", 1),
            ],
        )

    def test_quoted_greater_than_with_self_closing(self):
        self.assertEqual(
            tokenize('<img alt="a > b" />'),
            [Token(TokenType.OPEN_TAG, "img", 1, True)],
        )

    def test_unclosed_quote_is_an_error(self):
        tokens = tokenize('<p title="oops>')
        self.assertEqual(tokens, [Token(TokenType.ERROR, '<p title="oops>', 1)])


class TestDoctype(unittest.TestCase):
    def test_doctype_any_case(self):
        for html in ["<!DOCTYPE html>", "<!doctype html>"]:
            with self.subTest(html=html):
                self.assertEqual(tokenize(html), [Token(TokenType.DOCTYPE, html, 1)])


class TestComments(unittest.TestCase):
    def test_simple_comment(self):
        self.assertEqual(
            tokenize("<!-- hi -->"), [Token(TokenType.COMMENT, "<!-- hi -->", 1)]
        )

    def test_comment_may_contain_greater_than(self):
        self.assertEqual(
            tokenize("<!-- a > b -->"),
            [Token(TokenType.COMMENT, "<!-- a > b -->", 1)],
        )

    def test_comment_may_contain_tags(self):
        self.assertEqual(
            tokenize("<!-- <p>hi</p> -->"),
            [Token(TokenType.COMMENT, "<!-- <p>hi</p> -->", 1)],
        )

    def test_tokenizing_continues_after_a_comment(self):
        self.assertEqual(
            tokenize("<!-- note --><p>Hi</p>"),
            [
                Token(TokenType.COMMENT, "<!-- note -->", 1),
                Token(TokenType.OPEN_TAG, "p", 1),
                Token(TokenType.TEXT, "Hi", 1),
                Token(TokenType.CLOSE_TAG, "p", 1),
            ],
        )

    def test_empty_comment_is_valid(self):
        self.assertEqual(
            tokenize("<!---->"), [Token(TokenType.COMMENT, "<!---->", 1)]
        )

    def test_opening_dashes_cannot_double_as_the_closing_dashes(self):
        for html in ["<!-->", "<!--->"]:
            with self.subTest(html=html):
                self.assertEqual(tokenize(html), [Token(TokenType.ERROR, html, 1)])

class TestMalformedMarkup(unittest.TestCase):
    def test_unclosed_tag_is_an_error(self):
        self.assertEqual(tokenize("<p"), [Token(TokenType.ERROR, "<p", 1)])

    def test_tag_with_no_name_is_an_error(self):
        self.assertEqual(tokenize("</>"), [Token(TokenType.ERROR, "</>", 1)])

    def test_empty_angle_brackets(self):
     self.assertEqual(tokenize("<>"), [
        Token(TokenType.ERROR, "<", 1),
        Token(TokenType.TEXT, ">", 1),
    ])

    def test_unclosed_comment_is_an_error(self):
        self.assertEqual(
            tokenize("<!-- never closed"),
            [Token(TokenType.ERROR, "<!-- never closed", 1)],
        )

    def test_unclosed_comment_swallows_the_rest_of_the_file(self):
        tokens = tokenize("<p>Hi</p><!-- oops <b>bold</b>")
        self.assertEqual(
            [t.kind for t in tokens],
            [
                TokenType.OPEN_TAG,
                TokenType.TEXT,
                TokenType.CLOSE_TAG,
                TokenType.ERROR,
            ],
        )

    def test_error_reports_the_line_where_it_started(self):
        tokens = tokenize("<p>\n<!-- never\nclosed\n")
        self.assertEqual(tokens[-1].kind, TokenType.ERROR)
        self.assertEqual(tokens[-1].line, 2)

class TestLineNumbers(unittest.TestCase):
    def test_line_numbers_follow_newlines(self):
        tokens = tokenize("<p>\nHi\n</p>")
        self.assertEqual([t.line for t in tokens], [1, 1, 3])

    def test_text_token_keeps_its_newlines(self):
        self.assertEqual(tokenize("<p>\nHi\n</p>")[1].value, "\nHi\n")

    def test_multiline_comment_reports_its_first_line(self):
        tokens = tokenize("<!--\nline 2\n-->\n<p>")
        self.assertEqual(
            [t.kind for t in tokens],
            [TokenType.COMMENT, TokenType.TEXT, TokenType.OPEN_TAG],
        )
        self.assertEqual([t.line for t in tokens], [1, 3, 4])

    def test_multiline_tag_reports_its_first_line(self):
        tokens = tokenize('<div\nclass="box">\n<p>')
        self.assertEqual(tokens[0], Token(TokenType.OPEN_TAG, "div", 1))
        self.assertEqual(tokens[-1], Token(TokenType.OPEN_TAG, "p", 3))

    def test_newline_inside_a_quoted_value_still_counts(self):
        tokens = tokenize('<p title="a\nb">\n<br>')
        self.assertEqual(tokens[0], Token(TokenType.OPEN_TAG, "p", 1))
        self.assertEqual(tokens[-1], Token(TokenType.OPEN_TAG, "br", 3))

class TestWholePage(unittest.TestCase):
    def test_small_page(self):
        html = "<!DOCTYPE html>\n<html>\n<body>Hi</body>\n</html>"
        tokens = tokenize(html)
        self.assertEqual(
            [t.kind for t in tokens],
            [
                TokenType.DOCTYPE,
                TokenType.TEXT,
                TokenType.OPEN_TAG,
                TokenType.TEXT,
                TokenType.OPEN_TAG,
                TokenType.TEXT,
                TokenType.CLOSE_TAG,
                TokenType.TEXT,
                TokenType.CLOSE_TAG,
            ],
        )
        open_names = [t.value for t in tokens if t.kind == TokenType.OPEN_TAG]
        self.assertEqual(open_names, ["html", "body"])
        self.assertEqual(tokens[-1].line, 4)

class TestLetterCase(unittest.TestCase):
    def test_tag_names_are_lowercased(self):
        self.assertEqual(
            tokenize("<P>Hi</P>"),
            [
                Token(TokenType.OPEN_TAG, "p", 1),
                Token(TokenType.TEXT, "Hi", 1),
                Token(TokenType.CLOSE_TAG, "p", 1),
            ],
        )

    def test_attribute_values_keep_their_case(self):
        tokens = tokenize('<DIV Class="Box">')
        self.assertEqual(tokens, [Token(TokenType.OPEN_TAG, "div", 1)])

if __name__ == "__main__":
    unittest.main()