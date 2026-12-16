# LangChain Multi-Agent Research System

A research assistant that combines web search, page extraction, and language-model writing and review in a Streamlit app. Enter a topic to generate a structured report with source links and critic feedback.

## Features

- Search the web for relevant material with Tavily.
- Extract readable page content using Trafilatura, Readability, and BeautifulSoup.
- Generate a structured research report with a Groq-hosted language model.
- Review the report and return a score, strengths, and suggestions.
- View intermediate results and download the report as Markdown.
- Run the research pipeline from the command line as well as through the UI.

## Technology

- **Python** — application language
- **Streamlit** — web interface
- **LangChain** — agent, tool, and prompt orchestration
- **Groq API** — OpenAI-compatible chat-completion endpoint, using `openai/gpt-oss-120b`
- **Tavily** — web search
- **Requests, Trafilatura, readability-lxml, BeautifulSoup, and lxml** — page fetching and content extraction
- **python-dotenv** — local environment-variable loading

The complete dependency list is in [`requirements.txt`](requirements.txt).

## Architecture

The workflow has four stages:

```mermaid
flowchart LR
    U[Research topic] --> S[Tavily web search]
    S --> R[Reader agent selects a result and extracts page content]
    R --> W[Writer chain drafts a structured report]
    W --> C[Critic chain reviews and scores the report]
    S -. search results .-> W
    R -. extracted content .-> W
    W --> O[Report and critic feedback]
```

In the Streamlit app, the search tool is invoked directly; the reader agent then chooses a result URL and uses the scraping tool. The command-line pipeline in `src/pipelines/pipeline.py` uses a LangChain search agent for the search stage. Both entry points share the writer and critic chains.

## Requirements

- Python 3.11 (recommended; the original setup instructions target this version)
- A [Groq API key](https://console.groq.com/keys)
- A [Tavily API key](https://app.tavily.com/)

## Installation

1. Clone the repository and enter its directory:

   ```bash
   git clone https://github.com/suman-sr/LangChain-Multi-Agent-Research-System.git
   cd LangChain-Multi-Agent-Research-System
   ```

2. Create and activate a virtual environment:

   **Windows (PowerShell):**

   ```powershell
   py -3.11 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   **macOS / Linux:**

   ```bash
   python3.11 -m venv .venv
   source .venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. Create a `.env` file in the project root and add your API keys:

   ```dotenv
   GROQ_API_KEY=your_groq_api_key
   TAVILY_API_KEY=your_tavily_api_key
   ```

   Keep `.env` private; it is ignored by Git. Do not commit API keys.

## Run the application

Start the Streamlit interface from the project root:

```bash
streamlit run app.py
```

Open the local URL printed by Streamlit, enter a research topic, and select **Run Research Pipeline**. The app displays search results, extracted content, the generated report, and reviewer feedback. Use **Download Report** to save the report as a Markdown file.

To run the command-line pipeline instead:

```bash
python main.py
```

The CLI currently runs the sample topic defined in `main.py`. Change that value in the file to research another topic.

## Project layout

```text
.
├── app.py                  # Streamlit user interface
├── main.py                 # Command-line example
├── requirements.txt        # Python dependencies
└── src/
    ├── agents/
    │   └── agents.py       # Search/reader agents and writer/critic chains
    ├── pipelines/
    │   └── pipeline.py     # Command-line research workflow
    └── tools/
        └── tools.py        # Tavily search and web-page extraction tools
```

## Contributing

Contributions are welcome. Open an issue to discuss a bug or proposed change, then submit a pull request with a clear description and any relevant test or verification details. Keep API keys and other secrets out of commits.

## License

This project is distributed under the Apache License 2.0. See [`LICENSE`](LICENSE) for details.
