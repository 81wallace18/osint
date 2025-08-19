import click
import sys, os

# Use streamlit's internet CLI entrypoint
from streamlit.web import cli as stcli


@click.command() # Changed from @robin.command()
@click.option(
    "--ui-port",
    default=8501,
    show_default=True,
    type=int,
    help="Port for the Streamlit UI",
)
@click.option(
    "--ui-host",
    default="localhost",
    show_default=True,
    type=str,
    help="Host for the Streamlit UI",
)
def ui_commands(ui_port, ui_host): # Renamed from ui
    """Run Robin in Web UI mode."""
    # When PyInstaller one-file, data files live in _MEIPASS
    if getattr(sys, "frozen", False):
        base = sys._MEIPASS
    else:
        # This path needs to be relative to where main.py is executed,
        # which is the root of robin_refactored.
        # So, the path to the Streamlit app is src/robin/ui/app.py
        base = os.path.dirname(os.path.abspath(__file__))
        # Navigate up to src/robin/ui and then to the app.py
        ui_script = os.path.join(base, "app.py")


    # Build sys.argv
    sys.argv = [
        "streamlit",
        "run",
        ui_script,
        f"--server.port={ui_port}",
        f"--server.address={ui_host}",
        "--global.developmentMode=false",
    ]
    # This will never return until streamlit exits
    sys.exit(stcli.main())