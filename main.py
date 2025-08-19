import click
from src.robin import config
from src.robin.cli.commands import cli_commands
from src.robin.ui.app import ui_commands


@click.group()
@click.version_option()
def robin():
    """Robin: AI-Powered Dark Web OSINT Tool."""
    pass

# Register the CLI commands
robin.add_command(cli_commands, name="cli")

# Register the UI commands
robin.add_command(ui_commands, name="ui")


if __name__ == "__main__":
    robin()
