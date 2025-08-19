
import unittest
from unittest.mock import patch, MagicMock
from src.robin.core import llm, scrape, search

class TestCore(unittest.TestCase):

    @patch('src.robin.core.llm.get_llm')
    def test_refine_query(self, mock_get_llm):
        # Arrange
        mock_llm_instance = MagicMock()
        mock_llm_instance.invoke.return_value = "refined test query"
        mock_get_llm.return_value = mock_llm_instance

        # Act
        result = llm.refine_query(mock_llm_instance, "test query")

        # Assert
        self.assertEqual(result, "refined test query")
        mock_llm_instance.invoke.assert_called_once()

    @patch('src.robin.core.llm.get_llm')
    def test_filter_results(self, mock_get_llm):
        # Arrange
        mock_llm_instance = MagicMock()
        mock_llm_instance.invoke.return_value = "1, 2"
        mock_get_llm.return_value = mock_llm_instance
        
        search_results = [
            {'link': 'http://example.com/1', 'title': 'Result 1'},
            {'link': 'http://example.com/2', 'title': 'Result 2'},
            {'link': 'http://example.com/3', 'title': 'Result 3'},
        ]

        # Act
        result = llm.filter_results(mock_llm_instance, "query", search_results)

        # Assert
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]['title'], 'Result 1')
        self.assertEqual(result[1]['title'], 'Result 2')

    @patch('requests.get')
    def test_scrape_single_success(self, mock_get):
        # Arrange
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = "<html><body>Test Content</body></html>"
        mock_get.return_value = mock_response
        
        url_data = {'link': 'http://example.com', 'title': 'Test Title'}

        # Act
        url, content = scrape.scrape_single(url_data)

        # Assert
        self.assertEqual(url, 'http://example.com')
        self.assertIn("Test Title", content)
        self.assertIn("Test Content", content)

    @patch('requests.get')
    def test_scrape_single_failure(self, mock_get):
        # Arrange
        mock_get.side_effect = requests.exceptions.RequestException("Test Error")
        
        url_data = {'link': 'http://example.com', 'title': 'Test Title'}

        # Act
        url, content = scrape.scrape_single(url_data)

        # Assert
        self.assertEqual(url, 'http://example.com')
        self.assertEqual(content, 'Test Title')

    @patch('src.robin.core.search.ThreadPoolExecutor')
    def test_search_dark_web(self, mock_executor):
        # This is a simplified test to ensure the function runs without error
        # A more comprehensive test would mock the futures and results
        # Arrange
        mock_future = MagicMock()
        mock_future.result.return_value = [{'link': 'http://a.onion', 'title': 'Result A'}]
        
        mock_executor.return_value.__enter__.return_value.submit.return_value = mock_future
        
        # Act
        results = search.search_dark_web("test query")

        # Assert
        self.assertIsInstance(results, list)
        # In a real scenario with mocked futures, we would assert the content
        
if __name__ == '__main__':
    unittest.main()
