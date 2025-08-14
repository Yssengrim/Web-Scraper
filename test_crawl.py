import unittest
from unittest.mock import patch
from crawl import normalize_url, get_urls_from_html, crawl_page


class TestCrawl(unittest.TestCase):
    def test_normalize_url(self):
        input_url = "https://blog.boot.dev/path"
        actual = normalize_url(input_url)
        expected = "blog.boot.dev/path"
        self.assertEqual(actual, expected)

    def test_normalize_url_root_path(self):
        input_url = "https://blog.boot.dev"
        expected = "blog.boot.dev/"
        actual = normalize_url(input_url)
        self.assertEqual(actual, expected)
    
    def test_normalize_url_with_query(self):
        input_url = "https://blog.boot.dev/path?query=string&another=value"
        expected = "blog.boot.dev/path" # What should it be without the query?
        actual = normalize_url(input_url)
        self.assertEqual(actual, expected)

    def test_normalize_url_with_fragment(self):
        input_url = "https://blog.boot.dev/path#some-section"
        expected = "blog.boot.dev/path" # What should it be without the fragment?
        actual = normalize_url(input_url)
        self.assertEqual(actual, expected)
    
    def test_get_urls_from_html_absolute(self):
        input_url = "https://blog.boot.dev"
        input_body = '<html><body><a href="https://blog.boot.dev"><span>Boot.dev></span></a></body></html>'
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://blog.boot.dev"]
        self.assertEqual(actual, expected)

    def test_get_urls_from_html_relative(self):
        input_url = "https://blog.boot.dev"
        input_body = '<html><body><a href="/path"><span>Go to path</span></a></body></html>'
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://blog.boot.dev/path"]
        self.assertEqual(actual, expected)

    def test_get_urls_from_html_multiple(self):
        input_url = "https://blog.boot.dev"
        input_body = '<html><body><a href="https://blog.boot.dev/path1">Link 1</a><a href="/path2">Link 2</a></body></html>'
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://blog.boot.dev/path1", "https://blog.boot.dev/path2"]
        self.assertEqual(actual, expected)

    
    @patch('crawl.get_html')
    def test_crawl_page_single_page_no_links(self, mock_get_html):
        base_url = "https://example.com"
        mock_get_html.return_value = "<html><body><h1>Hello</h1></body></html>"
        
        result = crawl_page(base_url)
        
        expected = {"example.com": 1}
        self.assertEqual(result, expected)

    @patch('crawl.get_html')
    def test_crawl_page_different_domain(self, mock_get_html):
        base_url = "https://example.com"
        current_url = "https://different.com"
        
        result = crawl_page(base_url, current_url)
        
        expected = {}
        self.assertEqual(result, expected)
        mock_get_html.assert_not_called()

    @patch('crawl.get_html')
    def test_crawl_page_with_internal_link(self, mock_get_html):
    # Test that it finds and recursively crawls internal links
        base_url = "https://example.com"
    
        def mock_get_html_side_effect(url):
            if url == "https://example.com":
                return '<html><body><a href="/page2">Internal Link</a></body></html>'
            elif url == "https://example.com/page2":
                return '<html><body><h1>Page 2 content</h1></body></html>'  # No links
            return '<html><body></body></html>'
    
        mock_get_html.side_effect = mock_get_html_side_effect
    
        result = crawl_page(base_url)
    
        expected = {"example.com": 1, "example.com/page2": 1}
        self.assertEqual(result, expected)

if __name__ == "__main__":
    unittest.main()