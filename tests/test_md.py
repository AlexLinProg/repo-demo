import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import md  # noqa: E402


class RenderTest(unittest.TestCase):
    def test_heading_and_paragraph(self):
        out = md.render("# Привет\n\nпервая\nвторая строка")
        self.assertIn("<h1>Привет</h1>", out)
        self.assertIn("<p>первая вторая строка</p>", out)

    def test_code_block_is_escaped(self):
        out = md.render("```bash\necho <b>\n```")
        self.assertIn('<pre><code class="lang-bash">echo &lt;b&gt;</code></pre>', out)

    def test_lists(self):
        out = md.render("- a\n- b\n\n1. x\n2. y")
        self.assertIn("<ul><li>a</li><li>b</li></ul>", out)
        self.assertIn("<ol><li>x</li><li>y</li></ol>", out)

    def test_inline(self):
        out = md.inline("**жирный** и *курсив* и `a*b*c`")
        self.assertIn("<strong>жирный</strong>", out)
        self.assertIn("<em>курсив</em>", out)
        self.assertIn("<code>a*b*c</code>", out)

    def test_link_and_query(self):
        out = md.inline("[тут](https://example.com/?a=1&b=2)")
        self.assertEqual(out, '<a href="https://example.com/?a=1&amp;b=2">тут</a>')

    def test_js_link_is_dropped(self):
        out = md.inline("[x](javascript:alert)")
        self.assertIn('href="#"', out)

    def test_image(self):
        out = md.inline("![экран](shots/main.png)")
        self.assertIn('<img src="shots/main.png" alt="экран"', out)

    def test_html_is_escaped(self):
        self.assertNotIn("<script>", md.render("<script>alert(1)</script>"))


if __name__ == "__main__":
    unittest.main()
