# MATPS - Modular AI Tooling Protocol Server

A custom Python MCP (Model Context Protocol) server that exposes modular AI tools and prompt resources to external LLM agents like Claude Desktop. Enables structured function invocation, text analysis, and automated workflows through a standardized protocol layer.

## Architecture

```
Claude Desktop / LLM Agent
        |
    MCP Protocol (stdio)
        |
   MATPS Server (server.py)
        |
   Tool Modules (/tools)
   ├── text_analyzer.py    - Readability metrics, Flesch-Kincaid scoring
   ├── summarizer.py       - Extractive text summarization
   ├── sentiment.py        - Lexicon-based sentiment detection
   ├── entity_extractor.py - Named entity extraction (NER)
   ├── code_reviewer.py    - Static code analysis for Python/JS/Java
   ├── json_transformer.py - JSON flattening, filtering, reformatting
   ├── regex_helper.py     - Regex testing with match positions
   └── file_inspector.py   - File metadata and encoding detection
```

## Tools

| Tool | Description |
|------|-------------|
| `analyze_text` | Readability metrics: word count, sentence count, Flesch-Kincaid grade, vocabulary richness |
| `summarize_text` | Extractive summarization using TF-weighted sentence scoring with positional bias |
| `detect_sentiment` | Lexicon-based sentiment analysis with negation handling and intensifier support |
| `extract_entities` | Named entity extraction: persons, organizations, locations, emails, URLs, dates, money |
| `review_code` | Static code review for Python, JavaScript, and Java with severity scoring |
| `transform_json` | JSON operations: flatten nested structures, extract keys/values, pretty-print, minify |
| `regex_match` | Regex testing with full match details, group captures, and position tracking |
| `inspect_file` | File metadata: size, type, encoding, line count, permissions |

## Prompt Resources

The server exposes workflow templates as MCP resources:

- **Text Analysis Prompt** (`matps://prompts/analysis`) - Chains analyze_text, detect_sentiment, extract_entities, and summarize_text into a structured report
- **Code Review Prompt** (`matps://prompts/review`) - Chains review_code, analyze_text, and regex_match for comprehensive code review

## Setup

### Prerequisites
- Python 3.10+
- Claude Desktop (or any MCP-compatible client)

### Installation

```bash
git clone https://github.com/ajaysathyarapu/matps.git
cd matps
pip install -r requirements.txt
```

### Claude Desktop Configuration

Add to your Claude Desktop config (`~/Library/Application Support/Claude/claude_desktop_config.json` on macOS):

```json
{
  "mcpServers": {
    "matps": {
      "command": "python",
      "args": ["server.py"],
      "cwd": "/absolute/path/to/matps"
    }
  }
}
```

Restart Claude Desktop after updating the config.

## Usage

Once connected, Claude Desktop will have access to all 8 tools. Example interactions:

**Text Analysis:**
> "Analyze the readability of this paragraph..."

Claude will call `analyze_text` and return Flesch-Kincaid grade, reading level, vocabulary richness, etc.

**Code Review:**
> "Review this Python function for issues..."

Claude will call `review_code` and return a scored report with line-level issues, severity ratings, and suggestions.

**Chained Workflows:**
> "Give me a full analysis of this document - readability, sentiment, key entities, and a summary"

Claude will chain multiple tools using the prompt resource templates.

## Design Decisions

- **No external API dependencies**: All tools run locally using rule-based and statistical methods. No API keys needed, no network calls, no latency.
- **Modular architecture**: Each tool is a standalone Python module. Adding a new tool requires: (1) create a module in `/tools`, (2) register it in `server.py`'s TOOLS dict.
- **Stdio transport**: Uses MCP's stdio transport for Claude Desktop integration. No HTTP server to manage.

## Testing

```bash
# Run individual tools directly
python -c "from tools.text_analyzer import analyze_text; print(analyze_text('Hello world, this is a test.'))"

python -c "from tools.sentiment import detect_sentiment; print(detect_sentiment('This product is absolutely amazing and works great!'))"

python -c "from tools.code_reviewer import review_code; print(review_code('def foo(x=[]):\n  print(x)', 'python'))"
```

## License

MIT
