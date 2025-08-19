import click
from .. import config
from yaspin import yaspin
from datetime import datetime
from ..core.scrape import scrape_multiple
from ..core.search import search_dark_web
from ..core.llm import get_llm, refine_query, filter_results, generate_summary
from ..core.sensitive_data import analyze_sensitive_data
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


@click.command()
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
@click.option(
    "--scan-credentials",
    is_flag=True,
    help="Enable scanning for leaked credentials (email, username, password).",
)
@click.option(
    "--scan-personal-data",
    is_flag=True,
    help="Enable scanning for personal data (name, CPF, RG, address, phone).",
)
@click.option(
    "--scan-credit-cards",
    is_flag=True,
    help="Enable scanning for credit card information.",
)
@click.option(
    "--scan-companies",
    type=str,
    help="Comma-separated list of company names to scan for mentions.",
)
@click.option(
    "--scan-db-dumps",
    is_flag=True,
    help="Enable scanning for database dumps.",
)
@click.option(
    "--scan-keywords",
    type=str,
    help="Comma-separated list of specific keywords to scan for.",
)
def sensitive_scan(
    model,
    query,
    threads,
    output,
    scan_credentials,
    scan_personal_data,
    scan_credit_cards,
    scan_companies,
    scan_db_dumps,
    scan_keywords,
):
    """Run Robin in sensitive data analysis mode."""
    click.echo(f"Starting sensitive data scan for query: '{query}'")
    selected_model = _get_llm_model_choice(model) # Use the helper function
    llm = get_llm(selected_model)

    with yaspin(text="Processing search and scraping...", color="cyan") as sp:
        refined_query = refine_query(llm, query)
        search_results = search_dark_web(
            refined_query.replace(" ", "+"), max_workers=threads
        )
        search_filtered = filter_results(llm, refined_query, search_results)
        scraped_results = scrape_multiple(search_filtered, max_workers=threads)
        sp.ok("✔ Search and scraping complete.")

    # Generate the intelligence summary (existing functionality)
    summary = generate_summary(llm, query, scraped_results)

    # Perform sensitive data analysis if flags are set
    sensitive_analysis_results = {}
    if scan_credentials or scan_personal_data or scan_credit_cards or scan_companies or scan_db_dumps or scan_keywords:
        click.echo("\n[INFO] Performing sensitive data analysis...")
        sensitive_analysis_results = analyze_sensitive_data(
            llm, # LLM instance passed, though not used in current regex functions
            scraped_results,
            scan_credentials,
            scan_personal_data,
            scan_credit_cards,
            [c.strip() for c in scan_companies.split(',')] if scan_companies else [],
            scan_db_dumps,
            [k.strip() for k in scan_keywords.split(',')] if scan_keywords else [],
        )
        click.echo("[INFO] Sensitive data analysis complete.")

    # Save or print the summary and sensitive data analysis
    if not output:
        now = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = f"sensitive_summary_{now}.md"
    else:
        filename = output + ".md"

    with open(filename, "w", encoding="utf-8") as f:
        f.write(f"# Robin Sensitive Data Analysis Report\n\n")
        f.write(f"## Input Query: {query}\n\n")
        f.write(f"## Intelligence Summary (from original analysis):\n\n")
        f.write(summary)

        if sensitive_analysis_results:
            f.write("\n\n---\n\n## Sensitive Data Findings:\n\n")
            for category, findings in sensitive_analysis_results.items():
                f.write(f"### {category}:\n")
                if findings:
                    for finding in findings:
                        f.write(f"- {finding}\n")
                else:
                    f.write("  No findings.\n")
        click.echo(f"\n\n[OUTPUT] Sensitive intelligence summary saved to {filename}")
