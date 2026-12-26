"""积分计费模块 - 本地账本 + 远程 Polar/Stripe 对接点。

商业模式(已验证): CreativeClaw 模式 = 注册送100积分, $10/1000积分,
按工具调用扣费, 积分永不过期。远程部署时把 charge() 换成
Polar webhook + 用户余额查询即可, 工具层代码不用动。
"""
import hashlib
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

# 每个工具的积分消耗(定价锚点: 1积分 = $0.01)
COSTS = {
    "drama_outline": 1,
    "storyboard_kit": 2,
    "character_lock": 1,
    "video_prompt": 1,
    "render_image": 10,   # 接 fal.ai 后按模型实耗定价
    "render_video": 40,
    "subtitle_srt": 1,
    "series_outline": 2,
    "hook_variants": 1,
    "adapt_for_platform": 1,
    "story_bible": 1,
}

STORE = Path(os.environ.get("DRAMAForge_LEDGER", Path.home() / ".dramaforge" / "ledger.json"))


class Ledger:
    def __init__(self) -> None:
        self.store_path = STORE
        self.data = self._load()

    def _load(self) -> dict:
        if STORE.exists():
            try:
                return json.loads(STORE.read_text())
            except Exception:
                pass
        return {"users": {}, "log": []}

    def _save(self) -> None:
        STORE.parent.mkdir(parents=True, exist_ok=True)
        STORE.write_text(json.dumps(self.data, ensure_ascii=False, indent=2))

    def balance(self, user_id: str) -> int:
        try:
            user_id = self.resolve_user(user_id)
        except Exception:
            pass
        return self.data["users"].get(user_id, {}).get("credits", 0)

    def grant(self, user_id: str, amount: int, reason: str = "grant") -> None:
        u = self.data["users"].setdefault(user_id, {"credits": 0})
        u["credits"] += amount
        self.data["log"].append({"user": user_id, "delta": amount, "reason": reason, "ts": time.strftime("%Y-%m-%d %H:%M:%S")})
        self._save()

    def charge(self, user_id: str, tool: str) -> tuple[bool, str]:
        cost = COSTS.get(tool, 1)
        if os.environ.get("DRAMAForge_DEMO") == "1":
            return True, f"demo mode: {tool} cost {cost} credits (not charged)"
        if user_id == "demo":
            user_id = self.resolve_user("demo")
            if user_id == "demo":
                return False, "insufficient credits: buy a credit pack and set DRAMAFORGE_LICENSE_KEY (https://getdramaforge.com)"
        if self.balance(user_id) < cost:
            return False, f"insufficient credits: need {cost}, balance {self.balance(user_id)}"
        u = self.data["users"][user_id]
        u["credits"] -= cost
        self.data["log"].append({"user": user_id, "delta": -cost, "reason": tool, "ts": time.strftime("%Y-%m-%d %H:%M:%S")})
        self._save()
        return True, f"charged {cost} credits, balance {u['credits']}"



# ---------------------------------------------------------------------------
# Creem 许可证密钥（License key）交付
# 买家在 Creem 结账后会收到一串 license key（订单确认页 / 收据邮件 / 客户门户）。
# 在 MCP 客户端的环境变量里设置 DRAMAFORGE_LICENSE_KEY=<key>，
# 首次调用任意工具时自动调用 Creem /v1/licenses/activate 激活，并按产品发放积分。
# ---------------------------------------------------------------------------
CREEM_API_BASE = os.environ.get("CREEM_API_BASE", "https://api.creem.io").rstrip("/")
PRODUCT_CREDITS = {
    "prod_XuyDHQxVeP7ktoZUBfsm8": 1000,  # DramaForge Credits — 1,000 ($10)
    "prod_NB2AmYWnKE8d9jReUE3mE": 100,   # DramaForge Starter Pack — 100 free credits
    "prod_2stThmUjkbQVjNeYMmSb26": 3000,  # DramaForge Credits — 3,000 ($29)
    "prod_2ondr9uAuD9Ev6KgaTjhrj": 10000, # DramaForge Credits — 10,000 ($79)
    # 测试环境产品（用 creem_test_ key 的沙盒）
    "prod_6QstwUzZLeiYTPuSVCJmQZ": 1000,
    "prod_61FPFG5x8L9lR3GhbqCv9r": 100,
}


