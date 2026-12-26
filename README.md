# DramaForge MCP

**The AI short-drama production line for Claude, ChatGPT & Cursor** — genre beat engines (10 hooks + 10 cliffhangers per genre), storyboard shot lists, character locks, platform video prompts for Seedance / Kling / Veo / Runway / Sora, SRT subtitles, series plans and a persistent story bible that keeps projects consistent across chats — as an MCP server.

- Website: https://getdramaforge.com
- 30-second demo: https://getdramaforge.com/demo.html
- Official MCP Registry: `com.getdramaforge/dramaforge` (https://registry.modelcontextprotocol.io/v0/servers?search=dramaforge)
- Remote endpoint (Streamable HTTP): `https://mcp.getdramaforge.com/mcp/<LICENSE_KEY>`
- Local zip: https://getdramaforge.com/download/dramaforge-mcp.zip

> 100 free credits on the Starter Pack (no subscription). One-time credit packs: $10 = 1,000, $29 = 3,000, $79 = 10,000 — credits never expire. No account or OAuth: the license key goes in the connector URL.

## Tools

| Tool | What it does | Credits |
|---|---|---|
| `drama_outline` | One-line premise → beat sheet for six genres (revenge, hidden identity, sci-fi suspense, time loop, werewolf, CEO fate) with hooks, timing and cliffhangers | 1 |
| `storyboard_kit` | Script/outline → shot-by-shot storyboard table with prompts tuned for the chosen platform | 2 |
| `character_lock` | Character-consistency prompt kit (appearance lock + negative prompts) | 1 |
| `video_prompt` | One shot → platform-level video prompt (seedance / kling / veo / runway / sora) | 1 |
| `subtitle_srt` | Dialogue lines → ready-to-import SRT subtitles | 1 |
| `series_outline` | Premise → multi-episode series plan | 2 |
| `hook_variants` | Opening-hook A/B options | 1 |
| `adapt_for_platform` | The same shot adapted for five video platforms | 1 |
| `story_bible` | Persistent per-account story bible (premise, cast with appearance locks, continuity, last cliffhanger) that survives across chats — get/list are free | 1 |
| `credits_balance` | Current balance and price list | 0 |
| `render_image` | Render an image with your own fal.ai key (BYOK) | 10 |
| `render_video` | Render a short video clip with your own fal.ai key (BYOK) | 40 |

## Connect (remote, no install)

1. Get a license key on https://getdramaforge.com (the Starter Pack with 100 credits is $0).
2. Add this URL as a remote MCP connector in Claude.ai / Claude Desktop / Claude Code / ChatGPT / Cursor / Codex / VS Code:

```
https://mcp.getdramaforge.com/mcp/<YOUR_LICENSE_KEY>
```

3. Ask your assistant: *"Use drama_outline for a werewolf short drama about a girl who hears her alpha's thoughts, genre werewolf, 90s."* Then *"Use storyboard_kit on that outline for Kling, 8 shots."*

Claude Code CLI:

```bash
claude mcp add --transport http dramaforge "https://mcp.getdramaforge.com/mcp/<YOUR_LICENSE_KEY>"
```

## Run locally (stdio)

Requirements: Python 3.12+, [uv](https://github.com/astral-sh/uv).

```bash
uv venv --python 3.12
uv pip install "mcp>=1.0.0,<2.0.0"
DRAMAFORGE_LICENSE_KEY=<YOUR_LICENSE_KEY> uv run python server.py
```

Demo mode without credits: `DRAMAForge_DEMO=1 uv run python server.py`

Claude Desktop config (`claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "dramaforge": {
      "command": "uv",
      "args": ["--directory", "/path/to/dramaforge-mcp", "run", "python", "server.py"],
      "env": { "DRAMAFORGE_LICENSE_KEY": "<YOUR_LICENSE_KEY>" }
    }
  }
}
```

Environment variables:

| Variable | Meaning |
|---|---|
| `DRAMAFORGE_LICENSE_KEY` | Your Creem license key (validated with Creem's licence API, credits are granted per product) |
| `FAL_KEY` | Optional: your own fal.ai key for `render_image` / `render_video` (never stored) |
| `DRAMAForge_DEMO=1` | Run without charging credits |

## Files

- `server.py` — MCP server (FastMCP, stdio) with all 12 tools
- `credits.py` — credit ledger + Creem license validation/activation
- `templates.py` — genre / platform prompt templates
- `pyproject.toml`, `QUICKSTART.txt` — install helpers
- `test_smoke.py` — small smoke test

## License

Source-available for transparency and security review. All rights reserved; use of the hosted service is governed by the Terms at https://getdramaforge.com/terms.html.
