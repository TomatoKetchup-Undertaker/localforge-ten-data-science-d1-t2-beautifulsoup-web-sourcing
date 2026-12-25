import unittest

from table_scraper import fetch_html, parse_tables


class TableScraperTests(unittest.TestCase):
    def test_parses_headers_rows_and_empty_cells(self):
        html = """
        <table>
          <tr><th>City</th><th>Population</th></tr>
          <tr><td>Boston</td><td>675,647</td></tr>
          <tr><td>Seattle</td><td></td></tr>
        </table>
        """
        tables = parse_tables(html)
        self.assertEqual(tables[0]["headers"], ["City", "Population"])
        self.assertEqual(tables[0]["rows"][0], {"City": "Boston", "Population": "675,647"})
        self.assertEqual(tables[0]["rows"][1]["Population"], "")

    def test_extracts_multiple_tables_and_ignores_empty_table(self):
        html = "<table></table><table><tr><th>Name</th></tr><tr><td>Ada</td></tr></table>"
        tables = parse_tables(html)
        self.assertEqual(len(tables), 1)
        self.assertEqual(tables[0]["rows"], [{"Name": "Ada"}])

    def test_rejects_empty_html(self):
        with self.assertRaisesRegex(ValueError, "non-empty"):
            parse_tables("  ")

    def test_rejects_non_web_urls_before_network_access(self):
        with self.assertRaisesRegex(ValueError, "http:// or https://"):
            fetch_html("file:///etc/passwd")

if __name__ == "__main__":
    unittest.main()
