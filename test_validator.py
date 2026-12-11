import unittest
from tokenizer import Tokenizer
from validator import validate

PAGE = "<!DOCTYPE html>\n<html>\n<head></head>\n<body>\n{}\n</body>\n</html>"

def check(html):
    return validate(Tokenizer(html).tokenize())


def in_body(content):
    return check(PAGE.format(content))


class TestValidPages(unittest.TestCase):
    def test_minimal_page(self):
        result = check("<!DOCTYPE html><html><head></head><body></body></html>")
        self.assertTrue(result.is_valid)
        self.assertIsNone(result.error_line)

    def test_text_directly_inside_body(self):
        self.assertTrue(in_body("Hello").is_valid)

    def test_text_inside_nested_elements(self):
        self.assertTrue(in_body("<div><p>Hi <b>there</b></p></div>").is_valid)

    def test_text_inside_an_element_within_head(self):
        html = "<!DOCTYPE html><html><head><title>Hi</title></head><body></body></html>"
        self.assertTrue(check(html).is_valid)

    def test_comments_and_whitespace_around_root_and_between_children(self):
        html = (
            "<!-- top -->\n<!DOCTYPE html>\n<!-- a -->\n"
            "<html>\n<!-- b -->\n<head></head>\n<!-- c -->\n<body></body>\n"
            "<!-- d -->\n</html>\n<!-- end -->\n"
        )
        self.assertTrue(check(html).is_valid)

    def test_letter_case_is_ignored(self):
        html = "<!doctype HTML><HTML><HEAD></HEAD><BODY><P>Hi</p></BODY></html>"
        self.assertTrue(check(html).is_valid)

    def test_void_elements_in_either_form(self):
        self.assertTrue(in_body("<p>a<br>b<br/>c<br /></p><hr><img src='a.png'>").is_valid)
        self.assertTrue(in_body("<input type='text'>").is_valid)

    def test_void_elements_in_head(self):
        html = (
            "<!DOCTYPE html><html><head><meta charset='utf-8'>"
            "<link rel='x' href='y'></head><body></body></html>"
        )
        self.assertTrue(check(html).is_valid)

    def test_greater_than_inside_a_quoted_attribute(self):
        self.assertTrue(in_body('<p title="3 > 2">ok</p>').is_valid)

    def test_escaped_less_than_in_text(self):
        self.assertTrue(in_body("<p>3 &lt; 4</p>").is_valid)

class TestNesting(unittest.TestCase):
    def test_mismatched_close_tag(self):
        result = in_body("<p><em>Hi</p>")
        self.assertFalse(result.is_valid)
        self.assertEqual(result.message, "Expected </em>, found </p>")
        self.assertEqual(result.error_line, 5)

    def test_close_tag_that_was_never_opened(self):
        html = PAGE.format("") + "\n</p>"
        result = check(html)
        self.assertEqual(result.message, "Unexpected </p>, it was never opened")
        self.assertEqual(result.error_line, 8)

    def test_unclosed_tag_reports_its_opening_line(self):
        result = check("<!DOCTYPE html>\n<html>\n<head></head>\n<body>")
        self.assertEqual(result.message, "Unclosed <body>")
        self.assertEqual(result.error_line, 4)

    def test_unclosed_inner_tag_is_caught_when_the_parent_closes(self):
        result = in_body("<div>\nHi")
        self.assertEqual(result.message, "Expected </div>, found </body>")
        self.assertEqual(result.error_line, 7)

    def test_closing_tag_for_a_void_element(self):
        result = in_body("<br></br>")
        self.assertFalse(result.is_valid)
        self.assertEqual(result.message, "</br> is not allowed, br is a void element")
        self.assertEqual(result.error_line, 5)

    def test_ordinary_element_cannot_self_close(self):
        result = check("<!DOCTYPE html>\n<html>\n<head></head>\n<body><div /></body></html>")
        self.assertEqual(result.message, "Expected </div>, found </body>")
        self.assertEqual(result.error_line, 4)


class TestDoctype(unittest.TestCase):
    def test_empty_input(self):
        result = check("")
        self.assertEqual(result.message, "Missing <!DOCTYPE html>")
        self.assertEqual(result.error_line, 1)

    def test_missing_doctype(self):
        result = check("<html>\n<head></head><body></body></html>")
        self.assertEqual(result.message, "Missing <!DOCTYPE html> before <html>")
        self.assertEqual(result.error_line, 1)

    def test_second_doctype(self):
        result = check("<!DOCTYPE html>\n<!DOCTYPE html>\n<html></html>")
        self.assertEqual(result.message, "Only one <!DOCTYPE html> is allowed")
        self.assertEqual(result.error_line, 2)

    def test_doctype_inside_the_page(self):
        result = in_body("<!DOCTYPE html>")
        self.assertEqual(result.message, "Only one <!DOCTYPE html> is allowed")
        self.assertEqual(result.error_line, 5)

    def test_wrong_doctype(self):
        for html in ["<!DOCTYPE xhtml><html></html>", "<!DOCTYPE><html></html>"]:
            with self.subTest(html=html):
                result = check(html)
                self.assertEqual(result.message, "The doctype must be <!DOCTYPE html>")

    def test_text_before_the_doctype(self):
        result = check("\nHello\n<!DOCTYPE html><html></html>")
        self.assertEqual(result.message, "Text is not allowed outside <html>")
        self.assertEqual(result.error_line, 2)


