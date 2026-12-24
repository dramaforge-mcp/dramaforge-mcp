"""DramaForge 模板库 - 类型片节拍模板 + 各视频平台提示词公式。

这是产品的核心资产: 经过验证的短剧叙事结构 + 各平台提示词工程,
让任何 Agent 一键获得专业级短剧生产线。模板持续更新本身就是
复购理由(参考 CreativeClaw: 新模型发布 = 自动内容营销)。
"""

# ============ 类型片节拍模板 ============
GENRES = {
    "revenge": {
        "name": "复仇逆袭 (Revenge)",
        "hooks": [
            "反差钩: 开场3秒主角跪地狼狈, 下一秒身份揭示 — 权力落差即钩子",
            "冷开场: 葬礼/婚礼上的异常事件(死者睁眼、新娘消失), 3秒内制造疑问",
            "倒计时钩: 字幕弹出'距协议签署还有24小时' + 主角狂奔画面",
        ],
        "beats": [
            {"beat": "Hook", "time": "0-3s", "goal": "最强反差画面+悬念台词, 禁止任何铺垫"},
            {"beat": "Setup", "time": "3-15s", "goal": "交代身份落差与压迫来源, 埋下一个可反转的细节"},
            {"beat": "Escalation", "time": "15-45s", "goal": "压迫升级至顶点, 主角隐忍, 埋2个反转伏笔"},
            {"beat": "Twist", "time": "45-70s", "goal": "身份/证据/盟友三重反转之一爆发"},
            {"beat": "Cliffhanger", "time": "70-90s", "goal": "反转刚生效立刻切断, 留下集钩子(新敌人登场/秘密暴露一半)"},
        ],
        "cliffhangers": [
            "神秘电话响起: '你以为赢了? 十年前那场车祸……'",
            "证据袋打开, 里面是主角自己的照片",
            "反派微笑摘下伪装 — 是主角最信任的人",
        ],
        "visual": "高对比度打光, 冷暖对撞(蓝橙); 都市夜景/玻璃幕墙/雨夜; 竖屏9:16",
    },
    "hidden_identity": {
        "name": "马甲大佬 (Hidden Identity)",
        "hooks": [
            "打脸前奏: 众人嘲笑'废物赘婿', 镜头切到他藏起的黑色车队",
            "误认钩: 保洁阿姨其实是集团主席, 新员工欺压'临时工'",
            "道具钩: 不起眼的打火机一按, 全场大佬起立",
        ],
        "beats": [
            {"beat": "Hook", "time": "0-3s", "goal": "羞辱/轻视场面直达顶点, 激起观众情绪"},
            {"beat": "Setup", "time": "3-15s", "goal": "建立误解: 所有人都看错主角身份"},
            {"beat": "Escalation", "time": "15-45s", "goal": "压迫升级, 一个关键信物若隐若现"},
            {"beat": "Twist", "time": "45-70s", "goal": "信物/电话/车标揭示真实身份, 全场表情反转"},
            {"beat": "Cliffhanger", "time": "70-90s", "goal": "揭示刚完成, 更大人物登场或电话响起"},
        ],
        "cliffhangers": [
            "集团总裁冒雨赶到: '少爷, 您终于肯回来了'",
            "反派还在嚣张, 门外传来: '巧了, 我也是'",
            "主角接起电话, 只说了一个字: '来'",
        ],
        "visual": "宴会场/写字楼大堂/地下车库; 金色暖光vs冷蓝; 竖屏9:16",
    },
    "sci_fi": {
        "name": "科幻悬疑 (Sci-Fi Suspense)",
        "hooks": [
            "规则钩: 字幕'全球倒计时: 距离记忆清除还有72小时'",
            "异常钩: 主角发现镜子里的自己动作慢0.5秒",
            "数字钩: 每个人头顶浮现倒计时, 只有主角的是无穷大",
        ],
        "beats": [
            {"beat": "Hook", "time": "0-3s", "goal": "一个违反常识的画面/规则直接砸出"},
            {"beat": "Setup", "time": "3-15s", "goal": "建立世界观规则, 用视觉不用旁白"},
            {"beat": "Escalation", "time": "15-45s", "goal": "规则开始出现漏洞, 主角成为唯一察觉者"},
            {"beat": "Twist", "time": "45-70s", "goal": "规则被推翻 — 真相更黑暗"},
            {"beat": "Cliffhanger", "time": "70-90s", "goal": "主角发现自己是规则的一部分"},
        ],
        "cliffhangers": [
            "主角醒来, 全世界的人都在看他笑",
            "AI声音: '第4392次模拟, 这次他发现了'",
            "倒计时归零, 但什么都没发生 — 除了主角消失了",
        ],
        "visual": "冷青色调/霓虹紫; 赛博都市雨夜; 竖屏9:16, 大量特写",
    },
    "time_loop": {
        "name": "时间循环 (Time Loop)",
        "hooks": [
            "重复钩: 同一句台词第三次响起, 主角直接打断",
            "物件钩: 每次循环主角口袋多一张便签, 字迹是他自己的",
        ],
        "beats": [
            {"beat": "Hook", "time": "0-3s", "goal": "第一次循环的失败/死亡直接展示"},
            {"beat": "Setup", "time": "3-15s", "goal": "建立循环规则与代价"},
            {"beat": "Escalation", "time": "15-45s", "goal": "第N次循环, 主角开始利用信息差"},
            {"beat": "Twist", "time": "45-70s", "goal": "发现循环的真正原因"},
            {"beat": "Cliffhanger", "time": "70-90s", "goal": "这次循环, 出现了上一个'他'没见过的变量"},
        ],
        "cliffhangers": [
            "镜子里的'自己'先醒了",
            "便签上写着: 别相信第47次循环的他",
            "电话响起: '喂? 未来的我'"
        ],
        "visual": "同一场景重复构图制造不安; 色调随循环次数递减; 竖屏9:16",
    },
    "werewolf": {
        "name": "狼人/命运伴侣 (Werewolf / Fated Mates)",
        "hooks": [
            "标记钩: 婚礼上, 新郎的'命定印记'在另一个女人手腕浮现",
            "弱女钩: 被丢弃的'弱小的'人类女孩, 狼群在她的荒原上方聚集",
        ],
        "beats": [
            {"beat": "Hook", "time": "0-3s", "goal": "命定/背叛的最强戏剧场面"},
            {"beat": "Setup", "time": "3-15s", "goal": "建立等级与弃辱"},
            {"beat": "Escalation", "time": "15-45s", "goal": "压迫+觉醒前兆(印记/眼睛变色)"},
            {"beat": "Twist", "time": "45-70s", "goal": "力量/血脉觉醒, 地位反转"},
            {"beat": "Cliffhanger", "time": "70-90s", "goal": "Alpha王亲临或真命牵引 revealed"},
        ],
        "cliffhangers": [
            "狼王单膝跪下: '殿下, 我们找了您三百年'",
            "他的眼睛变成金色 — 她的印记在燃烧"
        ],
        "visual": "荒原/古堡/月光; 冷蓝+银; 竖屏9:16",
    },
    "ceo_fate": {
        "name": "霸总/命运 (CEO Romance)",
        "hooks": [
            "契约钩: '签了它, 你母亲的医药费我出了' — 笔尖悬在纸上",
            "错位钩: 相亲对象竟是刚裁掉自己员工的总裁",
        ],
        "beats": [
            {"beat": "Hook", "time": "0-3s", "goal": "契约/冲突场面直接开场"},
            {"beat": "Setup", "time": "3-15s", "goal": "建立权力不对等与误会"},
            {"beat": "Escalation", "time": "15-45s", "goal": "误会加深+心动细节交织"},
            {"beat": "Twist", "time": "45-70s", "goal": "身份/真相错位爆发"},
            {"beat": "Cliffhanger", "time": "70-90s", "goal": "第三者/白月光登场制造新危机"},
        ],
        "cliffhangers": [
            "她把支票撕了: '我缺的不是钱, 是尊重'",
            "门外传来: '嫂子和侄女, 你们坐哪桌?'"
        ],
        "visual": "摩天楼办公室/晚宴; 暖金+冷灰; 竖屏9:16",
    },
}

