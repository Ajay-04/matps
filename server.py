"""
MATPS - Modular AI Tooling Protocol Server
A custom MCP server exposing modular AI tools to LLM agents via the Model Context Protocol.
"""

import json
import sys
import logging
from typing import Any
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent, Resource

from tools.text_analyzer import analyze_text
from tools.summarizer import summarize_text
from tools.sentiment import detect_sentiment
from tools.entity_extractor import extract_entities
from tools.code_reviewer import review_code
from tools.json_transformer import transform_json
from tools.regex_helper import regex_match
from tools.file_inspector import inspect_file

logging.basicConfig(level=logging.INFO, stream=sys.stderr)
logger = logging.getLogger("matps")

app = Server("matps")

TOOLS = {
    "analyze_text": {
        "description": "Analyze text for readability metrics, word count, sentence count, average word length, and reading level.",
        "schema": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "The text to analyze"}
            },
            "required": ["text"]
        },
        "handler": analyze_text
    },
    "summarize_text": {
        "description": "Generate a concise summary of the provided text, extracting key points and main ideas.",
        "schema": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "The text to summarize"},
                "max_sentences": {"type": "integer", "description": "Maximum sentences in summary", "default": 3}
            },
            "required": ["text"]
        },
        "handler": summarize_text
    },
    "detect_sentiment": {
        "description": "Detect the sentiment of text, returning polarity (positive/negative/neutral) and confidence scores.",
        "schema": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "The text to analyze for sentiment"}
            },
            "required": ["text"]
        },
        "handler": detect_sentiment
    },
    "extract_entities": {
        "description": "Extract named entities (people, organizations, locations, dates, emails, URLs) from text.",
        "schema": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "The text to extract entities from"}
            },
            "required": ["text"]
        },
        "handler": extract_entities
    },
    "review_code": {
        "description": "Review a code snippet for common issues, style problems, and potential bugs.",
        "schema": {
            "type": "object",
            "properties": {
                "code": {"type": "string", "description": "The code snippet to review"},
                "language": {"type": "string", "description": "Programming language (python, javascript, java)", "default": "python"}
            },
            "required": ["code"]
        },
        "handler": review_code
    },
    "transform_json": {
        "description": "Transform JSON data by flattening nested structures, filtering keys, or reformatting.",
        "schema": {
            "type": "object",
            "properties": {
                "data": {"type": "string", "description": "JSON string to transform"},
                "operation": {"type": "string", "enum": ["flatten", "keys", "values", "pretty", "minify"], "description": "Transformation operation"}
            },
            "required": ["data", "operation"]
        },
        "handler": transform_json
    },
    "regex_match": {
        "description": "Test a regex pattern against text and return all matches with positions.",
        "schema": {
            "type": "object",
            "properties": {
                "pattern": {"type": "string", "description": "Regular expression pattern"},
                "text": {"type": "string", "description": "Text to match against"},
                "flags": {"type": "string", "description": "Regex flags (i=ignorecase, m=multiline, s=dotall)", "default": ""}
            },
            "required": ["pattern", "text"]
        },
        "handler": regex_match
    },
    "inspect_file": {
        "description": "Inspect a file path and return metadata including size, type, line count, and encoding.",
        "schema": {
            "type": "object",
            "properties": {
                "filepath": {"type": "string", "description": "Path to the file to inspect"}
            },
            "required": ["filepath"]
        },
        "handler": inspect_file
    }
}


@app.list_tools()
async def list_tools() -> list[Tool]:
    """Return all available tools."""
    return [
        Tool(
            name=name,
            description=config["description"],
            inputSchema=config["schema"]
        )
        for name, config in TOOLS.items()
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    """Dispatch tool calls to their handlers."""
    if name not in TOOLS:
        return [TextContent(type="text", text=f"Error: Unknown tool '{name}'")]

    try:
        handler = TOOLS[name]["handler"]
        result = handler(**arguments)
        if isinstance(result, dict):
            result = json.dumps(result, indent=2)
        return [TextContent(type="text", text=str(result))]
    except Exception as e:
        logger.error(f"Tool '{name}' failed: {e}")
        return [TextContent(type="text", text=f"Error executing '{name}': {str(e)}")]


@app.list_resources()
async def list_resources() -> list[Resource]:
    """Expose prompt templates as resources."""
    return [
        Resource(
            uri="matps://prompts/analysis",
            name="Text Analysis Prompt",
            description="Template for comprehensive text analysis workflow",
            mimeType="text/plain"
        ),
        Resource(
            uri="matps://prompts/review",
            name="Code Review Prompt",
            description="Template for structured code review workflow",
            mimeType="text/plain"
        )
    ]


@app.read_resource()
async def read_resource(uri: str) -> str:
    """Return prompt template content."""
    templates = {
        "matps://prompts/analysis": (
            "Workflow: Comprehensive Text Analysis\n"
            "1. Run analyze_text to get readability metrics\n"
            "2. Run detect_sentiment to understand tone\n"
            "3. Run extract_entities to identify key entities\n"
            "4. Run summarize_text to generate a summary\n"
            "5. Combine results into a structured report"
        ),
        "matps://prompts/review": (
            "Workflow: Code Review\n"
            "1. Run review_code to identify issues\n"
            "2. Run analyze_text on docstrings for clarity\n"
            "3. Run regex_match to check for common antipatterns\n"
            "4. Compile findings into actionable feedback"
        )
    }
    if uri in templates:
        return templates[uri]
    raise ValueError(f"Unknown resource: {uri}")


async def main():
    """Run the MCP server over stdio."""
    logger.info("Starting MATPS server...")
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
