import asyncio
import os
import subprocess
import logging
from typing import Dict, Any, Optional
from agents.mcp import MCPServerStdio

logger = logging.getLogger(__name__)

# Check if Google OAuth credentials are set
GOOGLE_OAUTH_CREDENTIALS = os.getenv("GOOGLE_OAUTH_CREDENTIALS")

if not GOOGLE_OAUTH_CREDENTIALS:
    logger.warning("GOOGLE_OAUTH_CREDENTIALS environment variable not set. Google Calendar functionality will not work.")
    logger.info("To set up Google Calendar:")
    logger.info("1. Follow the setup instructions at: https://github.com/nspady/google-calendar-mcp")
    logger.info("2. Set GOOGLE_OAUTH_CREDENTIALS environment variable to your credentials file path")
    logger.info("3. Example: export GOOGLE_OAUTH_CREDENTIALS='/path/to/your/gcp-oauth.keys.json'")

# Create MCPServerStdio instance for the framework
google_calendar_mcp_server = MCPServerStdio(
    params={
        "command": "npx",
        "args": ["@cocal/google-calendar-mcp"],
        "env": {
            "GOOGLE_OAUTH_CREDENTIALS": GOOGLE_OAUTH_CREDENTIALS or "",
        } if GOOGLE_OAUTH_CREDENTIALS else {}
    },
    name="google_calendar_mcp_server",
)

def main():
    """
    This function is called by the MCP servers loader.
    For stdio-based MCP servers, we don't need to start anything here
    as the MCPServerStdio will handle the subprocess management.
    """
    logger.info("Google Calendar MCP Server configured")
    if GOOGLE_OAUTH_CREDENTIALS:
        logger.info(f"Using credentials file: {GOOGLE_OAUTH_CREDENTIALS}")
    else:
        logger.warning("No credentials configured - Google Calendar will not work")
    return None 