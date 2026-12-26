"""DramaForge MCP - AI short-drama production line connector.

Plugs Claude / ChatGPT / Cursor and any MCP client into a short-drama pipeline:
genre beat-sheet templates -> storyboard -> character consistency -> platform video
prompts -> (optional) model rendering. A persistent story bible keeps projects
consistent across chats.

Local run:  uv run python server.py      (stdio, for Claude Desktop etc.)
Remote:     Cloudflare Worker (worker/worker.src.js) - Streamable HTTP + credits.
"""
import json
import os
import urllib.request
from typing import Optional

from mcp.server.fastmcp import FastMCP

from templates import GENRES, PLATFORMS, SHOT_TABLE_HEADER
from credits import ledger, COSTS

mcp = FastMCP(
    "DramaForge",
    instructions=(
        "DramaForge: AI short-drama production line. "
        "drama_outline turns a premise into a genre beat sheet; "
        "storyboard_kit builds a shot list with platform-ready video prompts; "
        "character_lock builds consistency prompt kits; video_prompt optimises a single shot; "
        "subtitle_srt, series_outline, hook_variants and adapt_for_platform cover post and planning; "
        "story_bible persists premise / characters / continuity across sessions; "
        "render_image and render_video generate media (needs FAL_KEY)."
    ),
)


# ---------- helpers ----------

def _genre_list() -> str:
    return ", ".join(f"{k} ({v['name']})" for k, v in GENRES.items())


def _platform_list() -> str:
    return ", ".join(f"{k} ({v['name']})" for k, v in PLATFORMS.items())


def _bug(msg: str) -> str:
    return msg


