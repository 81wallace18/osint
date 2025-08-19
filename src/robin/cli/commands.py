import click
from .. import config
from yaspin import yaspin
from datetime import datetime
from ..core.scrape import scrape_multiple
from ..core.search import search_dark_web
from ..core.llm import get_llm, refine_query, filter_results, generate_summary
from ..config.llm_config import LLM_PROVIDERS, ALL_LLM_MODELS # New import


def _get_llm_model_choice(model_arg: str | None) -> str:
    """
    Handles interactive LLM model selection if not provided via CLI argument.
    Allows selection by number.
    """
    if model_arg and model_arg in ALL_LLM_MODELS:
        return model_arg

    click.echo("\nLLM model not specified or invalid. Please select a model:")

    # Present providers first
    provider_options = list(LLM_PROVIDERS.keys())
    for i, provider in enumerate(provider_options):
        click.echo(f"{i+1}. {provider.capitalize()}")

    provider_index = click.prompt(
        "Select an LLM provider by number",
        type=click.IntRange(1, len(provider_options))
    )
    provider_choice = provider_options[provider_index - 1]

    # Present models for the chosen provider
    models_for_provider = LLM_PROVIDERS[provider_choice]["models"]
    if not models_for_provider:
        click.echo(f"No models available for {provider_choice}.")
        return _get_llm_model_choice(None) # Restart selection

    click.echo(f"\nSelect a model from {provider_choice.capitalize()}:")
    for i, model_name in enumerate(models_for_provider):
        click.echo(f"{i+1}. {model_name}")

    model_index = click.prompt(
        "Select a model by number",
        type=click.IntRange(1, len(models_for_provider))
    )
    model_choice = models_for_provider[model_index - 1]

    # Check for API keys if required
    required_keys = LLM_PROVIDERS[provider_choice].get("config_keys", [])
    for key in required_keys:
        if not getattr(config, key, None):
            click.echo(f"Warning: {key} is not set in your environment variables or .env file. "
                       f"The selected model ({model_choice}) may not work without it.")
            # Optionally, could prompt user to enter it or exit. For now, just warn.

    return model_choice

choice


@click.command() # Changed from @robin.command()
@click.option(
    "--model",
    "-m",
    type=str, # Changed to str, will handle choice dynamically
    help="Select LLM model to use (e.g., gpt4o, claude-3-5-sonnet-latest, llama3.1, gemini-2.5-flash). "
         "If not provided, an interactive selection will be presented.",
)
@click.option(
    "--query", "-q", required=True, type=str, help="Dark web search query"
)
@click.option(
    "--threads",
    "-t",
    default=5,
    show_default=True,
    type=int,
    help="Number of threads to use for scraping (Default: 5)",
)
@click.option(
    "--output",
    "-o",
    type=str,
    help="Filename to save the final intelligence summary. If not provided, a filename based on the current date and time is used.",
)
def cli_commands(model, query, threads, output):
    """Run Robin in CLI mode.\n
    Example commands:\n
    - robin -m gpt4o -q "ransomware payments" -t 12\n
    - robin --model claude-3-5-sonnet-latest --query "sensitive credentials exposure" --threads 8 --output filename\n
    - robin -m llama3.1 -q "zero days"\n
    """
    selected_model = _get_llm_model_choice(model)
    llm = get_llm(selected_model)

    # Show spinner while processing the query
    with yaspin(text="Processing...", color="cyan") as sp:
        refined_query = refine_query(llm, query)

        search_results = search_dark_web(
            refined_query.replace(" ", "+"), max_workers=threads
        )

        print(f"DEBUG: Chamando filter_results com {len(search_results)} resultados.")
        search_filtered = filter_results(llm, refined_query, search_results)

        scraped_results = scrape_multiple(search_filtered, max_workers=threads)
        sp.ok("✔")

    # Generate the intelligence summary.
    summary = generate_summary(llm, query, scraped_results)

    # Save or print the summary
    if not output:
        now = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = f"summary_{now}.md"
    else:
        filename = output + ".md"

    with open(filename, "w", encoding="utf-8") as f:
        f.write(summary)
        click.echo(f"\n\n[OUTPUT] Final intelligence summary saved to {filename}")