class TestRootAndChildren(unittest.TestCase):
    def test_doctype_without_html(self):
        result = check("<!DOCTYPE html>\n<p>Hi</p>")
        self.assertEqual(result.message, "Expected <html>, found <p>")
        self.assertEqual(result.error_line, 2)

    def test_only_a_doctype(self):
        result = check("<!DOCTYPE html>")
        self.assertEqual(result.message, "Missing <html> root")

    def test_second_html_root(self):
        html = PAGE.format("") + "\n<html></html>"
        result = check(html)
        self.assertEqual(result.message, "Only one <html> root is allowed")
        self.assertEqual(result.error_line, 8)

    def test_element_after_the_root(self):
        result = check(PAGE.format("") + "\n<p>Hi</p>")
        self.assertEqual(result.message, "Unexpected <p> after </html>")
        self.assertEqual(result.error_line, 8)

    def test_text_after_the_root(self):
        result = check(PAGE.format("") + "\nbye")
        self.assertEqual(result.message, "Text is not allowed outside <html>")
        self.assertEqual(result.error_line, 8)

    def test_body_before_head(self):
        result = check("<!DOCTYPE html>\n<html>\n<body></body>\n<head></head></html>")
        self.assertEqual(result.message, "Expected <head>, found <body>")
        self.assertEqual(result.error_line, 3)

    def test_missing_head(self):
        result = check("<!DOCTYPE html>\n<html>\n<body></body></html>")
        self.assertEqual(result.message, "Expected <head>, found <body>")

    def test_missing_body(self):
        result = check("<!DOCTYPE html>\n<html>\n<head></head>\n</html>")
        self.assertEqual(result.message, "<html> is missing its <body>")
        self.assertEqual(result.error_line, 4)

    def test_empty_html(self):
        result = check("<!DOCTYPE html>\n<html>\n</html>")
        self.assertEqual(result.message, "<html> is missing its <head>")

    def test_duplicate_head(self):
        result = check("<!DOCTYPE html><html><head></head>\n<head></head><body></body></html>")
        self.assertEqual(result.message, "Expected <body>, found <head>")
        self.assertEqual(result.error_line, 2)

    def test_duplicate_body(self):
        html = "<!DOCTYPE html><html><head></head><body></body>\n<body></body></html>"
        result = check(html)
        self.assertEqual(
            result.message,
            "<body> is not allowed here, <html> already has <head> and <body>",
        )
        self.assertEqual(result.error_line, 2)

    def test_other_element_directly_inside_html(self):
        result = check("<!DOCTYPE html><html>\n<div></div><head></head><body></body></html>")
        self.assertEqual(result.message, "Expected <head>, found <div>")
        self.assertEqual(result.error_line, 2)

    def test_void_element_directly_inside_html(self):
        result = check("<!DOCTYPE html><html><meta><head></head><body></body></html>")
        self.assertEqual(result.message, "Expected <head>, found <meta>")

    def test_text_directly_inside_html(self):
        result = check("<!DOCTYPE html><html>\nhello\n<head></head><body></body></html>")
        self.assertEqual(result.message, "Text is not allowed directly inside <html>")
        self.assertEqual(result.error_line, 2)

    def test_text_directly_inside_head(self):
        result = check("<!DOCTYPE html><html><head>\n\ntext</head><body></body></html>")
        self.assertEqual(result.message, "Text is not allowed directly inside <head>")
        self.assertEqual(result.error_line, 3)

    def test_structural_tags_cannot_be_nested_in_the_body(self):
        for tag in ["head", "body"]:
            with self.subTest(tag=tag):
                result = in_body(f"<{tag}></{tag}>")
                self.assertEqual(result.message, f"<{tag}> is not allowed here")
                self.assertEqual(result.error_line, 5)

    def test_html_cannot_be_nested_in_the_body(self):
        result = in_body("<html></html>")
        self.assertEqual(result.message, "Only one <html> root is allowed")


class TestTokenizerErrors(unittest.TestCase):
    def test_unclosed_comment(self):
        result = in_body("<!-- oops")
        self.assertEqual(result.message, "Unclosed comment")
        self.assertEqual(result.error_line, 5)

    def test_unescaped_less_than(self):
        result = in_body("a < b")
        self.assertEqual(result.message, "Unescaped '<' in text, write it as &lt;")
        self.assertEqual(result.error_line, 5)

    def test_unfinished_tag_at_the_end_of_the_file(self):
        result = check("<!DOCTYPE html>\n<html>\n<head></head>\n<body>\n<p")
        self.assertEqual(result.message, "Malformed tag: <p")
        self.assertEqual(result.error_line, 5)

    def test_first_problem_wins(self):
        result = in_body("<p><em>Hi</p>\n<!-- never closed")
        self.assertEqual(result.message, "Expected </em>, found </p>")

if __name__ == "__main__":
    unittest.main()