def _fal_generate(model: str, payload: dict) -> Optional[str]:
    """Call fal.ai API. Returns first asset URL or None."""
    key = os.environ.get("FAL_KEY")
    if not key:
        return None
    req = urllib.request.Request(
        f"https://fal.run/{model}",
        data=json.dumps(payload).encode(),
        headers={"Authorization": f"Key {key}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read())
        for k in ("images", "video"):
            if k in data:
                v = data[k]
                if isinstance(v, list) and v:
                    return v[0].get("url") if isinstance(v[0], dict) else v[0]
                if isinstance(v, dict):
                    return v.get("url")
        return json.dumps(data)[:500]
    except Exception as e:
        return f"fal error: {e}"


# ---------- tools ----------

@mcp.tool()
def drama_outline(premise: str, genre: str = "revenge", duration: str = "90s", episodes: int = 1, user_id: str = "demo") -> str:
    """Turn a one-line premise into a structured short-drama beat sheet with hooks, timing and cliffhangers. Cost: 1 credit.

    Args:
        premise: one-line premise (e.g. a janitor is fired by the CEO - then the board finds out the company is hers)
        genre: revenge | hidden_identity | sci_fi | time_loop | werewolf | ceo_fate
        duration: episode length, e.g. 60s / 90s / 3min
        episodes: number of episodes
    """
    g = GENRES.get(genre)
    if not g:
        return f"Unknown genre '{genre}'. Options: {_genre_list()}"
    charged, msg = ledger.charge(user_id, "drama_outline")
    if not charged:
        return msg
    beats = "\n".join(f"- **{b['beat']}** ({b['time']}): {b['goal']}" for b in g["beats"])
    hooks = "\n".join(f"{i + 1}. {h}" for i, h in enumerate(g["hooks"]))
    cliffs = "\n".join(f"- {c}" for c in g["cliffhangers"])
    return (
        f"# Short-drama beat sheet - {g['name']}\n\n"
        f"**Premise**: {premise}\n"
        f"**Episode length**: {duration} | **Episodes**: {episodes} | **Aspect**: 9:16 vertical\n\n"
        f"## Beat structure (follow the timeline strictly)\n{beats}\n\n"
        f"## Opening hook options (pick the strongest)\n{hooks}\n\n"
        f"## Cliffhanger library (different one per episode)\n{cliffs}\n\n"
        f"## Visual style anchor\n{g['visual']}\n\n"
        f"## Execution rules\n"
        f"1. Write the full script for each episode from these beats: scene description + dialogue + sound cues.\n"
        f"2. Every hook must land within 3 seconds; no long setup.\n"
        f"3. After writing, call storyboard_kit to build the shot list.\n"
        f"({msg})"
    )


@mcp.tool()
def storyboard_kit(script: str, shot_count: int = 8, platform: str = "seedance", style: str = "", user_id: str = "demo") -> str:
    """Generate a shot-by-shot storyboard table with platform-optimized video prompts. Cost: 2 credits.

    Args:
        script: script or outline text
        shot_count: number of shots (6-10 for a 60s episode)
        platform: seedance | kling | veo | runway | sora
        style: extra style notes (optional)
    """
    charged, msg = ledger.charge(user_id, "storyboard_kit")
    if not charged:
        return msg
    p = PLATFORMS.get(platform, PLATFORMS["seedance"])
    n = max(1, min(40, int(shot_count or 8)))
    sizes = ["Close-up", "Medium shot", "Wide shot", "Medium close-up"]
    rows = "\n".join(
        f"| {i + 1} | {sizes[i % 4]} | {p['camera_keywords'][i % len(p['camera_keywords'])]} | 3-5s | (fill: visual) | (dialogue/SFX) | (use video_prompt) |"
        for i in range(n)
    )
    return (
        f"# Storyboard - platform: {p['name']}\n\n"
        f"**Platform grammar**: {p['syntax']}\n"
        f"**Camera keywords**: {', '.join(p['camera_keywords'])}\n"
        f"**Notes**: {p['notes']}\n"
        f"{'**Style**: ' + style + chr(10) if style else ''}\n"
        f"{SHOT_TABLE_HEADER}\n{rows}\n\n"
        f"## Execution rules\n"
        f"1. Fill every shot's [visual] and [dialogue/SFX] from the script.\n"
        f"2. Call video_prompt for each shot to get the final platform prompt.\n"
        f"3. Design first/last frames so episodes connect (episode N last frame = episode N+1 first frame).\n"
        f"({msg})"
    )


@mcp.tool()
def character_lock(character: str, role: str = "protagonist", user_id: str = "demo") -> str:
    """Build a character-consistency prompt kit (appearance lock, wardrobe set, scene anchors, negative prompts). Cost: 1 credit.

    Args:
        character: character description (look, age, vibe, outfit)
        role: protagonist | antagonist | supporting
    """
    charged, msg = ledger.charge(user_id, "character_lock")
    if not charged:
        return msg
    return (
        f"# Character consistency kit - {role}\n\n"
        f"**Character**: {character}\n\n"
        f"## Appearance lock (prepend to every shot prompt, verbatim)\n"
        f"- Positive: \"[name], [precise look: age / hairstyle / eye colour / face shape], [signature feature], [outfit], 9:16 vertical, cinematic lighting\"\n"
        f"- Negative: \"extra fingers, deformed face, clothing change, hair colour change\"\n\n"
        f"## Wardrobe / set anchors\n"
        f"1. Main outfit: [describe + colour + material] - unchanged through the episode.\n"
        f"2. Set A anchor: [fixed light direction / tone / background elements].\n\n"
        f"## Consistency strategy\n"
        f"- Text-to-video: prepend the appearance lock text to every shot prompt.\n"
        f"- Image-to-video: generate one character reference sheet first and use it as the first frame.\n"
        f"- Multi-shot: generate in one batch on the same platform to avoid style drift.\n\n"
        f"## Execution rules\n"
        f"Replace the [placeholders] with concrete details; the appearance lock then becomes the prefix for every storyboard prompt.\n"
        f"({msg})"
    )


@mcp.tool()
def video_prompt(shot_desc: str, platform: str = "seedance", camera: str = "", user_id: str = "demo") -> str:
    """Optimize one shot description into a platform-specific video generation prompt. Cost: 1 credit.

    Args:
        shot_desc: shot description
        platform: seedance | kling | veo | runway | sora
        camera: camera move (optional; overrides the platform default)
    """
    charged, msg = ledger.charge(user_id, "video_prompt")
    if not charged:
        return msg
    p = PLATFORMS.get(platform, PLATFORMS["seedance"])
    cam = camera or p["camera_keywords"][0]
    head = p["syntax"].split(";")[0] if ";" in p["syntax"] else p["syntax"]
    return (
        f"# Video prompt - {p['name']}\n\n"
        f"**Original shot**: {shot_desc}\n"
        f"**Camera**: {cam}\n\n"
        f"## Optimised prompt\n{shot_desc}, {cam}, {head}, 9:16 vertical, cinematic, high detail\n\n"
        f"## Platform notes\n"
        f"- Grammar: {p['syntax']}\n"
        f"- Camera alternatives: {', '.join(p['camera_keywords'])}\n"
        f"- Watch out: {p['notes']}\n\n"
        f"## Execution rule\n"
        f"Make sure the character appearance lock (character_lock) is prepended before sending to the model.\n"
        f"({msg})"
    )


@mcp.tool()
def subtitle_srt(lines: str, total_seconds: float = 60, user_id: str = "demo") -> str:
    """Turn a list of dialogue/narration lines into a ready-to-use SRT subtitle file with timings spread across the episode length. Cost: 1 credit.

    Args:
        lines: script lines, one per line (dialogue or narration)
        total_seconds: total episode length in seconds
    """
    raw = [x.strip() for x in lines.splitlines() if x.strip()]
    if not raw:
        return "No lines given."
    charged, msg = ledger.charge(user_id, "subtitle_srt")
    if not charged:
        return msg
    total = max(3.0, float(total_seconds or 60))
    per = total / len(raw)

    def ts(t: float) -> str:
        ms = max(0, int(round(t * 1000)))
        h, rem = divmod(ms, 3600000)
        m, rem = divmod(rem, 60000)
        sec, ms = divmod(rem, 1000)
        return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"

    blocks = [f"{i + 1}\n{ts(i * per)} --> {ts((i + 1) * per - 0.05)}\n{line}" for i, line in enumerate(raw)]
    return (
        "# Subtitle file (SRT)\n\nSave the block below as subtitles.srt:\n\n```srt\n"
        + "\n".join(blocks)
        + "\n```\n\n## Execution rules\n1. Copy the block into a file named subtitles.srt.\n2. Adjust timings to the final cut if needed; keep each cue under two lines.\n("
        + msg
        + ")"
    )


@mcp.tool()
def series_outline(premise: str, genre: str = "revenge", episodes: int = 6, duration: str = "60s", user_id: str = "demo") -> str:
    """Plan a multi-episode short-drama series from one premise: per-episode hook, beat focus and cliffhanger, with a continuity thread. Cost: 2 credits.

    Args:
        premise: one-line premise
        genre: revenge | hidden_identity | sci_fi | time_loop | werewolf | ceo_fate
        episodes: number of episodes (1-30)
        duration: length of each episode, e.g. 60s / 90s
    """
    g = GENRES.get(genre)
    if not g:
        return f"Unknown genre '{genre}'. Options: {_genre_list()}"
    charged, msg = ledger.charge(user_id, "series_outline")
    if not charged:
        return msg
    n = max(1, min(30, int(episodes or 6)))
    rows = []
    for i in range(n):
        hook = g["hooks"][i % len(g["hooks"])].replace("|", "/")
        cliff = g["cliffhangers"][i % len(g["cliffhangers"])].replace("|", "/")
        beat = g["beats"][i % len(g["beats"])]
        rows.append(f"| EP{i + 1} | {hook} | {beat['beat']} ({beat['time']}) | {cliff} |")
    return (
        f"# Series plan - {g['name']} ({n} episodes)\n\n"
        f"**Premise**: {premise}\n"
        f"**Episode length**: {duration} | **Aspect**: 9:16\n\n"
        f"| Episode | Opening hook | Beat focus | Cliffhanger |\n|---|---|---|---|\n"
        + "\n".join(rows)
        + f"\n\n## Continuity thread\n"
        f"- Episode N cliffhanger must be resolved (or twisted) in the first 15 seconds of episode N+1.\n"
        f"- Keep one recurring prop / place / phrase as the series signature.\n\n"
        f"## Execution rules\n"
        f"1. For each episode, call drama_outline with that episode's premise to expand the beats.\n"
        f"2. Then call storyboard_kit for the shot list.\n"
        f"3. Visual style anchor: {g['visual']}\n"
        f"({msg})"
    )


@mcp.tool()
def hook_variants(premise: str, genre: str = "revenge", user_id: str = "demo") -> str:
    """Generate opening-hook options (first 3 seconds) for a premise using the genre hook library, ready for A/B testing. Cost: 1 credit.

    Args:
        premise: one-line premise or scene idea
        genre: revenge | hidden_identity | sci_fi | time_loop | werewolf | ceo_fate
    """
    g = GENRES.get(genre)
    if not g:
        return f"Unknown genre '{genre}'. Options: {_genre_list()}"
    charged, msg = ledger.charge(user_id, "hook_variants")
    if not charged:
        return msg
    lst = "\n".join(f"{i + 1}. {h}" for i, h in enumerate(g["hooks"]))
    return (
        f"# Opening hook options (first 3 seconds) - {g['name']}\n\n"
        f"**Premise**: {premise}\n\n"
        f"## From the genre hook library\n{lst}\n\n"
        f"## A/B test instructions\n"
        f"1. Write each hook as the first 3-second shot: visual + one line of dialogue/subtitle.\n"
        f"2. Post each as a separate short clip; keep the rest of the episode identical.\n"
        f"3. Scale the version with the highest 3-second retention.\n\n"
        f"## Execution rules\n"
        f"Pick the strongest hook for the episode, then call drama_outline to build the full beat sheet.\n"
        f"({msg})"
    )


@mcp.tool()
def adapt_for_platform(shot_desc: str, camera: str = "", user_id: str = "demo") -> str:
    """Take ONE shot description and produce optimised prompts for all five video platforms (seedance, kling, veo, runway, sora) side by side. Cost: 1 credit.

    Args:
        shot_desc: shot description
        camera: camera move (optional)
    """
    charged, msg = ledger.charge(user_id, "adapt_for_platform")
    if not charged:
        return msg
    parts = []
    for k, p in PLATFORMS.items():
        cam = camera or p["camera_keywords"][0]
        head = p["syntax"].split(";")[0] if ";" in p["syntax"] else p["syntax"]
        parts.append(f"### {p['name']}\n{shot_desc}, {cam}, {head}, 9:16 vertical, cinematic, high detail\n_(watch out: {p['notes']})_")
    return (
        "# Same shot adapted for five platforms\n\n**Original shot**: "
        + shot_desc
        + "\n\n"
        + "\n\n".join(parts)
        + "\n\n## Execution rule\nPrepend the character appearance lock (character_lock) to every version before generating.\n("
        + msg
        + ")"
    )


def _render_bible(b: dict) -> str:
    out = []
    if b.get("premise"):
        out.append(f"**Premise**: {b['premise']}")
    if b.get("genre"):
        out.append(f"**Genre**: {b['genre']}")
    if b.get("setting"):
        out.append(f"**Setting / visual anchors**: {b['setting']}")
    if b.get("characters"):
        out.append(f"**Characters (appearance locks)**:\n{b['characters']}")
    if b.get("continuity"):
        out.append(f"**Continuity notes**:\n{b['continuity']}")
    if b.get("last_cliffhanger"):
        out.append(f"**Last cliffhanger (next episode must pay this off)**: {b['last_cliffhanger']}")
    import time as _t
    out.append(f"_Updated {_t.strftime('%Y-%m-%d', _t.localtime(b.get('updated') or b.get('created') or _t.time()))}_")
    return "\n\n".join(out)


@mcp.tool()
def story_bible(action: str = "get", project: str = "main", premise: str = "", genre: str = "", characters: str = "", setting: str = "", continuity: str = "", last_cliffhanger: str = "", user_id: str = "demo") -> str:
    """Persistent per-account story bible that survives across chats and sessions. Save premise, genre, characters (with appearance locks), world/visual anchors, continuity notes and the last cliffhanger; read them back from any conversation. Actions: save | get | list | delete. Cost: 1 credit for save/delete; get and list are free.

    Args:
        action: save | get | list | delete
        project: project name (default: main)
        premise: one-line premise
        genre: revenge | hidden_identity | sci_fi | time_loop | werewolf | ceo_fate
        characters: characters with appearance locks / wardrobe anchors
        setting: world and visual anchors
        continuity: continuity notes: props, secrets planted, promises made
        last_cliffhanger: cliffhanger the next episode must pay off
    """
    action = (action or "get").lower()
    msg = ""
    if action in ("save", "delete"):
        charged, msg = ledger.charge(user_id, "story_bible")
        if not charged:
            return msg
    bibles = ledger.data.setdefault("bibles", {})
    book = bibles.setdefault(user_id, {})
    project = (project or "main").strip()[:60] or "main"
    if action == "list":
        if not book:
            return 'No story bibles yet. Call story_bible with action="save" to create one.'
        rows = [f"- **{n}** ({b.get('genre') or 'genre not set'}): {b.get('premise') or 'no premise yet'}" for n, b in book.items()]
        return f"# Story bibles ({len(book)})\n" + "\n".join(rows)
    if action == "get":
        b = book.get(project)
        if not b:
            return f"No story bible named '{project}'. Use action=\"save\" to create it, or action=\"list\" to see existing ones."
        return f"# Story bible - {project}\n\n" + _render_bible(b)
    if action == "delete":
        if project not in book:
            raise ValueError(f"No story bible named '{project}'.")
        del book[project]
        ledger._save()
        return f"Deleted story bible '{project}'.\n({msg})"
    if action == "save":
        if project not in book and len(book) >= 8:
            raise ValueError('Story bible limit reached (8 projects per license). Delete one with action="delete" first.')
        import time as _t
        b = book.get(project, {"created": _t.time()})
        for k, v in (("premise", premise), ("genre", genre), ("characters", characters), ("setting", setting), ("continuity", continuity), ("last_cliffhanger", last_cliffhanger)):
            if v and str(v).strip():
                b[k] = str(v)[:1500]
        b["updated"] = _t.time()
        book[project] = b
        ledger._save()
        return (
            f"# Story bible saved - {project}\n\n" + _render_bible(b)
            + f"\n\nRead it back from any session with story_bible(action=\"get\", project=\"{project}\").\n({msg})"
        )
    raise ValueError(f"Unknown action '{action}'. Use save | get | list | delete.")


@mcp.tool()
def credits_balance(user_id: str = "demo") -> str:
    """Show your DramaForge credit balance and the price list. Free (0 credits)."""
    return (
        f"Balance: {ledger.balance(user_id)} credits.\n"
        f"Price list: drama_outline 1, storyboard_kit 2, character_lock 1, video_prompt 1, subtitle_srt 1, series_outline 2, hook_variants 1, adapt_for_platform 1, story_bible 1 (get/list free), render_image 10 (BYOK FAL_KEY), render_video 40 (BYOK FAL_KEY)."
    )


@mcp.tool()
def render_image(prompt: str, user_id: str = "demo") -> str:
    """Generate an image from a prompt via fal.ai (needs FAL_KEY env; demo mode returns the prompt). Cost: 10 credits.

    Args:
        prompt: image prompt (include the character appearance lock prefix)
    """
    charged, msg = ledger.charge(user_id, "render_image")
    if not charged:
        return msg
    url = _fal_generate("fal-ai/flux/schnell", {"prompt": prompt, "image_size": "portrait_16_9"})
    if url and not url.startswith("fal error"):
        return f"![generated]({url})\n({msg})"
    return f"[demo] Set FAL_KEY to render directly. Prompt is ready:\n{prompt}\n({msg})"


@mcp.tool()
def render_video(prompt: str, platform: str = "seedance", user_id: str = "demo") -> str:
    """Generate a short video clip via fal.ai (needs FAL_KEY env; demo mode returns the prompt). Cost: 40 credits.

    Args:
        prompt: video prompt (from video_prompt tool)
        platform: target platform (informational)
    """
    charged, msg = ledger.charge(user_id, "render_video")
    if not charged:
        return msg
    url = _fal_generate("fal-ai/kling-video/v2/master/text-to-video", {"prompt": prompt})
    if url and not url.startswith("fal error"):
        return f"[video] {url}\n({msg})"
    return f"[demo] Set FAL_KEY to render directly. Prompt is ready:\n{prompt}\n({msg})"


def cli() -> None:
    """Run the server. Set DRAMA_TRANSPORT=streamable-http for remote mode."""
    import sys

    transport = os.environ.get("DRAMA_TRANSPORT", "stdio")
    if transport == "streamable-http":
        host = os.environ.get("DRAMA_HOST", "0.0.0.0")
        port = int(os.environ.get("DRAMA_PORT", "8300"))
        path = os.environ.get("DRAMA_PATH", "/mcp")
        print(f"DramaForge remote server on http://{host}:{port}{path}", file=sys.stderr)
        mcp.settings.host = host
        mcp.settings.port = port
        mcp.run(transport="streamable-http")
    else:
        mcp.run(transport="stdio")


if __name__ == "__main__":
    cli()
