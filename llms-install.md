# DramaForge MCP - install instructions for AI agents (Cline, Claude Code, Cursor, Codex)

DramaForge MCP is an AI short-drama production line: genre beat sheets, shot-by-shot storyboards with platform video prompts (Seedance / Kling / Veo / Runway / Sora), character-consistency prompt kits, SRT subtitles, series plans, hook A/B variants and platform adaptation.

## Option A - Remote MCP (recommended, no install)

1. Get a license key: open https://getdramaforge.com and claim the free Starter Pack (100 credits, $0). The license key is shown on the confirmation page and emailed to you (format XXXXX-XXXXX-XXXXX-XXXXX-XXXXX).
2. Configure a Streamable HTTP MCP server pointing at:

   https://mcp.getdramaforge.com/mcp/<LICENSE_KEY>

   Cline (cline_mcp_settings.json):
   {
     "mcpServers": {
       "dramaforge": {
         "type": "streamableHttp",
         "url": "https://mcp.getdramaforge.com/mcp/<LICENSE_KEY>"
       }
     }
   }

   Claude Code CLI:
   claude mcp add --transport http dramaforge "https://mcp.getdramaforge.com/mcp/<LICENSE_KEY>"

3. Verify: ask the agent to call credits_balance (0 credits). It should return the credit balance.

## Option B - Local stdio server

Requirements: Python 3.12+ and uv (https://github.com/astral-sh/uv).

   uv venv --python 3.12
   uv pip install "mcp>=1.0.0,<2.0.0"
   DRAMAForge_DEMO=1 uv run python server.py   # demo mode, no credits needed

Cline config:
   {
     "mcpServers": {
       "dramaforge": {
         "command": "uv",
         "args": ["--directory", "<ABSOLUTE_PATH_TO_THIS_REPO>", "run", "python", "server.py"],
         "env": { "DRAMAFORGE_LICENSE_KEY": "<LICENSE_KEY>" }
       }
     }
   }

Use DRAMAForge_DEMO=1 instead of a license key to test without credits.

## Quick test prompt after setup

"Use drama_outline for a werewolf short drama about a girl who hears her alpha's thoughts, genre werewolf, 90s. Then use storyboard_kit on that outline for Kling, 6 shots."
