"""DramaForge MCP - AI 短剧生产线连接器。

给 Claude / ChatGPT / Cursor 等 MCP Agent 接上一整条短剧生产流水线:
类型片节拍模板 -> 分镜表 -> 角色一致性锁定 -> 平台提示词 -> (可选)模型渲染。

运行: uv run python server.py        (stdio, 本地接入 Claude Desktop 等)
部署: 换成 streamable-http transport + Polar 积分计费即为远程版。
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
        "DramaForge: AI short-drama production pipeline. "
        "Use drama_outline to turn a premise into a beat sheet, "
        "storyboard_kit for shot lists with platform-ready video prompts, "
        "character_lock for consistency prompt kits, "
        "video_prompt for single-shot optimization, "
        "and render_image/render_video to generate media (needs FAL_KEY)."
    ),
)

# ---------- helpers ----------

def _ok(text: str) -> str:
    return text


def _genre_list() -> str:
    return ", ".join(f"{k} ({v['name']})" for k, v in GENRES.items())


def _platform_list() -> str:
    return ", ".join(f"{k} ({v['name']})" for k, v in PLATFORMS.items())


def _build_video_prompt(shot: dict, platform: str, style: str) -> str:
    p = PLATFORMS.get(platform, PLATFORMS["kling"])
    parts = [shot.get("content", ""), shot.get("camera", ""), style or ""]
    return " + ".join(x for x in parts if x) + f" [platform: {p['name']}]"


# ---------- tools ----------

@mcp.tool()
def drama_outline(premise: str, genre: str = "revenge", duration: str = "90s", episodes: int = 1, user_id: str = "demo") -> str:
    """Turn a one-line premise into a structured short-drama beat sheet with hooks, timing and cliffhangers.

    Args:
        premise: 一句话故事设定(例: 被赶出家门的赘婿其实是集团总裁)
        genre: 类型片, 可选: revenge(复仇逆袭), hidden_identity(马甲大佬), sci_fi(科幻悬疑), time_loop(时间循环), werewolf(狼人命运), ceo_fate(霸总)
        duration: 单集时长, 如 60s / 90s / 3min
        episodes: 集数(每集独立钩子)
    """
    charged, msg = ledger.charge(user_id, "drama_outline")
    if not charged:
        return msg
    g = GENRES.get(genre)
    if not g:
        return f"未知类型片 '{genre}'。可选: {_genre_list()}"
    beats = "\n".join(
        f"- **{b['beat']}** ({b['time']}): {b['goal']}" for b in g["beats"]
    )
    hooks = "\n".join(f"{i+1}. {h}" for i, h in enumerate(g["hooks"]))
    cliffs = "\n".join(f"- {c}" for c in g["cliffhangers"])
    return _ok(f"""# 短剧大纲生成指令 — {g['name']}

**设定**: {premise}
**单集时长**: {duration} | **集数**: {episodes} | **画幅**: 9:16 竖屏

## 节拍结构(严格按时间轴执行)
{beats}

## 开场钩子备选(选最强的一个)
{hooks}

## 结尾钩子库(每集必须用不同的)
{cliffs}

## 视觉风格锚点
{g['visual']}

## 执行要求
1. 基于以上节拍为每集写完整剧本: 场景描述 + 台词 + 音效提示
2. 每个钩子必须在3秒内生效, 禁止铺垫
3. 写完调用 storyboard_kit 生成分镜表
({msg})""")


@mcp.tool()
def storyboard_kit(script: str, shot_count: int = 8, platform: str = "seedance", style: str = "", user_id: str = "demo") -> str:
    """Generate a shot-by-shot storyboard table with platform-optimized video prompts.

    Args:
        script: 剧本或大纲文本
        shot_count: 分镜数量(60s短剧建议6-10个)
        platform: 目标平台, 可选: seedance, kling, veo, runway, sora
        style: 额外风格要求(可选)
    """
    charged, msg = ledger.charge(user_id, "storyboard_kit")
    if not charged:
        return msg
    p = PLATFORMS.get(platform, PLATFORMS["seedance"])
    rows = "\n".join(
        f"| {i+1} | {['特写','中景','全景','近景'][i%4]} | {p['camera_keywords'][i%len(p['camera_keywords'])]} | 3-5s | (待填: 画面内容) | (台词/音效) | (调用 video_prompt 生成) |"
        for i in range(shot_count)
    )
    return _ok(f"""# 分镜表 — 目标平台: {p['name']}

**平台语法**: {p['syntax']}
**运镜关键词**: {', '.join(p['camera_keywords'])}
**备注**: {p['notes']}

{SHOT_TABLE_HEADER}
{rows}

