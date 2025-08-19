
import unittest
from unittest.mock import patch, MagicMock
from src.robin.ui.app import ui_commands

class TestUi(unittest.TestCase):

    @patch('sys.exit')
    @patch('streamlit.web.cli.main')
    def test_ui_command_starts_streamlit(self, mock_st_main, mock_sys_exit):
        # This test ensures that the 'ui' command attempts to launch Streamlit
        # with the correct arguments, without actually running the UI.
        
        # Arrange
        from click.testing import CliRunner
        runner = CliRunner()

        # Act
        result = runner.invoke(ui_commands, ['--ui-port', '8502', '--ui-host', 'testhost'])

        # Assert
        self.assertEqual(result.exit_code, 0)
        mock_st_main.assert_called_once()
        
        # Check that streamlit was called with the correct arguments
        called_args = mock_st_main.call_args[0][0]
        self.assertIn('run', called_args)
        self.assertIn('--server.port=8502', called_args)
        self.assertIn('--server.address=testhost', called_args)
        
        mock_sys_exit.assert_called_once()

if __name__ == '__main__':
    unittest.main()