def _creem_post(path: str, payload: dict) -> tuple[int, dict]:
    headers = {
        "Content-Type": "application/json",
        "User-Agent": "DramaForge-MCP/1.0",
    }
    api_key = os.environ.get("CREEM_API_KEY")
    if api_key:
        headers["x-api-key"] = api_key
    req = urllib.request.Request(
        CREEM_API_BASE + path, data=json.dumps(payload).encode(), headers=headers, method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.status, json.loads(resp.read())
    except urllib.error.HTTPError as ex:
        try:
            return ex.code, json.loads(ex.read())
        except Exception:
            return ex.code, {"error": f"http {ex.code}"}
    except Exception as ex:  # network error etc.
        return 0, {"error": str(ex)}


class LicenseMixin:
    """Adds Creem license-key activation to a Ledger."""

    def _lic_state_file(self) -> Path:
        return Path(self.store_path).with_name("license_state.json")

    def _lic_state(self) -> dict:
        p = self._lic_state_file()
        if p.exists():
            try:
                return json.loads(p.read_text())
            except Exception:
                pass
        return {}

    def _lic_save(self, state: dict) -> None:
        p = self._lic_state_file()
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(state, ensure_ascii=False, indent=2))

    @staticmethod
    def license_key() -> str:
        return os.environ.get("DRAMAFORGE_LICENSE_KEY", "").strip()

    def license_uid(self) -> str | None:
        key = self.license_key()
        if not key:
            return None
        return "lic_" + hashlib.sha256(key.encode()).hexdigest()[:12]

    def ensure_license_grant(self) -> tuple[str | None, str]:
        """First-use activation of DRAMAFORGE_LICENSE_KEY: activate with Creem once and grant credits locally."""
        key = self.license_key()
        if not key:
            return None, "no license key configured"
        uid = self.license_uid()
        state = self._lic_state()
        if state.get(uid, {}).get("granted"):
            return uid, "license active"
        status, body = _creem_post("/v1/client/licenses/activate", {
            "key": key,
            "instance_name": "DramaForge MCP on " + (os.uname().nodename if hasattr(os, "uname") else "device"),
        })
        if status not in (200, 201):
            # maybe it was already activated before this state file existed -> validate instead
            vstatus, vbody = _creem_post("/v1/client/licenses/validate", {"key": key})
            if vstatus == 200 and str(vbody.get("status", "")).lower() == "active":
                return None, "license already activated on the maximum number of devices; deactivate an old device in the Creem customer portal, or keep using the device where it is active"
            return None, f"license activation failed ({status}): {str(body)[:160]}"
        pid = body.get("product_id")
        if not pid:
            product = body.get("product") or {}
            pid = product.get("id") if isinstance(product, dict) else None
        credits = PRODUCT_CREDITS.get(pid, 0)
        if credits <= 0:
            return None, f"license product {pid!r} has no credit pack mapping"
        self.grant(uid, credits, reason="license:" + str(pid))
        state[uid] = {"granted": True, "product": pid, "credits": credits}
        self._lic_save(state)
        return uid, f"license activated: +{credits} credits"

    def resolve_user(self, user_id: str) -> str:
        """Map the placeholder user id (demo) to the license identity when a license key is configured."""
        if user_id in ("", "demo", None) and self.license_key():
            uid, _msg = self.ensure_license_grant()
            if uid:
                return uid
        return user_id or "demo"


class LedgerWithLicense(LicenseMixin, Ledger):
    pass


ledger = LedgerWithLicense()