## 执行要求
1. 根据剧本填充每个分镜的[画面内容]与[台词/音效]
2. 每个分镜调用 video_prompt 工具生成平台优化的视频提示词
3. 首尾帧要设计成可衔接(上集尾帧=下集首帧)
({msg})""")


@mcp.tool()
def character_lock(character: str, role: str = "protagonist", user_id: str = "demo") -> str:
    """Build a character consistency prompt kit (appearance lock, wardrobe set, scene anchors).

    Args:
        character: 角色描述(外貌/气质/服装)
        role: 角色定位 protagonist / antagonist / supporting
    """
    charged, msg = ledger.charge(user_id, "character_lock")
    if not charged:
        return msg
    return _ok(f"""# 角色一致性锁定包 — {role}

**角色设定**: {character}

## 外观锁定提示词(每个镜头必带, 一字不改)
- 生成: "[角色名], [精确外貌描述: 年龄段/发型/瞳色/脸型], [标志性特征], [服装1], 9:16 vertical, cinematic lighting"
- 负向: "多余的手指, 变形面部, 服装突变, 发色改变"

## 服装/场景锚点
1. 主服装: [描述+颜色+材质] — 全集不变
2. 场景A锚点: [固定光源方向/色调/背景元素]

## 一致性策略
- 文生视频: 每个镜头提示词前缀拼接外观锁定文本
- 图生视频: 先生成角色定妆照(三视图), 作为首帧参考图
- 多镜头: 同平台同批次生成, 避免跨批次风格漂移

## 执行要求
把[占位符]替换为具体设定后, 外观锁定文本将作为所有分镜提示词的前缀。
({msg})""")


@mcp.tool()
def video_prompt(shot_desc: str, platform: str = "seedance", camera: str = "", user_id: str = "demo") -> str:
    """Optimize a single shot description into a platform-specific video generation prompt.

    Args:
        shot_desc: 镜头画面描述
        platform: 目标平台, 可选: seedance, kling, veo, runway, sora
        camera: 运镜方式(可选, 覆盖平台默认)
    """
    charged, msg = ledger.charge(user_id, "video_prompt")
    if not charged:
        return msg
    p = PLATFORMS.get(platform, PLATFORMS["seedance"])
    cam = camera or p["camera_keywords"][0]
    return _ok(f"""# 视频提示词 — {p['name']}

**原始镜头**: {shot_desc}
**运镜**: {cam}

## 优化后提示词
{shot_desc}, {cam}, {p['syntax'].split(';')[0] if ';' in p['syntax'] else p['syntax']}, 9:16 vertical, cinematic, high detail

## 平台要点
- 语法: {p['syntax']}
- 运镜备选: {', '.join(p['camera_keywords'])}
- 注意: {p['notes']}

## 执行要求
确认角色外观锁定已作为前缀拼接(见 character_lock), 再送入模型。
({msg})""")


def _fal_generate(model: str, payload: dict) -> Optional[str]:
    """Call fal.ai queue API. Returns first asset URL or None."""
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


@mcp.tool()
def render_image(prompt: str, user_id: str = "demo") -> str:
    """Generate an image from a prompt via fal.ai (needs FAL_KEY env; demo mode returns the prompt).

    Args:
        prompt: 图像提示词(记得拼接角色外观锁定前缀)
    """
    charged, msg = ledger.charge(user_id, "render_image")
    if not charged:
        return msg
    url = _fal_generate("fal-ai/flux/schnell", {"prompt": prompt, "image_size": "portrait_16_9"})
    if url and not url.startswith("fal error"):
        return f"![generated]({url})\n({msg})"
    return f"[demo] 设置 FAL_KEY 后直接出图。提示词已就绪:\n{prompt}\n({msg})"


@mcp.tool()
def render_video(prompt: str, platform: str = "seedance", user_id: str = "demo") -> str:
    """Generate a video clip (needs provider key; demo mode returns the optimized prompt).

    Args:
        prompt: 视频提示词(来自 video_prompt 工具)
        platform: 目标平台
    """
    charged, msg = ledger.charge(user_id, "render_video")
    if not charged:
        return msg
    url = _fal_generate("fal-ai/kling-video/v2/master/text-to-video", {"prompt": prompt})
    if url and not url.startswith("fal error"):
        return f"[video] {url}\n({msg})"
    return f"[demo] 设置 FAL_KEY 后直接出片。提示词已就绪:\n{prompt}\n({msg})"


@mcp.tool()
def subtitle_srt(lines: str, total_seconds: float = 60, user_id: str = "demo") -> str:
    """Turn a list of dialogue/narration lines into a ready-to-use SRT subtitle file with timings spread across the episode length. Cost: 1 credit.

    Args:
        lines: 台词/旁白, 每行一句
        total_seconds: 本集总时长(秒), 默认 60
    """
    charged, msg = ledger.charge(user_id, "subtitle_srt")
    if not charged:
        return msg
    raw = [x.strip() for x in lines.splitlines() if x.strip()]
    if not raw:
        return "没有可用台词行 (lines 为空)。"
    total = max(3.0, float(total_seconds or 60))
    per = total / len(raw)

    def ts(t: float) -> str:
        ms = max(0, int(round(t * 1000)))
        h, rem = divmod(ms, 3600000)
        m, rem = divmod(rem, 60000)
        sec, ms = divmod(rem, 1000)
        return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"

    blocks = [f"{i + 1}\n{ts(i * per)} --> {ts((i + 1) * per - 0.05)}\n{line}" for i, line in enumerate(raw)]
    return _ok("# 字幕文件 (SRT)\n\n保存下面的内容为 subtitles.srt:\n\n```srt\n" + "\n\n".join(blocks) + "\n```\n\n## 执行要求\n1. 把上面代码块存成 subtitles.srt\n2. 按最终剪辑微调时间轴, 每条字幕不超过两行\n(" + msg + ")")


@mcp.tool()
def series_outline(premise: str, genre: str = "revenge", episodes: int = 6, duration: str = "60s", user_id: str = "demo") -> str:
    """Plan a multi-episode short-drama series from one premise: per-episode hook, beat focus and cliffhanger, with a continuity thread. Cost: 2 credits.

    Args:
        premise: 一句话前提
        genre: 类型片, 可选: revenge, hidden_identity, sci_fi, time_loop, werewolf, ceo_fate
        episodes: 集数 (1-30)
        duration: 每集时长, 如 60s / 90s
    """
    charged, msg = ledger.charge(user_id, "series_outline")
    if not charged:
        return msg
    g = GENRES.get(genre)
    if not g:
        return f"未知类型片 '{genre}'。可选: {_genre_list()}"
    n = max(1, min(30, int(episodes or 6)))
    rows = []
    for i in range(n):
        hook = g["hooks"][i % len(g["hooks"])].replace("|", "/")
        cliff = g["cliffhangers"][i % len(g["cliffhangers"])].replace("|", "/")
        beat = g["beats"][i % len(g["beats"])]
        rows.append(f"| EP{i + 1} | {hook} | {beat['beat']} ({beat['time']}) | {cliff} |")
    return _ok(f"""# 系列短剧规划 — {g['name']} ({n} 集)

