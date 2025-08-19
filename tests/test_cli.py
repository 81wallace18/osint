
import unittest
from unittest.mock import patch
from click.testing import CliRunner
from src.robin.cli.commands import cli_commands

class TestCli(unittest.TestCase):

    @patch('src.robin.cli.commands.run_cli')
    def test_cli_command_invocation(self, mock_run_cli):
        # Arrange
        runner = CliRunner()
        
        # Act
        result = runner.invoke(cli_commands, [
            '--model', 'gpt4o',
            '--query', 'test query',
            '--threads', '10'
        ])

        # Assert
        self.assertEqual(result.exit_code, 0)
        mock_run_cli.assert_called_once()
        
        # Check that run_cli was called with an object containing the correct args
        args = mock_run_cli.call_args[0][0]
        self.assertEqual(args.model, 'gpt4o')
        self.assertEqual(args.query, 'test query')
        self.assertEqual(args.threads, 10)

if __name__ == '__main__':
    unittest.main()
