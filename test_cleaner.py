import unittest

from cleaner import ModernCodeCleaner


class CleanerLogicTests(unittest.TestCase):
    def setUp(self):
        self.cleaner = ModernCodeCleaner.__new__(ModernCodeCleaner)

    def clean(self, text, mode):
        return self.cleaner.clean_standard_logic(text, mode)

    def test_python_keeps_hash_inside_strings(self):
        source = 'value = "# keep"  # remove\n'
        self.assertEqual(self.clean(source, "PYTHON"), 'value = "# keep"  \n')

    def test_python_keeps_hash_inside_f_strings(self):
        source = 'value = f"# keep {1}"  # remove\n'
        self.assertEqual(self.clean(source, "PYTHON"), 'value = f"# keep {1}"  \n')

    def test_c_style_keeps_url_and_template_literal(self):
        source = 'const url = "https://example.com";\nconst tpl = `// keep`; // remove\n'
        expected = 'const url = "https://example.com";\nconst tpl = `// keep`; \n'
        self.assertEqual(self.clean(source, "C_STYLE"), expected)

    def test_c_style_removes_block_comments(self):
        source = "int a = 1; /* remove */ int b = 2;\n"
        self.assertEqual(self.clean(source, "C_STYLE"), "int a = 1;  int b = 2;\n")

    def test_php_removes_hash_comments_but_keeps_hash_strings(self):
        source = '$value = "# keep"; # remove\n'
        self.assertEqual(self.clean(source, "PHP"), '$value = "# keep"; \n')

    def test_sql_keeps_comment_markers_inside_quotes(self):
        source = 'SELECT "-- keep", \'-- keep\'; -- remove\n'
        self.assertEqual(self.clean(source, "SQL"), 'SELECT "-- keep", \'-- keep\'; \n')

    def test_css_keeps_comment_markers_inside_strings(self):
        source = 'a { background: url("/* keep */"); /* remove */ color: red; }'
        self.assertEqual(self.clean(source, "CSS"), 'a { background: url("/* keep */");  color: red; }')

    def test_html_cleans_script_and_style_blocks(self):
        source = '<style>a{/* remove */color:red}</style><script>const x="// keep";// remove</script>'
        expected = '<style>a{color:red}</style><script>const x="// keep";</script>'
        self.assertEqual(self.cleaner.clean_html_logic(source), expected)


if __name__ == "__main__":
    unittest.main()