**设定**: {premise}
**每集时长**: {duration} | **画幅**: 9:16

| 集 | 开场钩子 | 节拍重点 | 结尾钩子 |
|---|---|---|---|
{chr(10).join(rows)}

## 连续性主线
- 第 N 集的结尾钩子必须在第 N+1 集前 15 秒内被解决或反转
- 留一个贯穿全系列的信物/地点/口头禅

## 执行要求
1. 每集用 drama_outline 展开该集节拍
2. 再用 storyboard_kit 生成分镜
3. 视觉风格锚点: {g['visual']}
({msg})""")


@mcp.tool()
def hook_variants(premise: str, genre: str = "revenge", user_id: str = "demo") -> str:
    """Generate opening-hook options (first 3 seconds) for a premise using the genre hook library, ready for A/B testing. Cost: 1 credit.

    Args:
        premise: 一句话前提或场景
        genre: 类型片, 可选: revenge, hidden_identity, sci_fi, time_loop, werewolf, ceo_fate
    """
    charged, msg = ledger.charge(user_id, "hook_variants")
    if not charged:
        return msg
    g = GENRES.get(genre)
    if not g:
        return f"未知类型片 '{genre}'。可选: {_genre_list()}"
    lst = "\n".join(f"{i + 1}. {h}" for i, h in enumerate(g["hooks"]))
    return _ok(f"""# 开场钩子备选 (前 3 秒) — {g['name']}

**设定**: {premise}

## 来自类型片钩子库
{lst}

## A/B 测试方法
1. 每个钩子写成前 3 秒的镜头: 画面 + 一句台词/字幕
2. 每个钩子单独发一条短视频测试, 其余剧情保持一致
3. 把 3 秒留存最高的版本扩成完整一集

## 执行要求
挑最强的一个钩子, 调 drama_outline 生成完整节拍表。
({msg})""")


@mcp.tool()
def adapt_for_platform(shot_desc: str, camera: str = "", user_id: str = "demo") -> str:
    """Take ONE shot description and produce optimised prompts for all five video platforms (seedance, kling, veo, runway, sora) side by side. Cost: 1 credit.

    Args:
        shot_desc: 镜头画面描述
        camera: 运镜方式(可选)
    """
    charged, msg = ledger.charge(user_id, "adapt_for_platform")
    if not charged:
        return msg
    parts = []
    for k, p in PLATFORMS.items():
        cam = camera or p["camera_keywords"][0]
        head = p["syntax"].split(";")[0] if ";" in p["syntax"] else p["syntax"]
        parts.append(f"### {p['name']}\n{shot_desc}, {cam}, {head}, 9:16 vertical, cinematic, high detail\n_(注意: {p['notes']})_")
    return _ok("# 同一镜头 · 五平台适配\n\n**原始镜头**: " + shot_desc + "\n\n" + "\n\n".join(parts) + "\n\n## 执行要求\n每个版本前都要拼接 character_lock 的外观锁定文本。\n(" + msg + ")")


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
