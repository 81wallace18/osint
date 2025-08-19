# Documentation

## Usage

This document provides a more detailed guide on how to use Robin, covering both the Command-Line Interface (CLI) and the Web User Interface (UI).

---

### Configuration

Before running Robin, you need to configure the necessary API keys for the Large Language Models (LLMs) you intend to use.

1.  **Create a `.env` file:** In the root of the `robin_refactored` directory, create a file named `.env`.
2.  **Copy from example:** You can copy the contents from `.env.example` as a template.
3.  **Add your keys:** Open the `.env` file and paste your API keys:

    ```
    OPENAI_API_KEY="sk-...
    GOOGLE_API_KEY="AIzaSy..."
    ANTHROPIC_API_KEY="sk-ant-...
    ```

Robin will automatically load these keys when it starts.

---

### CLI Mode

The CLI is the primary way to run Robin for automated and scripted investigations.

**Command Structure:**

```bash
python main.py cli [OPTIONS]
```

**Options:**

*   `--model, -m TEXT`: **(Required)** Select the LLM model to use. 
    *   Choices: `gpt4o`, `gpt-4.1`, `claude-3-5-sonnet-latest`, `llama3.1`, `gemini-2.5-flash`.
*   `--query, -q TEXT`: **(Required)** The dark web search query you want to investigate.
*   `--threads, -t INTEGER`: The number of concurrent threads to use for scraping web pages. Default is `5`.
*   `--output, -o TEXT`: The filename for the final intelligence summary. If not provided, a timestamped filename like `summary_2025-08-19_12-30-00.md` is automatically generated.

**Example Workflows:**

1.  **Simple Query:**
    *   Run a basic investigation for "solarwinds breach" using the default GPT-4o model.
    ```bash
    python main.py cli -m gpt4o -q "solarwinds breach"
    ```

2.  **Using a Different Model and More Threads:**
    *   Investigate "log4j vulnerabilities" using Claude 3.5 Sonnet with 10 threads for faster scraping.
    ```bash
    python main.py cli --model claude-3-5-sonnet-latest --query "log4j vulnerabilities" --threads 10
    ```

3.  **Saving the Output to a Specific File:**
    *   Run an investigation and save the report to `fin7_ttp_report.md`.
    ```bash
    python main.py cli -q "FIN7 group TTPs" -o fin7_ttp_report
    ```

---

### Web UI Mode

The Web UI provides an interactive, user-friendly interface for running investigations.

**Launching the UI:**

To start the web server, run the following command:

```bash
python main.py ui --ui-host 0.0.0.0 --ui-port 8501
```

*   `--ui-host`: The host address to bind the server to. Use `0.0.0.0` to make it accessible on your local network.
*   `--ui-port`: The port to run the server on.

Once launched, open your web browser and navigate to `http://localhost:8501` (or the host and port you specified).

**Using the Interface:**

1.  **Select Model:** Choose your desired LLM from the dropdown menu.
2.  **Enter Query:** Type your search query into the text box.
3.  **Run Investigation:** Click the "Run Investigation" button.
4.  **View Results:** Robin will show its progress and display the final summary directly in the web interface.