# ============ 视频平台提示词公式 ============
PLATFORMS = {
    "seedance": {
        "name": "Seedance 2.x (即梦/豆包系)",
        "syntax": "主体 + 动作 + 镜头运动 + 光影氛围; 中文提示词效果最佳",
        "camera_keywords": ["推镜", "拉镜", "环绕镜头", "跟拍", "升降镜头", "手持晃动"],
        "notes": "支持首尾帧控制与多镜头参考; 单段5s/10s",
    },
    "kling": {
        "name": "可灵 Kling 2.x",
        "syntax": "描述主体+场景+运镜, 支持'灵动特效'关键词; 英文提示词更稳定",
        "camera_keywords": ["dolly in", "crane up", "orbit", "tracking shot", "handheld"],
        "notes": "大师版运镜控制强, 适合复杂调度; 5s/10s",
    },
    "veo": {
        "name": "Veo 3 / Veo 3.1",
        "syntax": "Cinematic shot description + camera movement + lighting + audio cues (支持同步音效/对白)",
        "camera_keywords": ["slow dolly", "aerial drone shot", "steadicam", "rack focus"],
        "notes": "原生音频生成是差异化; 8s/段",
    },
    "runway": {
        "name": "Runway Gen-4",
        "syntax": "主体 + 环境 + 运镜 + 风格锚点; 支持首帧图生视频",
        "camera_keywords": ["push in", "pull out", "pan", "tilt", "zoom"],
        "notes": "运动幅度控制好, 适合产品/写实; 5s/10s",
    },
    "sora": {
        "name": "Sora 2",
        "syntax": "场景叙事式描述 + 多镜头编排 + 角色一致性引用",
        "camera_keywords": ["long take", "split screen", "match cut", "montage"],
        "notes": "多镜头叙事与客串 cameo 是特色; 最长20s+",
    },
}

SHOT_TABLE_HEADER = """| # | 景别 | 运镜 | 时长 | 画面内容 | 台词/音效 | 视频提示词 |
|---|------|------|------|----------|-----------|------------|"""
