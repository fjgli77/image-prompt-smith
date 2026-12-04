#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""prompt_lint.py — 画面提示词机检

查六类问题：结构缺格 / 语义冲突 / 语法误用 / 画质词堆砌 / 动作过量 / 文字期望不匹配。
输出 P0（必改）、P1（建议改）、P2（可选）与 0-100 分。

用法:
    python prompt_lint.py --text "提示词" --platform mj --purpose poster
    python prompt_lint.py --file prompt.txt --platform seedream --json
    echo "..." | python prompt_lint.py --platform sd
    python prompt_lint.py --self-test

说明: 全部为启发式判断，命中后请人工复核。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field

# 控制台编码兜底（Windows GBK 终端）
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
    except Exception:
        pass


# ---------------------------------------------------------------- 词表

PLATFORMS = ["mj", "sd", "flux", "nano_banana", "gpt_image", "seedream", "wanx", "kling", "ideogram", "unknown"]

PURPOSES = ["poster", "cover", "ecommerce", "banner", "article", "avatar", "portrait", "infographic", "wallpaper", "asset", "turnaround", "character_sheet", "profile_page", "model3d", "edit", "general"]

# 需要显式画幅的用途
NEEDS_RATIO = {"poster", "cover", "ecommerce", "banner", "infographic", "wallpaper", "avatar", "portrait",
               "turnaround", "character_sheet", "profile_page"}

# 展示型设定稿：给人看的设定页，不是给下游用的资产图——建模五项对它不适用
SHOWCASE_PURPOSES = {"turnaround", "character_sheet", "profile_page"}

# 长度三档：short / standard（默认）/ long
# 口径依据：即梦接口文档「prompt 最长不超过 800 字符」；Seedream 官方建议 ≤300 汉字；
#           字节 Seed 论文实测「长度收益快速饱和」——故标准档收到 280 字以内。
LENGTH_TIERS = {
    "mj": (150, 300, 450),
    "sd": (300, 600, 900),
    "flux": (250, 500, 800),
    "nano_banana": (300, 600, 1000),
    "gpt_image": (250, 500, 800),
    "seedream": (90, 280, 480),
    "wanx": (90, 280, 480),
    "kling": (90, 300, 420),
    "ideogram": (150, 300, 500),
    "unknown": (200, 400, 700),
}
LENGTH_TIER_IDX = {"short": 0, "standard": 1, "long": 2}

# 平台硬上限（接口限制，不是建议）：超过有概率出图异常或不生效
HARD_CAP = {
    "seedream": 800,   # 即梦/Seedream 4.6 接口文档：prompt 最长不超过 800 字符
    "wanx": 2000,      # 万相 wan2.6：正向 ≤2000 字符，超出自动截断
    "kling": 500,      # 可灵网页端：字数不超过 500 个字符（API 端宽松得多）
}

LIGHT_WORDS = [
    "光", "逆光", "侧光", "顺光", "顶光", "底光", "柔光", "硬光", "窗光", "体积光",
    "光比", "色温", "光影", "light", "lighting", "backlit", "backlight", "rim light",
    "softbox", "window light", "golden hour", "blue hour", "neon", "candlelight", "k ",
]
KELVIN_RE = re.compile(r"\b\d{4}\s*k\b", re.I)
LIGHT_DIR_RE = re.compile(
    r"((左|右|上|下)(侧|方|前|后|角)?[^。；;]{0,8}(光|打亮|打光|打入|投射|补光|入射|射入|照射))"
    r"|((光|光线|light)[^。；;]{0,8}(自|从|from)?\s*(左|右|上|下)(侧|方|前|后|角|上|下))"
    r"|((正面|背面|侧面|斜侧|前侧|顶部|底部)[^。；;]{0,4}(光|打光|照射))"
    r"|((from|toward|behind)\s+(the\s+)?(lower\s+|upper\s+|left|right|front|back|side))"
    r"|(\b(lower|upper)[- ](left|right)\b)",
    re.I,
)
CAMERA_RE = re.compile(r"\d{2,3}\s*mm\b|\bf/\d(?:\.\d+)?|\bf/\s*\d", re.I)

CAMERA_WORDS = [
    "特写", "近景", "中景", "全景", "远景", "大远景", "中近景", "俯拍", "仰拍", "平视",
    "鸟瞰", "顶视", "机位", "焦段", "镜头", "景深", "mm", "close-up", "closeup",
    "wide shot", "medium shot", "full shot", "low angle", "high angle", "top-down",
    "bird", "eye level", "f/", "aperture", "depth of field", "macro",
]

STYLE_WORDS = [
    "风格", "写实", "摄影", "插画", "水彩", "油画", "动漫", "二次元", "赛璐璐", "厚涂",
    "3d", "渲染", "极简", "复古", "国风", "水墨", "赛博", "蒸汽", "胶片", "版画",
    "扁平", "矢量", "电影感", "纪实", "editorial", "cinematic", "minimalist",
    "photorealistic", "illustration", "watercolor", "oil painting", "anime", "cel shading",
    "octane", "risograph", "bauhaus", "vector", "film grain", "polaroid",
]

RATIO_RE = re.compile(r"(?<![0-9])(\d+(?:\.\d+)?\s*[:：]\s*\d+(?:\.\d+)?)(?![0-9])")
AR_PARAM_RE = re.compile(r"--ar\s+\d+:\d+", re.I)
WEIGHT_RE = re.compile(r"\(\s*[^()]{1,60}:\s*\d+(?:\.\d+)?\s*\)|\(\(", re.I)
NEG_HEADER_RE = re.compile(r"(negative\s*prompt|反向提示词|负向提示词|排除项|禁止[:：])", re.I)
QUOTE_RE = re.compile(r"[\"“”'‘’「」『』《》][^\"“”'‘’「」『』《》]{1,60}[\"“”'‘’「」『』《》]")
SIZE_HIER_RE = re.compile(r"(字号|层级|font size|headline|主标题|副标题|1/3|1/2|最大)")

# "不要文字" 类句式（先剥离，避免与"要写字"混淆）
TEXT_FORBID_RES = [
    r"(画面中|画面内)?(不出现|不得出现|不要|无|没有|不含|避免)[^。；;，,]{0,10}(文字|字母|数字|字迹|文案)",
    r"no\s+(text|lettering|words|type|copy)",
    r"without\s+(any\s+)?(text|lettering|words)",
    r"blank\s+surface[s]?",
]

# "留出来给后期用" 类句式（不是要求图内写字，也先剥离）
TEXT_NEUTRAL_RES = [
    r"(供|用于|预留|留给|留出)[^。；;]{0,12}(排版|标题|文字|文案|口播)?",
    r"(for|reserved for)\s+(later\s+)?(typography|headline|text|caption)",
]

# "要写字" 类句式
TEXT_WANT_RES = [
    r"(写|放置|排版|添加|加上|印上|出现)[^。；;]{0,8}(文字|标题|文案|书名|标语|大字|几个字)",
    r"(文字|标题|文案|书名|标语)[^。；;]{0,8}(写|放|居中|位于|排版)",
    r"(标题|文案|书名)[^。；;]{0,12}(字|号)",
    r"\b(headline|title text|lettering|logo text|the words)\b",
]


# 多格图 / 参考图 / 套话相关
MULTI_RE = re.compile(
    r"(\d+\s*(格|视图|宫格|panel))|(三视图|四视图|五视图|六视图|八视图|九宫格|多视图|转面|turnaround|character sheet)",
    re.I,
)
CAP_RE = re.compile(
    r"(仅此|只有这|不超过|不增加|恰好|正好)\s*[0-9０-９一二三四五六七八九十两]*\s*(格|视图|个|处|张|幅)"
    r"|(only|exactly)\s+\d+\s+(panels|views|frames)"
    r"|no additional (panels|views)",
    re.I,
)
LABEL_RE = re.compile(
    r"(无格号|无箭头|无图注|无视图标签|无尺寸标注|无标注|no panel numbers|no arrows|no captions|no view labels|no labels)",
    re.I,
)
# 资产图型的专属禁忌（图型定了，光/材质/写法的规则就跟着定）
LIGHT_REF_RE = re.compile(r"(灯光参考|打光参考|光位参考|lighting\s*reference|light\s*setup)", re.I)
LIGHT_UNIFORM_RE = re.compile(
    r"((统一|一致|相同|同一)[^。；;，,]{0,6}(平光|光照|灯光|光位|照明))"
    r"|(flat even lighting[^。；;，,]{0,6}(统一|一致))", re.I)
LIGHT_VARY_RE = re.compile(r"(各不相同|光位不同|不同光位|四格分别|每格[^。；;，,]{0,6}不同|逐格|分别使用不同光)", re.I)
MATZONE_RE = re.compile(r"(材质分区|材质划分|材质标记|material\s*(zone|breakdown|id))", re.I)
MAT_PARAM_WORDS = ["roughness", "metalness", "ior", "次表面散射", "清漆",
                   "反射率", "金属度", "写实材质", "subsurface"]
ACTION_FREEZE_RE = re.compile(r"(动作冻结|相同动作|同一动作|冻结在|frozen\s+pose|identical\s+pose)", re.I)
SKELETON_RE = re.compile(r"(骨骼视图|骨骼参考|骨架参考|骨架图|关节参考|skeleton\s*(reference|view|overlay))", re.I)
RIG_WORDS = ["权重", "蒙皮", "绑定骨架", "骨骼层级", "控制器", "weight paint", "armature"]
RIG_RE = re.compile(r"\brig\b", re.I)
OUTFIT_SWAP_RE = re.compile(r"(换装图|多套服装|服装变体|outfit\s*(variant|swap|sheet))", re.I)
SAME_EXCEPT_RE = re.compile(
    r"(除服装外|只换衣服|仅服装不同|其余[^。；;，,]{0,10}(相同|一致|不变)"
    r"|姿态[^。；;，,]{0,8}(一致|相同|不变)|同一姿态)", re.I)

REF_RE = re.compile(
    r"((按|用|挂|喂|以|依据|参照)\s*[^。；;，,]{0,8}参考图)"
    r"|(参考图\s*[0-9０-９])"
    r"|(ref(erence)?\s*image)"
    r"|(image\s*[0-9])",
    re.I,
)
REF_ROLE_RE = re.compile(r"(只用来|只取|只作|仅取|只确定|不按这张图|完全不按|只用它|以上述图为唯一)", re.I)
COUNT_RE = re.compile(r"(?<!第)([2-9]|\d{2,}|[二两三四五六七八九十])\s*(只|个|人|件|位)[^，。；,;]{0,6}(猫|狗|人|杯|瓶|孩子|模特|主体|物品)")
TOTAL_RE = re.compile(r"(总数|严格等于|仅此|只有\s*[0-9一二两三四五六七八九十]|共\s*[0-9一二两三四五六七八九十])", re.I)

# 3D 动漫：五条互斥路线，写"3D 动漫"四个字等于没写路线
ANIME3D_RE = re.compile(r"(3\s*d|三维)[^。；;，,]{0,12}(动漫|二次元|anime|角色|人物)", re.I)
ROUTE_RE = re.compile(
    r"(cel[- ]?shad|toon\s*render|pixar|disney\s*3d|subsurface\s*scattering|sss"
    r"|painterly\s*shading|stylized\s*3d|semi[- ]realistic\s*anime|non[- ]photorealistic|\bnpr\b"
    r"|cartoon|chibi|赛璐璐|三渲二|次表面散射|半写实|卡通渲染|卡通|风格化\s*3d|q\s*版"
    r"|lumen|filmic|ue\s*5|unreal|影视级|玄幻\s*cg)",
    re.I,
)
SKIN_REAL = ["毛孔", "皮肤纹理", "绒毛", "pores", "vellus hair", "skin texture"]
SKIN_NEG_RE = re.compile(r"(无|没有|不见|no|without)\s*(毛孔|皮肤纹理|绒毛|pores|vellus hair|skin texture)", re.I)

# 特效层
VFX_PARTICLE = ["粒子", "光尘", "火星", "余烬", "尘埃", "花瓣", "落雪", "飞雪", "雪粒", "飘雪",
                "雨丝", "水花", "血雾", "数据流", "碎晶", "羽毛", "萤火状光点", "萤火般的光点",
                "particles", "embers", "sparks", "motes"]
VFX_DENSITY = ["稀疏", "中等密度", "密集", "可数", "成雾", "密度", "sparse", "dense", "medium density"]
VFX_LIGHT = ["轮廓光", "体积光", "辉光", "法术光", "溢色", "光晕", "色散", "发光", "剑光",
             "rim light", "volumetric", "bloom", "glow", "god rays", "lens flare"]
VFX_ENERGY = ["气浪", "冲击波", "地裂", "裂纹", "残影", "碎屑", "shockwave", "afterimage", "air distortion"]
VFX_CLOTH = ["衣摆上扬", "披风拖尾", "破损", "焦边", "湿透", "发光刺绣", "鳞甲", "fabric flowing",
             "torn hem", "wet fabric", "glowing embroidery",
             # 服饰特效：附着在服装上的过程性描述（不是独立粒子）
             "光缕", "游走", "纹路自发光", "符文游走", "衣摆能量化", "袍身流光", "渐变光纹",
             "沿袍身流动", "袖摆发光", "织纹发亮", "光纹沿", "energy threads", "glowing seams"]
VFX_MEDIA_WORDS = ["烟", "雾", "尘", "水汽", "热浪", "薄雾", "浓烟", "霾", "雨幕", "水雾",
                   "smoke", "fog", "mist", "haze", "steam"]
LIGHT_COLOR_WORDS = ["暖金", "冷蓝", "冰蓝", "青蓝", "橙", "洋红", "紫", "绿光", "暖黄", "冷白",
                     "金", "银白", "琥珀", "绯红", "荧光绿", "青紫"]
FACE_CLEAR = ["不遮挡面部", "不挡脸", "不入脸", "不在眼前", "面部清晰", "不覆盖面部",
              "no particles over the face", "face unobstructed", "not covering the face",
              "none covering the face", "no particle over the face",
              "面部周围保持干净", "面部周围干净", "无粒子进入", "keep the face clear",
              "不进人物脸部", "不进脸部", "不落到脸上", "不堆在脸前"]

# 角色服装与配饰（立绘最容易堆过头的地方）
CLOTH_LAYER_WORDS = ["外罩", "罩衫", "中衣", "内衬", "贴身层", "中层", "外层", "叠穿", "多层",
                     "夹层", "外袍", "里衣", "加一层", "内衬层"]
ACCESSORY_WORDS = ["肩饰", "腰饰", "腕饰", "发饰", "项饰", "耳饰", "臂钏", "手钏", "流苏",
                   "玉片", "银链", "挂坠", "佩环", "铃铛", "珠串", "缎带", "臂环"]
CLOTH_MAIN_WORDS = ["长裙", "法袍", "袍", "外套", "大衣", "铠甲", "战衣", "礼服", "罩袍", "披风"]
CLOTH_ATTACH = ["裙缘", "裙摆", "袖口", "袖摆", "衣摆", "袍身", "领口", "前襟", "肩线", "背部",
                "刺绣", "纹路", "织纹", "下摆", "腰带", "hem", "cuff", "collar"]
BACKDROP_WORDS = ["背景", "场景", "神域", "仙山", "宫殿", "废墟", "庭院", "神殿", "云海",
                  "background", "scene", "setting"]
FANTASY_WORDS = ["玄幻", "仙侠", "神域", "仙山", "神殿", "法神", "古风", "奇幻", "神阙",
                 "修真", "仙门", "魔域", "灵域"]

# 题材分族：同一张图跨两族以上，必须声明"主题材"（否则出四不像）
GENRE_FAMILIES = {
    "东方": ["玄幻", "仙侠", "古风", "宫廷", "武侠", "江湖", "民国", "和风", "和服",
             "东南亚", "异域", "国风", "修仙", "仙门"],
    "现代": ["都市", "通勤", "校园", "青春", "职场", "街头", "潮流", "运动", "竞技"],
    "未来": ["赛博朋克", "赛博", "科幻", "机甲", "星际", "太空", "废土", "末世", "末日"],
    "奇幻": ["西幻", "蒸汽朋克", "中世纪", "骑士", "城堡", "哥特", "童话", "神话",
             "克苏鲁", "吸血鬼", "魔法"],
    "亚文化": ["洛丽塔", "洋装", "y2k", "千禧", "赛博少女", "兽人", "拟人"],
    "年代": ["复古", "80s", "90s", "蒸汽波", "synthwave", "录像带"],
}
PRIMARY_GENRE_RE = re.compile(
    r"(主题材|主世界观|以[^。；;，,]{1,8}为主|主风格是|primary genre|main genre)", re.I)

# 可数实体（玄幻高频：九条龙、双环、数枚冰晶）——数量必须封顶，否则模型随意增删
COUNT_ENTITY_RE = re.compile(
    r"([0-9一二两三四五六七八九十数十百]+)\s*(条|只|枚|名|位|柄|座|层|重|道|颗|头|个)\s*"
    r"[^。；;，,]{0,6}(龙|凤|剑|兽|环|轮|晶|火焰|法相|分身|灵兽|羽|铃|珠)")
COUNT_CAP_RE = re.compile(r"(恰好|正好|仅|只|严格等于|exactly|only)\s*[0-9一二两三四五六七八九十百]*|不允许|不多出|不得多")

# 方位：光环 / 光轮 / 背光 / 法阵 混用（审计里真实事故：头顶光环被画成身后轮盘）
HALO_ABOVE_RE = re.compile(r"(头顶|正上方|头上)[^。；;，,]{0,12}(光环|光轮|光圈|halo)", re.I)
WHEEL_BEHIND_RE = re.compile(r"(身后|背后|背部)[^。；;，,]{0,12}(轮盘|法轮|光轮|圆盘|wheel|disc)", re.I)
HALO_SPOKE_RE = re.compile(r"(辐条|轮辐|纹饰环|雕纹环|spokes)", re.I)

# 服装锚点段
COSTUME_ANCHOR_RE = re.compile(r"(服装锚点|costume anchor)", re.I)
COSTUME_LAYER_RE = re.compile(
    r"(内层|中层|外层|贴身层|配饰[:：]|分层|inner layer|mid layer|outer layer|accessor)", re.I)
COLOR_DECL_RE = re.compile(r"(?:主色|辅色|点缀色?|配色)[^。；;，,]{0,30}", re.I)
LIGHT_COLOR_OK_RE = re.compile(
    r"(主光色只两种|两种主光色|主光色 ≤2|只两种主光|only two light colors|two light colors only)", re.I)
COLOR_NAME_RE = re.compile(r"(冰蓝|银白|玄黑|墨黑|月白|朱红|暗赤|鎏金|青玉|石青|天青|铁灰|暗铜|"
                           r"藏青|奶白|浅杏|雾蓝|暗紫|血赤|幽紫|荧光绿|琥珀|绯红|冷白|暖金|苔绿|暖米|锈红)")
LOCKED_OUTFIT_RE = re.compile(r"(同一套服装|服装完全一致|服装逐字一致|same outfit)", re.I)
SCENE_DEPTH = ["前景", "中景", "远景", "前中远", "层次", "纵深层", "层叠", "纵深",
               "foreground", "midground", "depth layers"]
PLAIN_BG_RE = re.compile(
    r"(纯色背景|纯白背景|浅灰背景|白色背景|无缝背景|中性背景|plain background|seamless|neutral backdrop|纯色底)",
    re.I)

# 角色动作（日常 + 战斗 + 仙侠；只收不会被名词误伤的词）
CN_VERBS = [
    "跑", "坐", "躺", "望", "挥", "抱", "吃", "喝", "笑", "哭", "握", "捧", "蹲", "扔",
    "迈步", "跃起", "举起", "举剑", "起身",
    # 角色/仙侠向的**身体动作**（升腾/游走/流转/垂落属于特效过程，不算动作，见 VFX 词表）
    "结印", "悬浮", "抬手", "侧身", "俯身", "倚靠", "回望", "托举", "踏", "掠",
]
EN_VERBS = [
    "walking", "running", "sitting", "standing", "holding", "looking", "flying",
    "falling", "pouring", "eating", "drinking", "smiling", "jumping", "throwing",
    "reaching", "pointing", "leaning", "climbing", "reading", "writing",
    "hovers", "floating", "summoning", "spreading",
]
VFX_HIER = ["主特效", "辅特效", "克制", "一层", "restrained", "only one effect", "subtle"]
HIGHLIGHT_OK = ["不死白", "保留细节", "无纯白", "高光有细节", "no blown", "retain detail", "controlled bloom"]
VFX_INTERACT = ["照亮", "投在", "投下", "压弯", "分开", "弹开", "溅", "熄灭", "映", "反射", "推开",
                "卷起", "爬上", "勾出", "切出", "casts", "illuminat", "parts around", "bounces",
                "splash", "ripples", "outlines", "lights up", "kicked up",
                "forming a band", "hugging", "climbing", "creeping", "pulled by", "catches",
                "catching", "lighting the", "推向", "吹散", "吹向", "拂过", "掠过", "被风",
                "pushed by", "blown"]
MOTION_BLUR = ["motion blur", "动态模糊", "拖影", "残影", "afterimage", "light trails"]
SUBJECT_SHARP = ["sharp focus", "主体清晰", "主体保持清晰", "subject in sharp focus", "subject stays sharp"]

# 建模交付向（多视图给 3D 用时的工程条件）
MODEL_RE = ["建模", "模型参考", "工程图", "blender", "rig", "绑定", "image plane", "对位"]
ORTHO_RE = re.compile(r"(orthographic|正交)", re.I)
POSE_RE = re.compile(r"(a[- ]?pose|t[- ]?pose|apose|tpose|中性站姿|双臂外张|arms\s+\d+[°度]?\s*away)", re.I)
LANDMARK_RE = re.compile(
    r"(baseline|地标|水平线|guideline|alignment line|脚底对齐|同一水平|同一基线|对齐同一"
    r"|脚底[^。；;，,]{0,6}头顶[^。；;，,]{0,4}(对齐|一致)|头顶[^。；;，,]{0,6}脚底[^。；;，,]{0,4}(对齐|一致)"
    r"|(各格|三格|四格|视图)[^。；;，,]{0,8}(等高|同高|一致))",
    re.I,
)
NEUTRAL_RE = re.compile(r"(neutral expression|中性表情|闭嘴|mouth closed|eyes open looking straight)", re.I)

# 中文数字（母语写作天然写"三格/四视图/八张"，必须归一化）
CN_NUM = "0-9０-９一二三四五六七八九十两"

# 低模：面数必须分区，且不许混高模细节
LOWPOLY_RE = re.compile(r"(低模|低多边形|low[- ]?poly|lowpoly|面数|三角面)", re.I)
FACET_BUDGET_RE = re.compile(
    r"(头部[^。；;，,]{0,12}(密|细)|头手[^。；;，,]{0,8}(密|细)|面片[^。；;，,]{0,10}(密|疏|大小|分区)"
    r"|dense (small )?facets|large flat planes|facet size|polygon density|面数分配|不均分|按部位递减)",
    re.I,
)
LOWPOLY_BAD = ["毛孔", "刺绣", "镂空", "单根发丝", "蕾丝", "渐变", "皮肤纹理",
               "pores", "embroidery", "lace", "single hair strand", "gradient shading"]
LOWPOLY_NEG_RE = re.compile(
    r"(无|没有|不出现|不做|no|without)\s*[^。；;，,]{0,4}(毛孔|刺绣|镂空|单根发丝|蕾丝|渐变|皮肤纹理"
    r"|pores|embroidery|lace|gradient)", re.I)

# text→3D / image→3D：技术简报，不是描述
T3D_RE = re.compile(
    r"(text[ -]?to[ -]?3d|text2?3d|img(en)?[ -]?to[ -]?3d|文生\s*3d|图生\s*3d"
    r"|生成\s*3d\s*模型|直接生成\s*3d|meshy|tripo|hunyuan\s*3d|rodin|3d\s*生成器)",
    re.I,
)
RIGGABLE_RE = re.compile(r"(绑骨|自动绑定|a[- ]?pose|t[- ]?pose|apose|tpose)", re.I)
LIMB_SEP_RE = re.compile(
    r"(四肢分离|肢体分离|手臂[^。；;，,]{0,12}(间隙|背景带|分开|离开)|背景带"
    r"|separated limbs|band of plain background|gap between the (arm|leg)|双腿留缝|visible gap between the legs)",
    re.I,
)
FLOAT_NEG_RE = re.compile(
    r"(无悬空|不悬空|无薄片|无融合|no floating|no thin sheet|no fused|no transparent|无透明)",
    re.I,
)

# 角色美学（书上的顺序：形状 → 剪影 → 体块 → 五官）
CHAR_SUBJECT = ["人物", "角色", "少女", "少年", "女孩", "男孩", "女性", "男性", "立绘", "character", "girl", "boy", "woman", "man"]
FULLBODY = ["全身", "full body", "full-body", "立绘", "standing figure", "全身像"]
SHAPE_WORDS = ["圆", "方", "三角", "几何形", "主形", "副形", "rounded", "angular", "blocky",
               "geometric", "shape language", "剪影", "silhouette"]
NEGSPACE = ["负空间", "空隙", "间隙", "gap between", "separation", "不粘连", "no tangent",
            "negative space", "臂与躯干", "分开"]

BEAUTY_CLICHE = [
    "九头身", "修长双腿", "完美五官", "网红脸", "顶级美女", "天使面孔",
    "绝世美女", "神颜", "超模脸", "零瑕疵肌肤", "黄金比例身材",
    "perfect features", "flawless skin", "model face",
]

# 动漫/国漫体系里「九头身」是比例规格，不是美颜套话——命中下列词时豁免该项
ANIME_SPEC_WORDS = [
    "国漫", "3D动漫", "3D国漫", "三渲二", "赛璐璐", "NPR", "二次元", "动漫风",
    "日式", "anime", "cel shading", "九头身比例",
]

AUTEUR_WORDS = [    "王家卫", "徐克", "袁和平", "张艺谋", "朴赞郁", "大卫·芬奇", "诺兰",
    "库布里克", "宫崎骏", "吉卜力", "新海诚", "今敏", "押井守", "MAPPA",
    "京阿尼", "韦斯·安德森", "塔可夫斯基", "黑泽明", "维伦纽瓦",
    "studio ghibli", "ghibli", "mappa", "wes anderson", "villeneuve",
    "kubrick", "nolan",
]

QUALITY_WORDS = [    "8k", "4k", "8 k", "uhd", "ultra detailed", "ultra-detailed", "ultra hd",
    "masterpiece", "best quality", "highly detailed", "extremely detailed",
    "hyper detailed", "hyperdetailed", "hdr", "super detailed", "sharp focus",
    "超清", "极致细节", "大师作品", "高清", "最高画质", "杰作",
]

# 空词分两档：纯夸赞（P1）与用户口语（P2）
FILLER_HARD = [
    "高级感", "高级", "唯美", "惊艳", "氛围感", "完美",
    "beautiful", "gorgeous", "stunning", "amazing", "high-end", "breathtaking", "epic",
]
FILLER_SOFT = [
    "大气", "有质感", "精致", "质感好", "清冷威严", "修长挺拔", "气质出众", "仙气",
    "premium feel", "aesthetic", "elegant", "refined",
]
FILLER_WORDS = FILLER_HARD + FILLER_SOFT  # 兼容旧引用

# 只收"不会被复合词误伤"的动作动词（写/读/看/拉/推/转 等在高频名词里出现，已剔除）
# 角色/仙侠向的动词表已扩充到下方「角色服装与动作」区，此处只留通用日常动词

# 混合风格词：本身合法（国漫半写实 / semi-realistic anime），判冲突前先剥离
HYBRID_STRIP_RE = re.compile(r"(半写实|半寫實|semi[- ]?realistic|semirealistic|semi realistic)", re.I)

# 冲突对: (名称, A 组, B 组, 提示)
CONFLICTS = [
    ("写实 vs 动漫",
     ["写实", "实拍", "photo", "photographic", "photorealistic", "realistic photo", "dslr"],
     ["动漫", "二次元", "赛璐璐", "anime", "cartoon", "chibi", "cel shading", "comic"],
     "同一画面不能同时走写实与动漫两套底层规则；只留一族（见 05 混合规则）"),
    ("白天 vs 夜晚",
     ["白天", "正午", "日光", "晴天", "daylight", "noon", "sunny", "blue sky", "bright sun"],
     ["夜晚", "夜景", "深夜", "午夜", "night", "midnight", "moonlight"],
     "时间矛盾会让模型随机选一个；统一时间，或改成明确时段（黄昏）"),
    ("逆光 vs 顺光",
     ["逆光", "backlit", "backlight", "rim light", "contre-jour"],
     ["顺光", "正面光", "front light", "flat lighting", "frontal light"],
     "光位互斥；保留一个主光，另一个改成补光"),
    ("广角 vs 长焦",
     ["广角", "wide-angle", "wide angle", "14mm", "16mm", "18mm", "24mm"],
     ["长焦", "telephoto", "135mm", "200mm", "300mm"],
     "焦段互斥会导致透视不可控；选一个（见 04 焦段表）"),
    ("微距 vs 大场景",
     ["微距", "macro", "大特写", "extreme close"],
     ["大远景", "鸟瞰", "extreme wide", "bird's eye", "birds eye", "aerial"],
     "景别跨度太大，模型会折中成模糊的中景"),
    ("极简 vs 繁复",
     ["极简", "minimal", "minimalist", "大量留白", "negative space"],
     ["繁复", "满版", "密集", "ornate", "baroque", "cluttered", "busy pattern"],
     "留白与满版互斥；'极简 + 元素很多' 必崩"),
    ("纯白底 vs 场景元素",
     ["纯白背景", "白色背景", "white background", "seamless white", "纯色背景"],
     ["树林", "街", "室内", "桌面场景", "forest", "street", "room", "landscape", "outdoor"],
     "电商白底要求无场景；要场景就换用途（场景图）"),
    ("3D vs 2D",
     ["3d 渲染", "3d render", "octane", "c4d", "blender", "cgi"],
     ["2d", "扁平", "flat design", "线描", "line art", "矢量", "vector"],
     "渲染介质互斥；参见 references/character/render-styles.md 的介质隔离思路"),
    ("无人 vs 有人",
     ["无人物", "无人", "no people", "empty room", "空旷无人"],
     ["一个男人", "一个女人", "人物", "人群", "person", "people", "girl", "boy", "man ", "woman "],
     "既要求无人又描述人；删掉人物描述或删掉'无人'"),
]

# 平台语法特性
NO_WEIGHT_PLATFORMS = {"mj", "flux", "nano_banana", "gpt_image", "seedream", "wanx", "ideogram"}
NO_AR_PLATFORMS = {"sd", "flux", "nano_banana", "gpt_image", "seedream", "wanx", "ideogram"}

# ---------------------------------------------------------------- MJ 参数表
# 依据 references/17-mj-aesthetic.md §7.2/§7.3：V8.1/V8.2 用 Edit Model 取代 cref/oref，
# 并移除 --q / --turbo / --stop 与多提示词 ::；V7 不认 --cref；V6 不认 --oref。
MJ_LEGACY_BY_VERSION = {
    "8": {"cref", "cw", "oref", "ow", "q", "turbo", "stop"},
    "7": {"cref", "cw"},
    "6": {"oref", "ow"},
}
MJ_PARAM_RE = re.compile(r"(?<![\w-])--([a-z][a-z0-9]*)")
MJ_MULTI_RE = re.compile(r"\w\s*::\s*\d")
MJ_SREF_CODE_RE = re.compile(r"--sref\s+(\d{3,})", re.I)
MJ_NO_RE = re.compile(r"--no\s+([^\n\-]+)", re.I)
CJK_RE = re.compile(r"[\u4e00-\u9fff]")

# ---------------------------------------------------------------- CG 体检
# 依据 references/18-cg.md：一个主引擎（可加一个材质引擎）、材质 3–4 种、
# SSS 必须配定向光；多条并行时表面质感会糊。触发词命中才检查，避免误伤普通词条。
CG_TRIGGER_RE = re.compile(
    r"(?<![a-z])(cg|3d\s*render|unreal|ue5|octane|redshift|arnold|v-?ray|cycles|keyshot|corona|pbr|hard[- ]?surface)(?![a-z])"
    r"|次世代|次时代|硬表面|CG\s*渲染|3D\s*渲染|三维渲染|3D\s*建模|CG\s*质感", re.I)
CG_ENGINES = {
    "octane": "Octane", "redshift": "Redshift", "arnold": "Arnold",
    "v-ray": "V-Ray", "vray": "V-Ray", "cycles": "Cycles",
    "unreal": "UE5", "ue5": "UE5", "keyshot": "KeyShot", "corona": "Corona",
}
CG_MATERIALS = [
    "不锈钢", "铝", "钛", "黄铜", "金属", "陶瓷", "玻璃", "橡胶", "皮革", "布料", "织物",
    "木材", "石材", "塑料", "宝石", "金属拉丝",
    "metal", "aluminum", "titanium", "brass", "ceramic", "glass", "rubber",
    "leather", "fabric", "wood", "stone", "plastic", "resin",
]
SSS_WORDS = ["次表面", "subsurface scattering", "sss"]
CG_LIGHT_RE = re.compile(
    r"(studio lighting|softbox|key light|rim light|window light|主光|侧光|逆光|顶光|定向光|45°)", re.I)

# 面部默认值体检（见 references/character/face-shapes.md §零 / §六）
FACE_TYPES = [
    "鹅蛋脸", "瓜子脸", "心形脸", "圆脸", "短圆", "方脸", "方圆脸", "方圆", "长脸", "菱形脸",
    "窄长脸", "V字脸", "V 字脸", "锥子脸",
    "oval face", "round face", "heart-shaped face", "square jaw", "long face",
    "diamond-shaped face", "v-shaped face",
]
FACE_BONE = ["颧骨", "颧弓", "下颌角", "下颌线", "下颏", "下巴", "颅顶", "折叠度", "眉骨",
             "中庭", "眼距", "cheekbone", "jawline", "gonial angle", "chin", "midface"]
BLUSH_WORDS = ["腮红", "晒伤妆", "微醺妆", "红晕", "红扑扑", "气色好", "rosy cheeks", "heavy blush", "blush", "cheek flush"]
FACE_PURPOSES = {"portrait", "turnaround", "character_sheet", "asset", "profile_page", "cover"}

# 手与足（见 hand-foot.md §三 / §八）
HOLD_RE = re.compile(r"(握剑|握刀|握杯|握着|持剑|持杯|持伞|手持|手中拿|托着|捏着|拎着|握着枪|握杖)", re.I)
CONTACT_RE = re.compile(r"(掌中|掌心|掌侧|环握|包住|包握|贴住|指腹|柄在|托住底|托底|指缝不穿|压住柄|压在上方)")
BAREFOOT_RE = re.compile(r"(赤足|光脚|裸足|赤脚|bare ?feet|barefoot)", re.I)

# 站姿与表情（见 pose.md §二 / expression-specs.md §一）
EMOTION_WORDS = ["开心", "高兴", "快乐", "悲伤", "难过", "伤心", "愤怒", "生气", "惊讶",
                 "害怕", "恐惧", "厌恶", "委屈", "得意", "害羞", "慌张"]
FACE_ACTION_RE = re.compile(
    r"(眉心|眉内侧|眉尾|挑眉|皱眉|蹙|眼睑|外眼角|眼下|眼尾|眯|嘴角|抿|露齿|"
    r"鼻梁皱|鼻翼|咬肌|皱纹|垂眸|眼白)", re.I)
POSE_RE = re.compile(r"(站立|站姿|立绘|全身|standing|full[- ]?body)", re.I)
POSE_WEIGHT_RE = re.compile(r"(重心|承重|对立式|contrapposto|weight (on|shifted)|胯.*倾|肩线)", re.I)

# 美瞳体检（见 references/character/eye-lens.md §一）
CONTACT_WORDS = ["美瞳", "彩色隐形", "circle lens", "contact lens", "color contacts", "colored contacts"]
IRIS_STRUCT = ["虹膜", "iris", "limbal", "锁边", "纤维", "着色直径"]
LIMBAL_WORDS = ["锁边", "limbal"]


# ---------------------------------------------------------------- 数据结构

@dataclass
class Issue:
    level: str          # P0 / P1 / P2
    kind: str           # 冲突 / 结构 / 语法 / 堆砌 / 动作 / 文字 / 长度
    msg: str
    hint: str = ""

    def as_dict(self) -> dict:
        return {"level": self.level, "kind": self.kind, "msg": self.msg, "hint": self.hint}


@dataclass
class Result:
    platform: str
    purpose: str
    length: int
    tier: str = "standard"
    issues: list[Issue] = field(default_factory=list)

    @property
    def score(self) -> int:
        p0 = sum(1 for i in self.issues if i.level == "P0")
        p1 = sum(1 for i in self.issues if i.level == "P1")
        p2 = sum(1 for i in self.issues if i.level == "P2")
        return max(0, 100 - 18 * p0 - 6 * p1 - 2 * p2)

    @property
    def counts(self) -> dict:
        return {lv: sum(1 for i in self.issues if i.level == lv) for lv in ("P0", "P1", "P2")}

    @property
    def verdict(self) -> str:
        s = self.score
        if s >= 90:
            return "可直接交付"
        if s >= 75:
            return "可交付，但请标注风险点"
        if s >= 60:
            return "先修 P0 再交付"
        return "建议重写（通常是结构问题，不是词的问题）"


# ---------------------------------------------------------------- 工具

def _ascii_word(k: str) -> bool:
    return all(ord(c) < 128 for c in k)


def find_terms(text: str, terms: list[str]) -> list[str]:
    low = text.lower()
    hits = []
    for t in terms:
        tl = t.lower()
        if _ascii_word(t):
            if re.search(r"(?<![a-z0-9])" + re.escape(tl) + r"(?![a-z0-9])", low):
                hits.append(t)
        else:
            if tl in low:
                hits.append(t)
    return hits


def has_any(text: str, groups: list[list[str]]) -> bool:
    return any(find_terms(text, g) for g in groups)


NEG_CUE = r"(?:无|没有|不含|不要|不出现|不添加|不写|不使用|禁止|避免|杜绝|no|without|avoid|not|free of)"
# 装饰/结构上下文：名词里含"雪/花/尘"等字但不构成特效（雪花扣、雪纹、花纹）
DECOR_SUFFIX = r"(?:纹|花纹|纹样|图案|扣|扣件|镶片|饰|饰片|刺绣|绣|贴花|纸|布|色)"


CLAUSE_SPLIT_RE = re.compile(r"[。；;，,\n]")


def strip_negated(text: str, terms: list[str], span: int = 4) -> str:
    """剔除否定式：按小句判断——一个小句里出现"无/不含/不出现/no"，该小句内所有目标词视为否定。

    比"否定词 + N 个字"的窗口式更稳：`不出现任何轮盘或法阵轮盘` 这种列举式也能整体剥掉。
    注意"、"不切分小句——`无文字、水印、logo` 里的三项应一起被否定。
    """
    parts = CLAUSE_SPLIT_RE.split(text)
    out = []
    for part in parts:
        if re.search(NEG_CUE, part, re.I):
            for t in terms:
                part = re.sub(re.escape(t), " ", part, flags=re.I)
        out.append(part)
    joined = "，".join(out)
    # 兜底：跨小句的"否定词 + 少量字 + 目标词"
    for t in terms:
        joined = re.sub(NEG_CUE + r"\s*[^。；;，,]{0," + str(span) + r"}" + re.escape(t),
                        " ", joined, flags=re.I)
    return joined


def find_affirmed(text: str, terms: list[str]) -> list[str]:
    """只返回被肯定表述命中的词（否定式、装饰后缀不算）。"""
    cleaned = strip_negated(text, terms)
    # 装饰上下文（雪花扣 / 雪纹 / 花纹）不算特效
    for t in terms:
        if len(t) <= 2:
            cleaned = re.sub(re.escape(t) + DECOR_SUFFIX, " ", cleaned)
    return find_terms(cleaned, terms)


# ---------------------------------------------------------------- 检查

def lint(text: str, platform: str = "unknown", purpose: str = "general",
         length: str = "standard", energy: str = "restrained",
         mj_version: str = "8.2") -> Result:
    text = (text or "").strip()
    res = Result(platform=platform, purpose=purpose, length=len(text), tier=length)

    if not text:
        res.issues.append(Issue("P0", "结构", "提示词为空", "至少给主体 + 场景 + 光"))
        return res

    low = text.lower()

    # 技术型图（分区/骨骼/灯光/正交）：目标是"能读"，不是"好看"，部分通用检查不适用
    tech_fig = bool(LIGHT_REF_RE.search(text) or MATZONE_RE.search(text)
                    or SKELETON_RE.search(text) or ORTHO_RE.search(text))

    # 3D 生成简报（text→3D / image→3D）：没有相机、没有画幅、没有打光，这三类结构检查不适用
    d3_brief = (purpose == "model3d")

    # 改图（GPT Image 七段式 / 可灵参考图）：镜头与风格沿用原图，不重写，故不查这两段
    edit_brief = (purpose == "edit")

    # 1) 结构缺格
    if not d3_brief:
        if not find_terms(text, LIGHT_WORDS) and not KELVIN_RE.search(text):
            res.issues.append(Issue("P1", "结构", "缺光段：没有光位/光质/色温",
                                    "补「光位 + 光质 + 光比 + 色温」，见 04 光位表"))
        elif not (
            LIGHT_DIR_RE.search(text)
            or find_terms(text, ["侧光", "逆光", "顶光", "顺光", "45", "90", "side light",
                                 "backlight", "rim light", "top light", "window light",
                                 "平光", "均匀光", "uniform light", "flat even", "even lighting"])
        ):
            res.issues.append(Issue("P2", "结构", "有光但无光位（只写了柔和/明亮）",
                                    "光位缺失 = 平光 = 廉价感；补『45° 侧光』这类方向词"))

    if not tech_fig and not d3_brief and not edit_brief and not find_terms(text, CAMERA_WORDS) and not CAMERA_RE.search(text):
        res.issues.append(Issue("P1", "结构", "缺镜头段：没有景别/机位/焦段",
                                "补「景别 + 机位 + 焦段」，见 02 第 ⑦ 格"))

    if not tech_fig and not edit_brief and not find_terms(text, STYLE_WORDS):
        res.issues.append(Issue("P1", "结构", "缺风格段：没有风格族/介质",
                                "至少给一个风格族词，见 05"))

    # 2) 画幅
    has_ratio = bool(RATIO_RE.search(text)) or bool(AR_PARAM_RE.search(text))
    if not has_ratio and not d3_brief:
        only_vertical = find_terms(text, ["竖版", "横版", "宽屏", "方形", "portrait orientation", "landscape orientation"])
        if only_vertical:
            res.issues.append(Issue("P0", "结构",
                                    f"画幅未量化：只写了『{only_vertical[0]}』",
                                    "改写成数字比例 3:4 / 16:9 / 1:1，模型不认形容词"))
        elif purpose in NEEDS_RATIO:
            res.issues.append(Issue("P0", "结构", f"缺画幅：用途为 {purpose} 但未给比例",
                                    "补比例（海报 3:4｜头图 2.35:1｜主图 1:1｜封面 9:16）"))
        else:
            res.issues.append(Issue("P1", "结构", "缺画幅比例", "补 3:4 / 16:9 等数字比例"))

    # 3) 语义冲突
    for name, a, b, hint in CONFLICTS:
        if name.startswith("逆光") and LIGHT_REF_RE.search(text):
            continue  # 灯光参考图本来就要求多光位并存（唯一例外）
        pair_text = HYBRID_STRIP_RE.sub(" ", text) if name.startswith("写实") else text
        hit_a, hit_b = find_affirmed(pair_text, a), find_affirmed(pair_text, b)
        if hit_a and hit_b:
            res.issues.append(Issue("P0", "冲突", f"{name}：『{hit_a[0]}』与『{hit_b[0]}』同时出现", hint))

    # 3.5) 异瞳 vs 反向词（设定与护栏互殴；见 references/character/eyes.md §3.3）
    hetero = find_terms(text, ["异瞳", "异色瞳", "双色瞳", "heterochromia"])
    if hetero:
        killers = [w for w in ["asymmetric eyes", "different eye color", "mismatched eyes",
                               "大小眼", "两眼颜色不同"] if w in low]
        if killers:
            res.issues.append(Issue("P1", "冲突",
                                    f"异瞳设定撞反向词：『{hetero[0]}』与『{killers[0]}』",
                                    "异瞳角色必须删掉 asymmetric eyes / different eye color，否则设定时有时无"))

    # 4) 平台语法
    if platform in NO_WEIGHT_PLATFORMS and WEIGHT_RE.search(text):
        res.issues.append(Issue("P0" if platform == "mj" else "P1", "语法",
                                f"{platform} 不吃权重括号 `(word:1.3)`",
                                "删括号；用词序前移来加权，或改用 SD"))
    if platform in NO_AR_PLATFORMS and AR_PARAM_RE.search(text):
        res.issues.append(Issue("P0", "语法", f"{platform} 不使用 --ar 参数",
                                "改成平台原生比例字段，或写进正文『3:4 竖版』"))
    if platform == "mj" and re.search(r"negative\s*prompt", low):
        res.issues.append(Issue("P0", "语法", "MJ 没有 negative prompt 字段",
                                "改用 `--no text, watermark`"))
    if platform == "sd" and not NEG_HEADER_RE.search(text) and len(text) > 60:
        res.issues.append(Issue("P1", "语法", "SD 未给反向字段",
                                "补独立 negative：text, watermark, deformed, blurry"))

    # 4.5) MJ 参数体检（版本相关，见 17-mj-aesthetic.md §七）
    if platform == "mj":
        ver = (mj_version or "8.2").strip()
        major = ver.split(".")[0]
        pset = {m.group(1).lower() for m in MJ_PARAM_RE.finditer(text)}

        legacy = sorted(pset & MJ_LEGACY_BY_VERSION.get(major, set()))
        if legacy:
            res.issues.append(Issue(
                "P0", "MJ",
                f"MJ V{ver} 不支持：{' '.join('--' + p for p in legacy)}",
                "V8 角色一致改用 Edit Model（图拖进 prompt，≤4 张）；版本差异见 17 §7.2/§7.3"))

        if major == "8" and MJ_MULTI_RE.search(text):
            res.issues.append(Issue("P0", "MJ", "MJ V8 不支持多提示词 `::` 权重",
                                    "删 `::`，用词序前移加权；该语法只在 V6 有效"))

        if "sref" in pset and "sw" not in pset:
            res.issues.append(Issue("P2", "MJ", "`--sref` 未配 `--sw`",
                                    "默认 100；轻染色 30–75，换皮 250–400，600+ 会抹掉主体细节"))
        if MJ_SREF_CODE_RE.search(text) and "sv" not in pset:
            res.issues.append(Issue("P2", "MJ", "用了数字风格码但没写 `--sv`",
                                    "码只在 `--sv 4`/`6` 下解析，跨版本会漂；连模型版本一起记档"))

        no_m = MJ_NO_RE.search(text)
        if no_m:
            items = [x for x in re.split(r"[,，]", no_m.group(1).strip()) if x.strip()]
            if len(items) > 8:
                res.issues.append(Issue("P2", "MJ", f"`--no` 列了 {len(items)} 项（建议 ≤8）",
                                        "排除项过多会压掉场景名词；只留一定会出现的失败物"))

        if "raw" not in pset and purpose in {"portrait", "ecommerce", "article", "avatar"}:
            res.issues.append(Issue("P2", "MJ", "写实类用途未开 `--raw`",
                                    "house aesthetic 会自动提亮、磨皮、加饱和；写实加 `--raw` + 低 `--s`"))

        body = re.split(r"(?<![\w-])--[a-z]", text, maxsplit=1)[0]
        words = re.findall(r"[A-Za-z][A-Za-z'\-]*", body)
        if len(words) > 100:
            res.issues.append(Issue("P0", "MJ", f"英文正文 {len(words)} 词（MJ 甜点 20–35）",
                                    "按 14-compress.md 六刀压；MJ 超过 ~40 词开始混淆主体与背景"))
        elif len(words) > 60:
            res.issues.append(Issue("P1", "MJ", f"英文正文 {len(words)} 词，超出 MJ 甜点区（20–35）",
                                    "删解释句与同义风格词，把控制收进 `--` 段"))

        cjk = len(CJK_RE.findall(text))
        if cjk >= 20 and cjk / max(1, len(text)) > 0.4:
            res.issues.append(Issue("P2", "MJ", f"中文占比偏高（{cjk} 字）",
                                    "MJ 英文识别更稳；中文专名可留，其余压成英文短句"))

        first = re.search(r"(?<![\w-])--[a-z]", text)
        if first and re.search(r"[。；;！？]", text[first.start():]):
            res.issues.append(Issue("P1", "MJ", "参数后面还有正文",
                                    "参数必须收尾；插在正文中间，后面的句子会被当成参数值丢掉"))

    # 4.6) CG 体检（见 18-cg.md §二/§三/§九）
    if CG_TRIGGER_RE.search(text):
        engines = []
        for key, label in CG_ENGINES.items():
            if re.search(r"(?<![a-z])" + re.escape(key) + r"(?![a-z])", low):
                if label not in engines:
                    engines.append(label)
        if len(engines) >= 3:
            res.issues.append(Issue("P1", "CG", f"并列了 {len(engines)} 个引擎：{'/'.join(engines)}",
                                    "多引擎互相抵消，表面质感会糊；留 1 主 + 至多 1 辅（场景引擎 + 材质引擎）"))
        elif len(engines) == 2:
            res.issues.append(Issue("P2", "CG", f"两个引擎：{'/'.join(engines)}",
                                    "确认是『场景 + 材质』分工（如 UE5 + Octane），并固定先后顺序"))

        if find_terms(text, SSS_WORDS) and not (LIGHT_DIR_RE.search(text) or CG_LIGHT_RE.search(text)):
            res.issues.append(Issue("P1", "CG", "写了 SSS 次表面散射，但没有定向光",
                                    "SSS 依赖光才有透光；补 `soft key light from 45°` 或 `studio lighting`，否则一片死白"))

        mats = []
        for m in CG_MATERIALS:
            if re.search(r"(?<![a-z])" + re.escape(m) + r"(?![a-z])", low) and m not in mats:
                mats.append(m)
        if len(mats) >= 5:
            res.issues.append(Issue("P2", "CG", f"材质 {len(mats)} 种：{'、'.join(mats[:5])}",
                                    "材质 3–4 种为上限，多了变噪声；每件写『本体 + 状态 + 缺陷』"))

    # 4.7) 面部默认值体检（见 face-shapes.md §零 / §六）
    if purpose in FACE_PURPOSES:
        has_type = find_terms(text, FACE_TYPES)
        has_bone = find_terms(text, FACE_BONE)
        if not has_type and not has_bone:
            res.issues.append(Issue(
                "P2", "面部", "既没写脸型也没写骨相",
                "不写就会回落到模型的平均脸（鹅蛋脸 + 高吸引力）；补『颧骨/下颌角/下巴/折叠度』任两点，见 face-shapes.md §一"))

        if re.search(r"鹅蛋脸|oval face", text, re.I) and not re.search(
                r"颧|下颌角|下颌线|折叠度|颅顶|中庭|cheekbone|jawline|gonial", text, re.I):
            is_cg3d = bool(CG_TRIGGER_RE.search(text)) or bool(re.search(r"仙侠|玄幻|国漫|3D|CG|写实", text))
            res.issues.append(Issue(
                "P1" if is_cg3d else "P2", "面部", "只写了鹅蛋脸，没有任何骨相",
                "鹅蛋脸正是模型的平均脸——3D/仙侠里这么写等于交白卷；补『颧弓 / 下颌角 / 折叠度 / 下巴』任两点，或按 style-casting.md §二 换基型"))

        def _affirmed(term: str) -> bool:
            for m in re.finditer(re.escape(term), text, re.I):
                pre = text[max(0, m.start() - 4):m.start()]
                if re.search(r"(无|不|禁|勿|没有|no |not |without )$", pre, re.I):
                    continue
                return True
            return False

        blush_hit = [t for t in BLUSH_WORDS if _affirmed(t)]
        if re.search(r"两颊[^，。；]{0,6}血色|颊[^，。；]{0,4}红润", text):
            blush_hit.append("两颊血色")
        is_3d = bool(CG_TRIGGER_RE.search(text)) or bool(re.search(r"(3D|写实|国漫|CG|仙侠|玄幻|修仙)", text))
        has_makeup_claim = bool(re.search(r"唐妆|酒晕|桃花妆|飞霞|新娘妆|晒伤妆|微醺妆|甜系|幼态|Q\s*版|chibi", text))
        if blush_hit and is_3d and not has_makeup_claim:
            res.issues.append(Issue(
                "P1", "面部", f"3D / 写实 / 仙侠 + 腮红：{'、'.join(blush_hit[:3])}",
                "3D 写实默认 **0 档（无腮红）**：删掉腮红，改『两颊均匀无色差，血色只在唇』，"
                "反向加 `no blush, no rosy cheeks`；只有甜系/幼态/唐妆新娘才上 2–3 档（face-shapes.md §六）"))

        if is_3d and not has_makeup_claim:
            has_off = bool(re.search(r"无腮红|不加腮红|no blush|no cheek flush|no rosy", text, re.I))
            if not has_off:
                res.issues.append(Issue(
                    "P2", "面部", "3D / 写实未关腮红开关",
                    "不写 `no blush` 模型仍会给两颊加红：反向补 `no blush, no rosy cheeks`，"
                    "或正向写『两颊均匀无色差，血色只在唇』（face-shapes.md §六）"))

    # 4.8) 美瞳体检（见 face-shapes.md §六 / eye-lens.md §一）
    if find_terms(text, CONTACT_WORDS):
        has_struct = bool(re.search(r"虹膜|iris|锁边|limbal|纤维|着色直径", text, re.I))
        has_limbal = bool(re.search(r"锁边|limbal", text, re.I))
        if not has_struct:
            res.issues.append(Issue(
                "P2", "眼部", "写了美瞳，但没写虹膜结构",
                "只写『美瞳』会出一块平涂塑料片；补 `iris fibers radiating from the pupil`（放射纤维）+ 主色与边色两层（eye-lens.md §五）"))
        elif not has_limbal:
            res.issues.append(Issue(
                "P2", "眼部", "有虹膜但没写锁边",
                "补 `thin dark limbal ring`（细深色锁边）；无锁边的虹膜会像贴上去的（eye-lens.md §三）"))

    # 4.9) 2D / 低模写了虹膜纤维（见 eye-lens.md §八 8.1）
    is_2d = bool(re.search(r"赛璐璐|cel shading|anime|二次元|Q\s*版|chibi|扁平|平涂|水墨|像素|低模|low[- ]?poly", text, re.I))
    if is_2d and re.search(r"纤维|fibers?", text, re.I) and re.search(r"虹膜|iris|眼", text, re.I):
        res.issues.append(Issue(
            "P2", "眼部", "2D / 低模取向却写了虹膜纤维",
            "2D 系只留『上眼睑深色弧线 + 一个高光』；纤维属 3D/写实层，写进 2D 必脏（eye-lens.md §八 8.1）"))

    # 4.10) 赤足（见 hand-foot.md §八–§九）
    if BAREFOOT_RE.search(text):
        if not re.search(r"(五趾|五个脚趾|five toes|十趾|10 toes)", text, re.I):
            res.issues.append(Issue(
                "P1", "手足", "赤足了但没写五趾",
                "补 `five toes on each foot`（明确数字是唯一防数错手段），并写趾序（大趾最长 / 第二趾最长）；"
                "见 hand-foot.md §八–§九"))
        elif not re.search(r"(足弓|arch of foot|high arch)", text, re.I):
            res.issues.append(Issue(
                "P2", "手足", "赤足没写足弓",
                "补 `足弓高而连续` / `visible arch of foot`；不写足弓，脚底就是一块平板（hand-foot.md §八）"))

    # 4.11) 持物穿模（见 hand-foot.md §三 / §五）
    if HOLD_RE.search(text) and not CONTACT_RE.search(text):
        res.issues.append(Issue(
            "P2", "手足", "持物没写接触关系（易穿模）",
            "补「四指环握 / 掌心托底 / 指腹贴住 / 柄在掌中」任一；或换动词：握 → 托、搭、扶（hand-foot.md §五）"))

    # 4.12) 高危手势（结构必崩，见 hand-foot.md §四）
    if re.search(r"(十指相扣|十指交叉|手指交叉|fingers? interlocked|interlocking fingers)", text, re.I):
        res.issues.append(Issue(
            "P1", "手足", "十指相扣 / 交叉手指（结构必崩）",
            "改成「双手交叠，指尖相搭」或「双手交握置于膝上」；十指相扣是穿模率最高的手势，"
            "重绘也难救（hand-foot.md §四 高危动作降级表）"))

    # 4.13) 站姿（见 pose.md §二）
    if POSE_RE.search(text) and re.search(r"(站立|站姿|standing)", text, re.I):
        if not POSE_WEIGHT_RE.search(text):
            res.issues.append(Issue(
                "P2", "姿态", "站姿没写重心/三根线",
                "补「重心落在右腿，左腿微屈；肩线与胯线反向」；不写重心，人物就是双脚平均受力的立牌"
                "（pose.md §二）"))

    # 4.13·四) 特效规模锚（见 particles.md §十一 杠杆②）
    if re.search(
            r"(火焰|火柱|火墙|冰晶|冰刺|霜花|雷电|电弧|雷柱|风刃|风卷|水幕|水柱|土墙|藤蔓|"
            r"毒雾|瘴气|黑影|暗影|光柱|圣光|法阵|符阵|冲击波|气浪|粒子|光尘|剑光|刀光|能量涡)", text
    ) and not re.search(
            r"(直径|米|占画面|画面[^，。]{0,4}%|满幅|高约|长约|宽约|占.{0,3}[0-9]{1,2}%)", text):
        res.issues.append(Issue(
            "P2", "特效", "特效没有规模锚（易出脚边小圈）",
            "给一个可量化的尺度：`直径约三米` / `光柱高约十米` / `特效占画面 30%`；"
            "只写『巨大』在模型眼里和『小火苗』没区别（particles.md §十一）"))

    # 4.13·五) 法阵与符文（见 particles.md §十一）
    if re.search(r"(法阵|符阵|阵纹|魔法阵|魔法阵|rune circle|magic circle)", text, re.I):
        if not re.search(r"(抽象|不可读|非文字|几何|abstract|non-readable|geometric|sigil)", text, re.I):
            res.issues.append(Issue(
                "P2", "特效", "法阵没定性为抽象图形（易出乱码）",
                "补「纹样抽象不可读，非文字」或「三重同心圆 + 放射状直线」；不写就会被画成一堆乱码字"
                "（particles.md §十一）"))

    # 4.14) 表情（见 expression-specs.md §一）
    emo = [w for w in EMOTION_WORDS if w in text]
    if emo and purpose in FACE_PURPOSES and not FACE_ACTION_RE.search(text):
        res.issues.append(Issue(
            "P1", "表情", f"只写了情绪词（{'、'.join(emo[:3])}），没有任何面部动作",
            "把情绪拆成 2–3 个区：眉心下压 / 下眼睑上移 / 嘴角上提 2mm；"
            "只给情绪词，出来的是影楼样片脸（expression-specs.md §一）"))

    # 5) 质量词堆砌
    q = find_terms(text, QUALITY_WORDS)
    if len(q) >= 4:
        res.issues.append(Issue("P1", "堆砌",
                                f"画质词堆砌：{'/'.join(q[:6])} 共 {len(q)} 个",
                                "保留 ≤2 个；清晰度靠出图尺寸，不靠词（铁律 5）"))
    elif len(q) == 3:
        res.issues.append(Issue("P2", "堆砌", f"画质词偏多：{'/'.join(q)}", "保留 1–2 个即可"))

    # 6) 动作过量
    verbs = find_terms(text, CN_VERBS) + find_terms(text, EN_VERBS)
    if len(verbs) >= 3:
        res.issues.append(Issue("P1", "动作", f"动作过多：{len(verbs)} 个动词（{'、'.join(verbs[:6])}）",
                                "一张图只讲一个动作；其余拆图或改成状态描述（铁律 2）"))

    # 7) 空词（分两档：纯评价词 P1；"精致/大气"这类用户口语 P2，可要求结构化成词）
    hard_fillers = find_terms(text, FILLER_HARD)
    soft_fillers = find_terms(text, FILLER_SOFT)
    if hard_fillers:
        res.issues.append(Issue("P1", "结构", f"空词无法执行：{'、'.join(hard_fillers[:4])}",
                                "换成可测量词（低饱和/45° 侧逆光/85mm/f2.8），见 04 速查表"))
    if soft_fillers:
        res.issues.append(Issue("P2", "结构", f"口语评价词：{'、'.join(soft_fillers[:4])}",
                                "不是错，但模型不执行；可补一条结构描述（如『精致』→ 边缘干净、金属倒角 1mm）"))

    # 8) 文字期望（先剥离"禁止文字"句，再判断是否真要写字）
    stripped = text
    for fp in TEXT_FORBID_RES + TEXT_NEUTRAL_RES:
        stripped = re.sub(fp, " ", stripped, flags=re.I)
    forbids_text = stripped != text
    wants_text = any(re.search(wp, stripped, re.I) for wp in TEXT_WANT_RES)
    quotes = QUOTE_RE.findall(text)
    if wants_text and forbids_text:
        res.issues.append(Issue("P0", "文字", "既要求写文字又要求无文字",
                                "二选一：赌真文字（引号 + 层级）或转留白后期"))
    elif wants_text and not quotes:
        res.issues.append(Issue("P1", "文字", "提到文字但未用引号写出具体文案",
                                "文案逐字加引号 + 位置 + 层级 + 禁译，见 06"))
    if quotes and not SIZE_HIER_RE.search(text):
        res.issues.append(Issue("P2", "文字", "有文案但未给字号层级", "给主副标题比例（1 : 1/3）"))

    # 9) 多格图：封顶 + 标注层
    if MULTI_RE.search(text):
        if not CAP_RE.search(text):
            res.issues.append(Issue("P1", "多格", "多格图未封顶：只写了格数，没写『仅此 N 格』",
                                    "只写格数是下限不是上限，模型会补第 N+1 格（D41）"))
        if not LABEL_RE.search(text):
            res.issues.append(Issue("P1", "多格", "多格图未排除标注层：格号/箭头/图注会被画进图",
                                    "加『无格号、无箭头、无尺寸标注、无图注』（D43）"))

    # 9.5) 建模向多视图：四项工程条件
    if (MULTI_RE.search(text) and (find_terms(text, MODEL_RE) or ORTHO_RE.search(text))
            and purpose not in SHOWCASE_PURPOSES):
        if not ORTHO_RE.search(text):
            res.issues.append(Issue("P1", "建模", "多视图未写正交投影",
                                    "写 `orthographic projection + no perspective foreshortening + flat even lighting`"))
        if (not POSE_RE.search(text) and not SKELETON_RE.search(text)
                and not ACTION_FREEZE_RE.search(text)):
            res.issues.append(Issue("P1", "建模", "多视图未写 A-Pose / T-Pose",
                                    "只写『A-pose』不够：手臂外张 30° + 掌心朝内 + 五指分开 + 中性表情"))
        if not LANDMARK_RE.search(text):
            res.issues.append(Issue("P2", "建模", "多视图未写统一地标线",
                                    "加 `identical height, feet aligned to one baseline`"))
        if not NEUTRAL_RE.search(text) and not SKELETON_RE.search(text):
            res.issues.append(Issue("P2", "建模", "多视图未写中性表情/闭嘴",
                                    "表情 morph 与口型要从 neutral 起算，加 `neutral expression, mouth closed`"))

    # 9.6) 角色美学：形状语言 / 负空间 / 剪影
    if find_terms(text, CHAR_SUBJECT) and not tech_fig:
        if not find_terms(text, SHAPE_WORDS):
            res.issues.append(Issue("P2", "美学", "人物提示词未定形状语言（圆/方/三角）",
                                    "先定主形再写五官：形状定性格，五官只负责说清楚（见 aesthetics.md）"))
        if find_terms(text, FULLBODY) and not find_terms(text, NEGSPACE):
            res.issues.append(Issue("P2", "美学", "全身人物未写负空间",
                                    "加『肢体之间留出可见空隙，无相切轮廓』，否则手臂易粘躯干"))
        if (purpose == "asset" and purpose not in SHOWCASE_PURPOSES and find_terms(text, FULLBODY)
                and "剪影" not in text and "silhouette" not in text.lower()):
            res.issues.append(Issue("P2", "美学", "资产级全身图未提剪影可读性",
                                    "加 `readable silhouette`；剪影不过关的造型不适合作资产"))

    # 9.7) 灯光参考图：唯一允许"光不一致"的图型
    if LIGHT_REF_RE.search(text):
        if LIGHT_UNIFORM_RE.search(text) and not LIGHT_VARY_RE.search(text):
            res.issues.append(Issue("P1", "图型", "灯光参考图要求各格光位不同，却写了统一光照",
                                    "四格全写平光就成了一张图重复四次；保留姿态/背景/构图统一，逐格写明光位与光比"))

    # 9.8) 材质分区 / 配色图：要纯色分区，不要材质参数
    if MATZONE_RE.search(text):
        hit = find_terms(text, MAT_PARAM_WORDS)
        if hit:
            res.issues.append(Issue("P1", "图型", "材质分区图混入了材质参数（%s）" % "、".join(hit[:3]),
                                    "分区图要『每区单一平涂纯色、无渐变无纹理』；材质数值写进交付说明，不写进提示词"))

    # 9.9) 骨骼视图：AI 给的是关节位置参考，不是 rig
    if SKELETON_RE.search(text):
        hit = find_terms(text, RIG_WORDS)
        if hit or RIG_RE.search(text):
            res.issues.append(Issue("P1", "图型", "骨骼视图写了绑定/权重类术语",
                                    "AI 出不了 rig；只写关节球位置、骨段比例、脊柱曲线，绑定工作在 DCC 里做"))

    # 9.10) 换装图：必须锁死"除服装外全同"
    if OUTFIT_SWAP_RE.search(text) and not SAME_EXCEPT_RE.search(text):
        res.issues.append(Issue("P2", "图型", "换装图未锁死『除服装外全同』",
                                "加『同一姿态、同一角度、同一光照、发型妆容一致，只换衣服』，否则没法横向比较"))

    # 9.11) 低模：面数必须分区，且不许混高模细节
    if LOWPOLY_RE.search(text):
        if not FACET_BUDGET_RE.search(text):
            res.issues.append(Issue("P2", "低模", "低模未写面数分区（哪密哪疏）",
                                    "写『头与手面片细密、躯干与腿为大块平面』；密度均分是廉价感第一来源（见 low-poly.md）"))
        bad = find_terms(LOWPOLY_NEG_RE.sub(" ", text), LOWPOLY_BAD)
        if bad:
            res.issues.append(Issue("P1", "低模", f"低模混入了高模细节：{'、'.join(bad[:3])}",
                                    "低模没有贴图承载细节；改成大块平面 + 三色配色，反向加 pores, embroidery, lace"))

    # 9.12) text→3D：可绑骨条件与固定失败模式
    if T3D_RE.search(text) or purpose == "model3d":
        if not (RIGGABLE_RE.search(text) and LIMB_SEP_RE.search(text)):
            res.issues.append(Issue("P1", "3D生成", "3D 生成未写可绑骨条件（A-Pose + 四肢分离）",
                                    "写 `A-pose, arms 55° out, a clear band of background between arm and torso`，"
                                    "否则自动绑骨直接失败（见 text-to-3d.md）"))
        if not FLOAT_NEG_RE.search(text):
            res.issues.append(Issue("P2", "3D生成", "未排除悬空件/薄片/融合肢体",
                                    "加 `no floating parts, no thin sheets, no fused limbs`——3D 生成的三个固定失败模式"))

    # 9.13) 角色立绘：服装层数与配饰堆叠（立绘最容易堆过头，模型会照单全收）
    if find_terms(text, CHAR_SUBJECT) or find_terms(text, FULLBODY):
        layers = find_terms(text, CLOTH_LAYER_WORDS)
        if len(layers) >= 4:
            res.issues.append(Issue("P1", "服装", f"叠穿层数过多：{'、'.join(layers[:5])}",
                                    "立绘主件 ≤2 层 + 配饰 ≤3 件；层数越多越像一团布（见 outfit-design.md）"))
        acc = find_terms(text, ACCESSORY_WORDS)
        if len(acc) >= 5:
            res.issues.append(Issue("P1", "服装", f"配饰堆叠：{'、'.join(acc[:6])} 共 {len(acc)} 件",
                                    "挑 2–3 件留在剪影上，其余删掉或合成『同色系小饰』；配饰是剪影杀手"))
        elif len(acc) == 4:
            res.issues.append(Issue("P2", "服装", f"配饰 4 件：{'、'.join(acc)}", "建议收敛到 3 件以内"))
        cf = find_affirmed(text, VFX_CLOTH)
        if cf and not find_terms(text, CLOTH_ATTACH):
            res.issues.append(Issue("P2", "服装", f"服饰特效未写附着部位（{'、'.join(cf[:3])}）",
                                    "写清附在哪里：『光缕沿裙缘游走』『符文在袖口亮起』；不写位置会糊满全身"))

    # 9.14) 场景空泛（玄幻/仙侠最容易只给一句"云雾仙山"）
    if ((find_terms(text, CHAR_SUBJECT) or find_terms(text, FANTASY_WORDS))
            and find_terms(text, BACKDROP_WORDS) and not PLAIN_BG_RE.search(text)
            and not find_terms(text, SCENE_DEPTH)):
        res.issues.append(Issue("P2", "场景", "场景未分层（前 / 中 / 远景）",
                                "至少给两层：前景压角（云雾/碎石）+ 主景；只写『仙山背景』会被填成一张灰底"))

    # 9.14·五) 跨族题材混搭：必须声明主题材
    fam_hit = {}
    for fam, words in GENRE_FAMILIES.items():
        hit = [w for w in words if w in text]
        if hit:
            fam_hit[fam] = hit
    if len(fam_hit) >= 2 and not PRIMARY_GENRE_RE.search(text):
        detail = "；".join(f"{k}({'、'.join(v[:2])})" for k, v in fam_hit.items())
        res.issues.append(Issue("P2", "题材", f"跨题材混搭未声明主题材：{detail}",
                                "主题材定配色/材质/服装/场景，次题材只出现在指定局部（见 genre-atlas.md §四）"))

    # 9.15) 玄幻可数实体：数量必须封顶（九条龙写成"龙"会变一条，写"九条"又可能变十几条）
    # 单数（一枚/一个/单只）不需要封顶，只有 ≥2 才可能被加减
    ents = [e for e in COUNT_ENTITY_RE.findall(text) if e[0] not in ("一", "1", "单")]
    if ents and not COUNT_CAP_RE.search(text):
        sample = "、".join(f"{a}{b}{c}" for a, b, c in ents[:3])
        res.issues.append(Issue("P2", "数量", f"可数实体未封顶：{sample}",
                                "写『恰好 N 条/枚，不允许多出第 N+1 个』；模型对『九』这类数字极不稳定"))

    # 9.16) 方位：头顶光环 vs 身后轮盘（最易混，且用户否过一次就会反复长回来）
    halo_ok = bool(HALO_ABOVE_RE.search(strip_negated(text, ["轮盘", "法轮", "光轮", "圆盘"])))
    wheel_ok = bool(find_affirmed(text, ["轮盘", "法轮", "圆盘", "wheel", "disc"]))
    if halo_ok and wheel_ok:
        res.issues.append(Issue("P1", "方位", "头顶光环与身后轮盘同时被肯定描述",
                                "两者互斥：要么『头顶正上方的细环』，要么『身后的法轮』；"
                                "要否掉一个就写『身后不出现任何轮盘』（见 fantasy-elements.md §三）"))
    if halo_ok and HALO_SPOKE_RE.search(text) and not find_terms(text, ["无辐条", "不带辐条", "no spokes"]):
        res.issues.append(Issue("P2", "方位", "光环带辐条/纹饰：容易被画成法轮",
                                "纯光环写『无辐条、无纹饰、由光构成』；确要纹饰就说『纹饰环』并接受它像轮盘"))

    # 9.17) 服装锚点段：写了锚点就要可冻结（分层 + 配色 + 部件）
    if COSTUME_ANCHOR_RE.search(text):
        if not COSTUME_LAYER_RE.search(text):
            res.issues.append(Issue("P2", "服装", "服装锚点缺分层（内/中/外/配饰）",
                                    "没有分层的锚点冻结不住：模型会把『一套衣服』重画成另一套"))
        decl = "，".join(COLOR_DECL_RE.findall(text))
        colors = set(COLOR_NAME_RE.findall(decl or text))
        if len(colors) >= 4:
            res.issues.append(Issue("P2", "服装", f"服装配色超过三色：{'、'.join(list(colors)[:5])}",
                                    "主色 + 辅色 + 点缀色，三色封顶；第四色开始就没有主次"))
    # 多图/系列：写了服装但没锁"同一套服装"
    if MULTI_RE.search(text) and find_terms(text, CHAR_SUBJECT) and not LOCKED_OUTFIT_RE.search(text):
        cf_hit = find_affirmed(text, VFX_CLOTH + CLOTH_MAIN_WORDS)
        if cf_hit and not find_terms(text, ["换装", "多套服装", "outfit variant"]):
            res.issues.append(Issue("P2", "服装", "多视图未锁『同一套服装』",
                                    "普通多视图要锁服装、换装图才换服装：加『同一套服装，款式/配色/配饰完全一致』"))

    # 10) 参考图职责
    if REF_RE.search(text) and not REF_ROLE_RE.search(text):
        res.issues.append(Issue("P1", "参考图", "提到参考图但未声明职责",
                                "写清『只用来确定 X，衣服/背景完全不按这张图』（D44）"))

    # 11) 数量封顶
    if COUNT_RE.search(text) and not TOTAL_RE.search(text):
        res.issues.append(Issue("P2", "数量", "写了数量但未封顶",
                                "加『总数严格等于 N，不允许第 N+1 个、不允许分身』（D46）"))

    # 12) 通用美颜套话（会覆盖人物设定，优先级高于普通空词）
    #     例外：国漫/三渲二体系里「九头身」是比例规格，已点名画风时不报
    cliche = find_terms(text, BEAUTY_CLICHE)
    if cliche and find_terms(text, ANIME_SPEC_WORDS):
        cliche = [c for c in cliche if c != "九头身"]
    if cliche:
        res.issues.append(Issue("P2", "套话",
                                f"通用美颜套话：{'、'.join(cliche[:4])}",
                                "套话会覆盖角色体态设定；但**用户显式点名时以用户为准**——"
                                "只需补一句结构描述（如『网红脸』→ 小V脸、直角鼻、宽双眼皮），不必删除"))

    # 13) 第三方专名（交付稿建议转译）
    auteur = find_terms(text, AUTEUR_WORDS)
    if auteur:
        res.issues.append(Issue("P2", "专名",
                                f"出现第三方作品/作者名：{'、'.join(auteur[:3])}",
                                "探索稿可留；交付稿应转译成参数（光比/焦段/颗粒/饱和度），见 11 §五"))

    # 13) 3D 动漫：路线与皮肤语义
    if ANIME3D_RE.search(text):
        if not ROUTE_RE.search(text):
            res.issues.append(Issue("P1", "3D动漫", "写了 3D 动漫但没点名哪条路线",
                                    "五条路线互斥（三渲二/国漫半写实/皮克斯/风格化手绘3D/全3D写实），"
                                    "用影子写法点名，见 references/character/anime-3d.md"))
        skin = find_terms(SKIN_NEG_RE.sub(" ", text), SKIN_REAL)
        if skin:
            res.issues.append(Issue("P1", "3D动漫", f"3D 动漫写了写实皮肤词：{'、'.join(skin[:3])}",
                                    "会往真人漂；改 smooth stylized skin, no pores，反向加 pores, photorealistic"))

    # 14) 特效层：层数、粒子密度、发光约束
    p_found = find_affirmed(text, VFX_PARTICLE)
    cloth_found = find_affirmed(text, VFX_CLOTH)
    cat_hits = [
        ("粒子", p_found),
        ("光效", find_terms(text, VFX_LIGHT)),
        ("能量", find_terms(text, VFX_ENERGY)),
        ("服饰特效", cloth_found),
    ]
    active = [(n, h) for n, h in cat_hits if h]
    max_cat = 4 if energy == "epic" else 3   # epic 档允许多一层（战斗 KV）
    if len(active) >= max_cat and not find_terms(text, VFX_HIER):
        names = "、".join(n for n, _ in active)
        res.issues.append(Issue("P1", "特效", f"特效类别过多：{names} 共 {len(active)} 类，未分主次",
                                "一层主特效 + 至多一层辅特效；三层以上必脏（见 references/character/vfx.md）"))
    if p_found and not find_terms(text, VFX_DENSITY):
        res.issues.append(Issue("P2", "特效", "写了粒子但没给密度/粒径",
                                "补『稀疏/中等/密集 + 细如尘/可见颗粒 + 方向 + 不遮挡面部』"))
    if find_terms(text, ["发光", "法术光", "剑光", "bloom", "glow"]) and not find_terms(text, HIGHLIGHT_OK):
        res.issues.append(Issue("P2", "特效", "有发光但未约束高光",
                                "加『高光保留细节，无纯白死白，辉光克制』，否则出白块"))

    # 粒子词**按词种**计数（同一词写两遍不是两个粒子；同字不同物更不该合并）
    n_kind = len(set(p_found))
    p1_at = 4 if energy == "epic" else 3
    if n_kind >= p1_at:
        res.issues.append(Issue("P1", "特效", f"粒子词种类 {n_kind} 种（{'、'.join(p_found[:4])}）：密度会叠加",
                                "只留一个粒子词 + sparse + 负向 dense particles, cluttered"))
    elif n_kind >= 2:
        res.issues.append(Issue("P2", "特效", f"粒子词 {n_kind} 种",
                                "克制档建议只留一个；epic 档可留两种主/辅，但要分层写清"))

    # 三约束：主光色 ≤2、介质 ≤2、粒子不遮脸
    light_clauses = [c for c in CLAUSE_SPLIT_RE.split(text) if ("光" in c or "light" in c.lower())]
    light_text = "，".join(light_clauses)
    light_colors = [c for c in LIGHT_COLOR_WORDS if c in light_text]
    if len(light_colors) >= 3 and not LIGHT_COLOR_OK_RE.search(text):
        res.issues.append(Issue("P2", "特效", f"主光色 {len(light_colors)} 种：{'、'.join(light_colors[:4])}",
                                "全场主光色限两种，第三色只做点缀，否则颜色发脏"))
    # 介质按"概念"去重：薄雾与雾是同一层，不能算两层
    media: list[str] = []
    for m in sorted(VFX_MEDIA_WORDS, key=len, reverse=True):
        if m in text and not any(m in f for f in media):
            media.append(m)
    if len(media) >= 3:
        res.issues.append(Issue("P2", "特效", f"介质 {len(media)} 层：{'、'.join(media[:4])}",
                                "介质 ≤2 层（烟/雾/尘/水汽/热浪），叠加会糊成一片"))
    if (p_found or media) and find_terms(text, ["面部", "脸部", "脸", "face"]) and not find_terms(text, FACE_CLEAR):
        res.issues.append(Issue("P2", "特效", "特效可能遮挡面部",
                                "加『粒子不遮挡面部、不在眼前堆积』，否则脸被吃掉"))

    # 动态模糊必须保主体清晰
    if find_terms(text, MOTION_BLUR) and not find_terms(text, SUBJECT_SHARP):
        res.issues.append(Issue("P1", "特效", "写了动态模糊但没保住主体清晰",
                                "改『background motion blur, subject in sharp focus』，否则主体一起糊"))

    # 特效要有环境交互（防"贴图感"）
    if find_terms(text, VFX_PARTICLE + VFX_ENERGY) and not find_terms(text, VFX_INTERACT):
        res.issues.append(Issue("P2", "特效", "特效缺环境交互",
                                "写『在轮廓光里发亮 / 被身体推开 / 压弯草丛 / 在皮肤上投细影』"))

    # 15) 长度（三档；轻微超出只提示，别为了过检删掉用户点名的设计细节）
    tier_idx = LENGTH_TIER_IDX.get(length, 1)
    limit = LENGTH_TIERS.get(platform, LENGTH_TIERS["unknown"])[tier_idx]
    if len(text) > limit:
        over = len(text) / limit
        lvl = "P1" if over > 1.5 else "P2"
        res.issues.append(Issue(lvl, "长度",
                                f"超出 {platform} {length} 档上限：{len(text)} > {limit}",
                                "按 14-compress.md 六刀压：先砍解释句/抽象词/重复形容，"
                                "别为过检删用户点名的设计细节与数量封顶"))

    # 16) 平台硬上限（接口限制，不是建议）
    cap = HARD_CAP.get(platform)
    if cap and len(text) > cap:
        res.issues.append(Issue("P1", "长度",
                                f"超过 {platform} 接口硬上限：{len(text)} > {cap} 字符",
                                "该平台文档写明过长有概率出图异常或不生效，"
                                "必须压到上限内再出图（结构句合并，不改结构项）"))

    # 10) 兜底提醒
    if not find_terms(text, ["不出现", "无文字", "无可读", "无任何", "no text", "no lettering",
                             "--no", "排除", "禁止", "无格号", "无标签",
                             "保持不变", "exactly the same", "keep the same", "unchanged"]):
        res.issues.append(Issue("P2", "结构", "未写任何排除/反向",
                                "至少排除：文字、水印、多余物体、变形"))

    # 排序：P0 → P1 → P2
    order = {"P0": 0, "P1": 1, "P2": 2}
    res.issues.sort(key=lambda i: order[i.level])
    return res


# ---------------------------------------------------------------- 自动规避版

AUTO_RATIO = {
    "portrait": "2:3", "avatar": "1:1", "poster": "3:4", "cover": "9:16",
    "banner": "16:9", "wallpaper": "16:9", "ecommerce": "1:1", "infographic": "4:5",
    "character_sheet": "16:9", "turnaround": "16:9", "profile_page": "16:9",
    "asset": "1:1", "model3d": "1:1", "general": "3:4", "article": "3:4",
    "edit": "3:4", "profile_page": "16:9",
}

QUALITY_FILLERS = ["8k", "4k", "16k", "ultra detailed", "ultra-detailed", "masterpiece",
                   "best quality", "high quality", "hdr", "超高清", "极致细节", "杰作",
                   "大师作品", "最高画质", "超精细", "电影级画质"]

HARD_FILLERS = ["高级感", "大气", "唯美", "艺术感强烈", "氛围感拉满", "极致", "完美",
                "史诗感", "大片感", "惊艳", "绝美"]

SOFT_FILLERS = ["很好看", "漂亮", "帅气", "仙女", "女神", "惊艳全场", "美到窒息"]

DEFAULT_LIGHT = "主光自左前 45°，5600K，光比 1:3"
DEFAULT_LIGHT_EN = "key light from front-left 45 degrees, 5600K, 1:3 lighting ratio"
DEFAULT_CAMERA_EN = "eye level, medium shot, 85mm f/2.8"
DEFAULT_NEG_EN = "no text, no watermark, no extra people, no duplicated limbs, no deformation"
DEFAULT_NEG_SD = "Negative prompt: text, watermark, extra people, deformed, extra fingers, blurry"
DEFAULT_CAMERA = "齐眼高度，中景，85mm f/2.8"
DEFAULT_NEG = "画面中不出现任何文字、水印、多余人物、重复肢体，不变形"
PLACEHOLDER_FACE = "颧弓不外扩，下颌线干净，面部折叠度中等"


def _looks_en(t: str) -> bool:
    en = len(re.findall(r"[A-Za-z]", t))
    zh = len(re.findall(r"[\u4e00-\u9fff]", t))
    return en > 2 * zh


def _tidy(t: str) -> str:
    t = re.sub(r"[，,]{2,}", "，", t)
    t = re.sub(r"[；;]{2,}", "；", t)
    t = re.sub(r"[。\.]{2,}", "。", t)
    t = re.sub(r"[，,、；;]\s*。", "。", t)
    t = re.sub(r"。\s*[，,、；;]", "。", t)
    t = t.replace("，。", "。").replace("；。", "。")
    t = re.sub(r"(一个|一位|一名|一只|一幅|一张)的", r"\1", t)
    t = re.sub(r"^[，,、；;\s]+", "", t)
    t = re.sub(r"[，,、；;\s]+$", "", t)
    if t and t[-1] not in "。.!！?？":
        t += "。"
    return t.strip()


def autofix(text: str, platform: str, purpose: str, res: "Result",
            length: str = "standard", energy: str = "restrained",
            mj_version: str = "8.2") -> dict:
    """按机检结论生成规避版：能删改的直接改，需创作判断的单独列出。

    只做两类事：
      硬修复 —— 删除冲突词 / 违规参数 / 堆砌词，不新增内容
      补齐   —— 补结构性必备项（画幅 / 光 / 镜头 / 反向），用通用默认值
    其余（长度超限、动作过多、文字冲突、需换人设）一律进"待你确认"。
    """
    t = text
    changes: list[tuple[str, str]] = []
    unresolved: list[str] = []
    msgs = [i.msg for i in res.issues]

    def remove(pattern: str, desc: str) -> None:
        nonlocal t
        new = re.sub(pattern, "", t, flags=re.I)
        if new != t:
            t = new
            changes.append(("删除", desc))

    def append(sentence: str, desc: str) -> None:
        nonlocal t
        if sentence.split("，")[0][:6] in t:
            return
        if _looks_en(t + " " + sentence):
            if sentence[:1].islower():
                sentence = sentence[:1].upper() + sentence[1:]
            t = t.rstrip(".。,，; ") + ". " + sentence.rstrip(".") + "."
        else:
            t = t.rstrip("。.，, ") + "。" + sentence.rstrip("。.") + "。"
        changes.append(("补齐", desc))

    # ---- 硬修复：删
    if any("腮红" in m for m in msgs):
        pat = r"[，,；;]?[^，,；;。]{0,10}(?:腮红|红晕|微醺妆|晒伤妆|红扑扑|两颊[^，,；;。]{0,6}血色)[^，,；;。]{0,10}"
        new_t = re.sub(pat, "，两颊均匀无色差，血色只在唇", t)
        if new_t != t:
            t = new_t
            changes.append(("改写", "腮红 → 『两颊均匀无色差，血色只在唇』"))
        if not re.search(r"无腮红|no blush|no cheek flush", t, re.I):
            append("无腮红、无红晕、两颊无成团红色", "反向：关闭腮红")
    elif any("未关腮红开关" in m for m in msgs):
        append("no blush, no rosy cheeks, even skin tone", "反向：no blush（关腮红）")

    if any("十指相扣" in m or "交叉手指" in m for m in msgs):
        new_t = re.sub(r"(?:双手)?(十指相扣|十指交叉|手指交叉|fingers? interlocked|interlocking fingers)",
                       "双手交叠，指尖相搭", t, flags=re.I)
        if new_t != t:
            t = new_t
            changes.append(("改写", "十指相扣 → 『双手交叠，指尖相搭』"))
    if any("虹膜纤维" in m for m in msgs):
        remove(r"[，,；;]?[^，,；;。]{0,6}(?:放射)?纤维[^，,；;。]{0,6}", "虹膜纤维（2D 写了会脏）")
    q_hits = sum(1 for w in QUALITY_FILLERS if re.search(re.escape(w), t, re.I))
    if any("画质词" in m for m in msgs) or q_hits >= 3:
        for w in QUALITY_FILLERS:
            remove(r"[，,、\s]*" + re.escape(w), f"画质堆砌词『{w}』")
    if any("空词无法执行" in m for m in msgs):
        for w in HARD_FILLERS:
            remove(r"[，,、\s]*" + re.escape(w) + r"(?:的|地)?", f"空词『{w}』")
    if any("口语评价词" in m for m in msgs):
        for w in SOFT_FILLERS:
            remove(r"[，,、\s]*" + re.escape(w) + r"(?:的|地)?", f"口语评价词『{w}』")
    if any("不使用 --ar" in m for m in msgs):
        remove(r"\s*--ar\s+\d+:\d+", "--ar 参数（该平台不支持）")

    t = _tidy(t)

    # ---- 补齐：只补结构性必备项
    if any(("缺画幅" in m) for m in msgs):
        r = AUTO_RATIO.get(purpose, "3:4")
        if _looks_en(t):
            t = t.rstrip(".。,，; ") + ", " + r + "."
        else:
            t = t.rstrip("。.，, ") + "，" + r + "。"
        changes.append(("补齐", f"画幅 {r}"))
    en = _looks_en(text)
    if any(("缺光段" in m or "有光但无光位" in m) for m in msgs):
        append(DEFAULT_LIGHT_EN if en else DEFAULT_LIGHT, "光位 + 色温 + 光比")
    if any("缺镜头段" in m for m in msgs):
        append(DEFAULT_CAMERA_EN if en else DEFAULT_CAMERA, "景别 + 机位 + 焦段")
    if any("SD 未给反向字段" in m for m in msgs):
        append(DEFAULT_NEG_SD, "SD 独立反向字段")
    elif any("未写任何排除" in m for m in msgs):
        append(DEFAULT_NEG_EN if en else DEFAULT_NEG, "反向排除句")
    if any("站姿没写重心" in m for m in msgs):
        append("重心落在右腿，左腿微屈，肩线与胯线反向，三个面不同向" if not _looks_en(t)
               else "contrapposto, weight on the right leg, hips tilted, shoulders counter-tilted",
               "站姿补齐重心与三根线")
    if any("赤足了但没写五趾" in m for m in msgs):
        append("five toes on each foot, big toe the longest" if _looks_en(t)
               else "五趾，大脚趾最长，趾缝清晰", "赤足补齐五趾与趾序")
    if any("赤足没写足弓" in m for m in msgs):
        append("visible arch of foot" if _looks_en(t)
               else "足弓高而连续，内侧一道新月弧线", "赤足补齐足弓")
    if any("既没写脸型也没写骨相" in m for m in msgs):
        if CG_TRIGGER_RE.search(t) or re.search(r"仙侠|玄幻|国漫|3D|CG|写实|CG|厚涂", t):
            append(PLACEHOLDER_FACE, "中性骨相句（占位，建议按人设替换）")
        else:
            unresolved.append("缺脸型骨相：按人设补「脸型 + 颧弓/下颌线/折叠度」两点（2D 用脸型词，3D/写实用折叠度）")

    # ---- 需创作判断，无法自动
    for m in msgs:
        if ("长度" in m and "上限" in m):
            unresolved.append("长度超限：需人工压缩（先砍解释句与重复形容）")
        elif "动作过多" in m:
            unresolved.append("动作过多：需二选一（一条视频/一张图只留一个主要动作）")
        elif "既要求写文字又要求无文字" in m:
            unresolved.append("文字冲突：决定「要字」还是「不要字」")
        elif "MJ 没有 negative prompt" in m:
            unresolved.append("MJ 负向：需改为 `--no a,b,c` 写法")
        elif "美瞳，但没写虹膜结构" in m:
            unresolved.append("美瞳缺结构：补「放射纤维 + 主色/边色两层」")
        elif "有虹膜但没写锁边" in m:
            unresolved.append("美瞳缺锁边：补「细深色锁边」")
        elif "只写了情绪词" in m:
            unresolved.append("只写情绪词：补 2–3 个面部动作（眉心下压 / 下眼睑上移 / 嘴角上提 2mm）")
        elif "持物没写接触关系" in m:
            unresolved.append("持物缺接触关系：补『四指环握 / 掌心托底 / 指腹贴住』，或把「握」改成「托、搭、扶」")
        elif "缺风格段" in m:
            unresolved.append("缺风格段：需定一个风格族（写实摄影 / 二次元 / 3D 渲染 / 国风 / 平面）")
        elif "场景未分层" in m:
            unresolved.append("场景未分层：补「前景压角 + 中景 + 远景」三层")
        elif "多格图未封顶" in m:
            unresolved.append("多格未封顶：补「仅此 N 格，不加额外画格」")
        elif "模态" in m or "串味" in m:
            unresolved.append("风格串味：需决定保留哪一种画法")

    fixed = _tidy(t)
    fixed_res = lint(fixed, platform, purpose, length, energy, mj_version)
    return {
        "text": fixed,
        "changes": changes,
        "unresolved": unresolved,
        "score_before": res.score,
        "score_after": fixed_res.score,
        "issues_after": [i.as_dict() for i in fixed_res.issues],
        "counts_after": fixed_res.counts,
    }


def render_fix(orig: "Result", fix: dict, as_json: bool = False) -> str:
    if as_json:
        return json.dumps({
            "score_before": fix["score_before"],
            "score_after": fix["score_after"],
            "counts_after": fix["counts_after"],
            "changes": [{"op": op, "what": w} for op, w in fix["changes"]],
            "unresolved": fix["unresolved"],
            "fixed_prompt": fix["text"],
            "issues_after": fix["issues_after"],
        }, ensure_ascii=False, indent=2)

    lines = ["=== 自动规避版 ===",
             f"原判分：{fix['score_before']} → 规避版：{fix['score_after']}"
             f"   [P0×{fix['counts_after']['P0']} P1×{fix['counts_after']['P1']} P2×{fix['counts_after']['P2']}]"]
    if fix["changes"]:
        lines.append(f"已改 {len(fix['changes'])} 处：")
        for op, w in fix["changes"]:
            lines.append(f"  · {op}：{w}")
    else:
        lines.append("机检未发现可自动修复项。")
    if fix["unresolved"]:
        lines.append(f"需你确认 {len(fix['unresolved'])} 条（不自动改，涉及创作判断）：")
        for u in fix["unresolved"]:
            lines.append(f"  · {u}")
    lines += ["", "—— 规避版全文（可直接粘）——", fix["text"], ""]
    lines.append("（自动改的是「结构与冲突」，不是「人设」；补齐项用的是通用默认值，可按需替换）")
    return "\n".join(lines)


# ---------------------------------------------------------------- 输出

def render(res: Result, as_json: bool = False) -> str:
    if as_json:
        return json.dumps({
            "platform": res.platform,
            "purpose": res.purpose,
            "length": res.length,
            "tier": res.tier,
            "score": res.score,
            "verdict": res.verdict,
            "counts": res.counts,
            "issues": [i.as_dict() for i in res.issues],
        }, ensure_ascii=False, indent=2)

    c = res.counts
    lines = [
        "=== 提示词机检 ===",
        f"平台：{res.platform} ｜ 用途：{res.purpose} ｜ 长度：{res.length} 字（{res.tier} 档）",
        f"得分：{res.score} / 100   [P0×{c['P0']} P1×{c['P1']} P2×{c['P2']}]   判定：{res.verdict}",
        "",
    ]
    if not res.issues:
        lines.append("未发现问题。仍建议按 10-eval.md 的 30 项人工过一遍。")
    for i in res.issues:
        lines.append(f"[{i.level}] {i.kind}：{i.msg}")
        if i.hint:
            lines.append(f"        → {i.hint}")
    if c["P0"]:
        lines += ["", "⚠ P0 未清零不许交付；修完请重跑一次。"]
    lines += ["", "（启发式检查，命中后请人工复核）"]
    return "\n".join(lines)


# ---------------------------------------------------------------- 自测

FIX_TESTS = [
    {"name": "规避版：堆砌 + 腮红 + 缺结构",
     "text": "3D国漫，超写实，8k, masterpiece, 一个唯美的仙侠女修，两颊腮红明显，站在云海天阶，高级感，大气",
     "platform": "seedream", "purpose": "portrait", "min_after": 90, "min_changes": 3},
    {"name": "规避版：SD 的 --ar 应被删除",
     "text": "product photo, ceramic cup, oak table, softbox left 45deg, 85mm f/5.6, --ar 3:4",
     "platform": "sd", "purpose": "poster", "min_after": 80, "min_changes": 1},
    {"name": "规避版：2D 写虹膜纤维应被删",
     "text": "日系赛璐璐，平涂，少女特写，浅棕虹膜带放射纤维，细深色锁边，一个锐利高光，主光左上45度，5600K，光比1:3，85mm f2.8，1:1，无文字无水印",
     "platform": "seedream", "purpose": "portrait", "min_after": 95, "min_changes": 1},
    {"name": "规避版：好词不该被改动",
     "text": ("3D 国漫电影级，PBR 材质。女剑修立于冰裂岩台，右手握剑斜指地面；丹凤眼，睑裂长宽比 2.2:1，"
              "内眦下勾、外眦上挑 10°；长鹅蛋脸，颧弓不外扩，下颌线薄；银白长发高束，月白交领长袍。"
              "前景断剑斜插占 12%，远景云海占 1/8。顶光柔冷 6500K，光比 1:4。齐眼高度，中景，35mm 深焦。2:3，无腮红，无文字。"),
     "platform": "seedream", "purpose": "portrait", "min_after": 96, "min_changes": 0},
    {"name": "规避版：站姿自动补重心",
     "text": ("3D国漫，女剑修站立，长鹅蛋脸，颧弓不外扩，下颌线薄，两颊无色差，无腮红，"
              "月白长袍，主光左前45度6500K光比1:4，齐眼高度，中景，85mm f2.8，2:3，无文字"),
     "platform": "seedream", "purpose": "portrait", "min_after": 98, "min_changes": 1},
    {"name": "规避版：赤足自动补五趾",
     "text": ("3D国漫，女修赤足立于石阶，长鹅蛋脸，颧弓不外扩，下颌线薄，两颊无色差，无腮红，"
              "月白长袍，主光左前45度6500K光比1:4，85mm f2.8，2:3，无文字"),
     "platform": "seedream", "purpose": "portrait", "min_after": 96, "min_changes": 1},
    {"name": "规避版：十指相扣改交叠相搭",
     "text": ("3D国漫，女子双手十指相扣，长鹅蛋脸，颧弓不外扩，下颌线薄，两颊无色差，无腮红，主光左前45度5600K光比1:3，"
              "齐眼高度，中景，85mm f2.8，2:3，无文字"),
     "platform": "seedream", "purpose": "portrait", "min_after": 96, "min_changes": 1},
    {"name": "规避版：两颊血色应改写为『血色只在唇』",
     "text": ("3D 国漫电影级，PBR 材质。女剑修，长鹅蛋脸，颧弓不外扩，下颌线薄，两颊极淡血色；"
              "月白交领长袍。前景断剑占 12%，远景云海占 1/8。顶光柔冷 6500K，光比 1:4。"
              "齐眼高度，中景，35mm 深焦。2:3，无文字。"),
     "platform": "seedream", "purpose": "portrait", "min_after": 95, "min_changes": 1},
]

SELF_TESTS = [
    {"name": "规则：特效缺规模锚应报",
     "text": ("3D国漫，女修周身巨大火焰，长鹅蛋脸，颧弓不外扩，下颌线薄，两颊无色差，无腮红，"
              "主光左前45度5600K光比1:7，齐眼高度，中景，85mm f2.8，2:3，无文字"),
     "platform": "seedream", "purpose": "portrait", "expect_code": "特效"},

    {
        "name": "好词：产品摄影（应高分）",
        "text": ("商业产品摄影，一只磨砂琥珀玻璃精华瓶，立在浅米色洞石台面上，瓶身凝结细密水珠，"
                 "背景为暖灰墙面，极简风格，左侧 45° 大面积柔光加右侧轮廓光，光比 1:3，5600K，"
                 "85mm 镜头 f/5.6，略俯 15°，主体占画面 55%，右下留负空间，低饱和暖中性。"
                 "画面中不出现任何文字与标志。3:4"),
        "platform": "mj", "purpose": "poster", "expect_max_p0": 0,
    },
    {
        "name": "坏词：串味 + 堆砌 + 空词",
        "text": ("超写实摄影，一个唯美的动漫少女，8k, ultra detailed, masterpiece, best quality, hdr，"
                 "白天夜景都有，逆光正面光，高级感大气"),
        "platform": "mj", "purpose": "poster", "expect_min_p0": 2,
    },
    {
        "name": "语法：MJ 喂权重括号",
        "text": ("editorial photo of (a ceramic cup:1.3) on oak table, window light from left, "
                 "85mm f/2.8, 3:4 --ar 3:4"),
        "platform": "mj", "purpose": "general", "expect_code": "语法",
    },
    {
        "name": "语法：SD 喂 --ar",
        "text": ("product photo, ceramic cup, oak table, softbox left 45deg, 85mm, f/5.6, --ar 3:4"),
        "platform": "sd", "purpose": "general", "expect_code": "语法",
    },
    {
        "name": "文字：提文案没引号",
        "text": ("3:4 海报，秋日市集主视觉，暖黄串灯，45° 侧逆光，85mm，标题写秋日市集四个大字"),
        "platform": "seedream", "purpose": "poster", "expect_code": "文字",
    },
    {
        "name": "画幅：只写竖版",
        "text": ("竖版海报，咖啡杯，侧光，85mm 特写，写实摄影，暖调"),
        "platform": "seedream", "purpose": "poster", "expect_code": "结构",
    },
    {
        "name": "多格：未封顶 + 未排除标注",
        "text": ("画面为 4 格并排，每格一个全身视图，27 岁成年女性 6.5 头身，"
                 "左侧 45° 侧光，光比 1:4，5600K，85mm，写实摄影，3:4"),
        "platform": "nano_banana", "purpose": "asset", "expect_code": "多格",
    },
    {
        "name": "参考图：未声明职责",
        "text": ("参考图 1 是角色定版，请按它生成一张 3:4 海报，85mm 侧光，写实摄影，不出现文字"),
        "platform": "seedream", "purpose": "poster", "expect_code": "参考图",
    },
    {
        "name": "套话：九头身 + 网红脸",
        "text": ("3:4 人像，九头身，网红脸，顶级美女，85mm，45° 侧光，光比 1:3，写实摄影，无文字"),
        "platform": "sd", "purpose": "portrait", "expect_code": "套话",
    },
    {
        "name": "3D动漫：只写 3D 没写路线",
        "text": ("3D 动漫人物，少女，7 头身，站在窗前，85mm，侧光，3:4，无文字"),
        "platform": "seedream", "purpose": "portrait", "expect_code": "3D动漫",
    },
    {
        "name": "特效：多层叠加未分主次",
        "text": ("3:4 人物全身，7 头身，45° 侧光，85mm，写实摄影。"
                 "粒子：火星飞散；体积光；气浪扩散；衣摆上扬；剑光发光，高光有细节。"),
        "platform": "seedream", "purpose": "asset", "expect_code": "特效",
    },
    {
        "name": "建模：多视图缺正交与姿态",
        "text": ("角色建模参考图，四视图并排，正面、侧面、背面、3/4侧，仅此 4 格，"
                 "画面内无格号、无箭头、无图注。7 头身，85mm，侧光，3:4"),
        "platform": "seedream", "purpose": "asset", "expect_code": "建模",
    },
    {
        "name": "美学：人物无形状语言与负空间",
        "text": ("3:4 全身立绘，少女，鹅蛋脸，柳叶眉，凤眼，85mm，45° 侧光，写实摄影，无文字"),
        "platform": "seedream", "purpose": "portrait", "expect_code": "美学",
    },
    {
        "name": "图型：灯光参考图写了统一平光",
        "text": ("16:9 灯光参考图，4 格横排，仅此 4 格。同一角色正面半身，"
                 "四格统一平光，光比 1:3，浅灰背景。无格号、无箭头、无文字"),
        "platform": "seedream", "purpose": "asset", "expect_code": "图型",
    },
    {
        "name": "图型：材质分区图混入材质参数",
        "text": ("1:1 材质分区图，同一角色正面，纯色分区标记：上身深墨绿、下身浅灰。"
                 "外套 roughness 0.7、金属件 metalness 1.0。orthographic，纯白背景。无文字"),
        "platform": "seedream", "purpose": "asset", "expect_code": "图型",
    },
    {
        "name": "图型：骨骼视图写了绑定权重",
        "text": ("16:9 骨骼视图，三格横排，正面侧面背面。半透明皮肤叠加骨骼，"
                 "标注骨骼层级与控制器，权重按 1.0 分配。orthographic，平光。无文字"),
        "platform": "seedream", "purpose": "asset", "expect_code": "图型",
    },
    {
        "name": "图型：换装图未锁死变量",
        "text": ("16:9 换装图，2 行 3 列共 6 格，仅此 6 格。角色展示六套服装："
                 "便服、正装、居家、运动、礼服、战斗装。浅灰背景，无格号、无文字"),
        "platform": "seedream", "purpose": "asset", "expect_code": "图型",
    },
    {
        "name": "低模：未分面数 + 混高模细节",
        "text": ("低模风格角色，low poly，全身立绘，三色配色，外套有刺绣细节与蕾丝镂空，"
                 "单一硬光从左上方，3:4，无文字"),
        "platform": "seedream", "purpose": "portrait", "expect_code": "低模",
    },
    {
        "name": "3D生成：缺四肢分离",
        "text": ("生成3D模型，风格化机械师，game asset，宽肩窄腰，帆布外套，"
                 "哑光金属护腕，无场景，无文字，无底座"),
        "platform": "unknown", "purpose": "model3d", "expect_code": "3D生成",
    },
    {
        "name": "多格：中文数字封顶应被识别",
        "text": ("三视图设定稿，三个全身立绘并排，仅此三格，不增加任何额外画格，"
                 "无格号、无箭头、无图注。画幅比例 3:4。左上45度柔光，平视机位，全身景别，中长焦，写实摄影。"),
        "platform": "seedream", "purpose": "turnaround", "expect_no_code": "多格",
    },
    {
        "name": "特效：雪花扣/雪花纹不算粒子",
        "text": ("三视图设定稿。仅此3格，无格号。画幅比例 3:4。左上45度柔光，平视机位，全身景别，写实风格。"
                 "裙面绣雪花纹，鞋头是六瓣雪花扣的水晶鞋。"),
        "platform": "seedream", "purpose": "turnaround", "expect_no_code": "特效",
    },
    {
        "name": "服装：三层叠穿 + 五件配饰",
        "text": ("3:4 全身立绘，少女，法袍，外罩纱袖，腰封，披帛，内衬层。"
                 "肩饰、腰饰、腕饰、流苏、银链俱全。左上45度柔光，85mm f/2，写实摄影，无文字。"),
        "platform": "seedream", "purpose": "portrait", "expect_code": "服装",
    },
    {
        "name": "图型：展示型设定稿不套建模五项",
        "text": ("三视图设定稿，三个全身立绘并排，仅此三格，无格号无箭头。orthographic，画幅比例 3:4。"
                 "左上45度柔光，平视机位，全身景别，写实摄影。"),
        "platform": "seedream", "purpose": "turnaround", "expect_no_code": "建模",
    },
    {
        "name": "冲突：否定式'无广角畸变'不算广角",
        "text": "3:4 全身，少女，写实摄影，左上45度柔光，眼平机位，中长焦85mm。无广角畸变，无文字。",
        "platform": "seedream", "purpose": "portrait", "expect_no_code": "冲突",
    },
    {
        "name": "玄幻：九条龙未封顶",
        "text": ("3:4 玄幻女帝，九条冰龙环绕，长剑，头饰三枚冰晶。"
                 "左上45度侧逆光，85mm，3D 国漫半写实，无文字。"),
        "platform": "seedream", "purpose": "portrait", "expect_code": "数量",
    },
    {
        "name": "玄幻：九条龙已封顶应放过",
        "text": ("3:4 玄幻女帝，恰好九条冰龙环绕，不允许多出第十条。"
                 "左上45度侧逆光，85mm，3D 国漫半写实，无文字。"),
        "platform": "seedream", "purpose": "portrait", "expect_no_code": "数量",
    },
    {
        "name": "方位：头顶光环与身后轮盘同时肯定",
        "text": ("3:4 玄幻女帝，头顶正上方一枚双层光环，身后一轮巨大法轮缓缓转动。"
                 "左上45度侧逆光，85mm，3D 国漫半写实，无文字。"),
        "platform": "seedream", "purpose": "portrait", "expect_code": "方位",
    },
    {
        "name": "方位：否掉轮盘后不报冲突",
        "text": ("3:4 玄幻女帝，头顶正上方一枚双层纯光环，由光构成、无辐条；"
                 "身后不出现任何轮盘。左上45度侧逆光，85mm，3D 国漫半写实，无文字。"),
        "platform": "seedream", "purpose": "portrait", "expect_no_code": "方位",
    },
    {
        "name": "特效：epic 档三种粒子不报 P1",
        "text": ("3:4 战斗 KV，主特效为冰晶尘与碎晶自脚下升腾，辅特效为余烬飘落，"
                 "分层写清主辅；三层特效；面部不遮挡。"
                 "右后侧逆光，光比 1:5，85mm，3D 国漫半写实，无文字。"),
        "platform": "seedream", "purpose": "portrait", "energy": "epic",
        "expect_no_p1_code": "特效",
    },
    {
        "name": "服装：锚点段缺分层",
        "text": ("3:4 全身立绘，少女。【服装锚点】深蓝短外套、黑色高腰短裤。"
                 "左上45度柔光，85mm，写实摄影，无文字。"),
        "platform": "seedream", "purpose": "portrait", "expect_code": "服装",
    },
    {
        "name": "题材：仙侠 + 赛博未声明主次",
        "text": ("3:4 全身，仙侠女修，义体左臂，赛博霓虹。"
                 "左上45度柔光，85mm，3D 国漫半写实，无文字。"),
        "platform": "seedream", "purpose": "portrait", "expect_code": "题材",
    },
    {
        "name": "题材：声明主题材后应放过",
        "text": ("3:4 全身，主题材为仙侠，次题材赛博仅左臂义体。"
                 "左上45度柔光，85mm，3D 国漫半写实，无文字。"),
        "platform": "seedream", "purpose": "portrait", "expect_no_code": "题材",
    },
    {
        "name": "长度：超过即梦接口硬上限",
        "text": ("3:4 " + "云海浮空仙山碎石" * 100 + " 左上45度柔光，85mm，无文字。"),
        "platform": "seedream", "purpose": "portrait", "length": "long",
        "expect_code": "长度",
    },
    {
        "name": "套话：国漫里九头身是比例规格，不报套话",
        "text": ("3:4 全身，顶级院线级3D国漫风，九头身，银白长发剑修，月白广袖长裙。"
                 "左上45度柔光，85mm，PBR材质，无文字。"),
        "platform": "seedream", "purpose": "portrait", "expect_no_code": "套话",
    },
    {
        "name": "改图：edit 用途不查镜头与风格（沿用原图）",
        "text": ("Edit for a product page hero, 3:4. Replace the background with a plain "
                 "light-grey studio backdrop. Match the original soft side light and 5200K. "
                 "Keep the face, hair, pose and framing exactly the same."),
        "platform": "gpt_image", "purpose": "edit",
        "expect_no_code": "结构",
    },
    {
        "name": "数量：否定式计数『第二个人物』不报",
        "text": ("3:4 全身，一位女剑修站在石阶上，手臂与躯干间留出空隙。"
                 "左上45度柔光，85mm，3D 国漫，画面中不出现第二个人物与文字。"),
        "platform": "seedream", "purpose": "portrait", "expect_no_code": "数量",
    },
    {
        "name": "长度：可灵网页端硬上限 500 字符",
        "text": ("3:4 " + "云海浮空仙山碎石" * 70 + " 左上45度柔光，85mm，无文字。"),
        "platform": "kling", "purpose": "portrait", "length": "long",
        "expect_code": "长度",
    },
    {
        "name": "数量：剑影封顶后应放过",
        "text": ("3:4 全身，仙侠女修，主剑一柄，另有虚影恰好8柄，外层五柄等距成环、"
                 "内层三柄略高，总数严格等于9，不允许第10柄。"
                 "左上45度柔光，85mm，3D 国漫，无文字。"),
        "platform": "seedream", "purpose": "portrait", "expect_no_code": "数量",
    },
    {
        "name": "MJ V8：--cref 已废（P0）",
        "text": ("editorial portrait of a woman in a black coat, 85mm, window light from left "
                 "--ar 3:4 --raw --cref https://example.com/a.jpg --v 8.2"),
        "platform": "mj", "purpose": "portrait", "expect_code": "MJ", "expect_min_p0": 1,
    },
    {
        "name": "MJ V8：多提示词 :: 失效（P0）",
        "text": ("a woman in a black coat::2 a rainy street::1, 85mm, neon reflections "
                 "--ar 3:4 --raw --v 8.2"),
        "platform": "mj", "purpose": "general", "expect_code": "MJ",
    },
    {
        "name": "MJ：数字风格码缺 --sv",
        "text": ("editorial portrait of a woman, 85mm, soft window light "
                 "--ar 4:5 --raw --sref 1234567890 --sw 120"),
        "platform": "mj", "purpose": "general", "expect_code": "MJ",
    },
    {
        "name": "MJ：英文正文超 60 词",
        "text": ("a woman in a black coat standing on a wet street at night " * 6
                 + "--ar 3:4 --raw"),
        "platform": "mj", "purpose": "general", "expect_code": "MJ",
    },
    {
        "name": "MJ V7：--oref 应放过（版本感知）",
        "text": ("editorial portrait of a woman, 85mm, window light from left "
                 "--ar 3:4 --oref https://example.com/a.jpg --ow 200 --v 7"),
        "platform": "mj", "purpose": "general", "expect_no_code": "MJ",
        "mj_version": "7",
    },
    {
        "name": "CG：三个引擎并列",
        "text": ("产品 CG，Octane 渲染，Unreal Engine 5，V-Ray，阳极氧化铝机身，"
                 "左侧 45° 柔光箱，85mm f/8，3:4"),
        "platform": "seedream", "purpose": "ecommerce", "expect_code": "CG",
    },
    {
        "name": "CG：SSS 没配定向光",
        "text": ("3D 渲染，subsurface scattering 皮肤，陶瓷质感，85mm，浅景深，3:4"),
        "platform": "seedream", "purpose": "portrait", "expect_code": "CG",
    },
    {
        "name": "CG：单引擎 + 材质三件应放过",
        "text": ("产品 CG，KeyShot 渲染。哑光黑桌面音箱放在磨砂石台上。"
                 "材质：阳极氧化铝网罩（细密网孔、边缘微磨损）；黑色硅胶底座；顶面玻璃触控板带 clearcoat。"
                 "光：左前方 45° 大面积柔光箱，5600K。镜头：85mm f/8，略俯 15°，旁边一枚硬币。3:4，无文字。"),
        "platform": "seedream", "purpose": "ecommerce", "expect_no_code": "CG",
    },
    {
        "name": "异瞳：撞反向词 asymmetric eyes 应报冲突",
        "text": ("异色瞳角色特写，左眼冰蓝右眼蜜金，冷白皮，85mm 半身，45° 侧光，"
                 "dramatic portrait，2:3。反向：asymmetric eyes, deformed face"),
        "platform": "sd", "purpose": "portrait", "expect_code": "冲突",
    },
    {
        "name": "异瞳：删掉护栏词后应放过",
        "text": ("异色瞳角色特写，heterochromia，左眼冰蓝右眼蜜金，冷白皮，85mm 半身，"
                 "45° 侧光，dramatic portrait，2:3。反向：deformed face, cross-eyed"),
        "platform": "sd", "purpose": "portrait", "expect_no_code": "异瞳设定撞反向词",
    },
]


def self_test() -> int:
    failed = 0
    for case in SELF_TESTS:
        r = lint(case["text"], case["platform"], case["purpose"],
                 case.get("length", "standard"), case.get("energy", "restrained"),
                 case.get("mj_version", "8.2"))
        p0 = r.counts["P0"]
        ok = True
        if "expect_max_p0" in case and p0 > case["expect_max_p0"]:
            ok = False
        if "expect_min_p0" in case and p0 < case["expect_min_p0"]:
            ok = False
        if "expect_code" in case and not any(i.kind == case["expect_code"] for i in r.issues):
            ok = False
        if "expect_no_code" in case and any(i.kind == case["expect_no_code"] for i in r.issues):
            ok = False
        if "expect_no_p1_code" in case and any(
                i.kind == case["expect_no_p1_code"] and i.level == "P1" for i in r.issues):
            ok = False
        flag = "PASS" if ok else "FAIL"
        if not ok:
            failed += 1
        print(f"[{flag}] {case['name']}  score={r.score} P0={p0} P1={r.counts['P1']}")
        if not ok:
            for i in r.issues:
                print(f"        {i.level} {i.kind}: {i.msg}")
    total = len(SELF_TESTS)
    for case in FIX_TESTS:
        r = lint(case["text"], case["platform"], case["purpose"])
        fx = autofix(case["text"], case["platform"], case["purpose"], r)
        ok = (fx["score_after"] >= case["min_after"]
              and fx["counts_after"]["P0"] <= case.get("max_p0_after", 0)
              and len(fx["changes"]) >= case.get("min_changes", 1))
        total += 1
        if not ok:
            failed += 1
        print(f"[{'PASS' if ok else 'FAIL'}] {case['name']}  score={r.score}→{fx['score_after']} "
              f"改动={len(fx['changes'])}")
        if not ok:
            print(f"        期望 ≥{case['min_after']} 分、P0≤{case.get('max_p0_after', 0)}、"
                  f"至少 {case.get('min_changes', 1)} 处改动")
    print("")
    print(f"自测：{total - failed}/{total} 通过")
    return 0 if failed == 0 else 1


# ---------------------------------------------------------------- CLI

def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="画面提示词机检")
    p.add_argument("--text", help="提示词文本")
    p.add_argument("--file", help="从文件读取提示词")
    p.add_argument("--platform", default="unknown", choices=PLATFORMS)
    p.add_argument("--purpose", default="general", choices=PURPOSES)
    p.add_argument("--length", default="standard", choices=["short", "standard", "long"],
                   help="长度档位：short 标签派 / standard 默认 / long 长中文描述")
    p.add_argument("--energy", default="restrained", choices=["restrained", "epic"],
                   help="特效强度档：restrained 立绘/写真（默认）/ epic 战斗 KV 允许多一层")
    p.add_argument("--mj-version", default="8.2", choices=["6", "7", "8.1", "8.2"],
                   help="Midjourney 版本（默认 8.2）：决定哪些参数算废弃")
    p.add_argument("--stdin", action="store_true",
                   help="从管道读入提示词（需显式开启；无参数时不再自动读 stdin，避免卡住）")
    p.add_argument("--json", action="store_true", help="输出 JSON")
    p.add_argument("--fix", action="store_true",
                   help="机检后自动生成规避版（删冲突/堆砌 + 补结构项）")
    p.add_argument("--fix-out", help="把规避版全文写入指定文件")
    p.add_argument("--self-test", action="store_true", help="运行内置自测")
    args = p.parse_args(argv)

    if args.self_test:
        return self_test()

    text = args.text
    if args.file and args.file != "-":
        try:
            with open(args.file, "r", encoding="utf-8") as f:
                text = f.read()
        except OSError as e:
            print(f"读取文件失败：{e}", file=sys.stderr)
            return 2
    # 只在显式要求时读 stdin（默认不读，避免无参调用挂住）
    if not text and (args.stdin or args.file == "-"):
        try:
            text = sys.stdin.read()
        except Exception:
            text = ""
    if not text:
        p.print_help()
        print("\n提示：长中文提示词建议用 --file 读文件，避免命令行转义；管道输入请加 --stdin。")
        return 2

    res = lint(text, args.platform, args.purpose, args.length, args.energy, args.mj_version)
    if args.fix:
        fix = autofix(text, args.platform, args.purpose, res,
                      args.length, args.energy, args.mj_version)
        if args.fix_out:
            with open(args.fix_out, "w", encoding="utf-8") as f:
                f.write(fix["text"])
        if args.json:
            print(render_fix(res, fix, as_json=True))
        else:
            print(render(res))
            print()
            print(render_fix(res, fix))
        return 0 if fix["counts_after"]["P0"] == 0 else 1
    print(render(res, as_json=args.json))
    return 0 if res.counts["P0"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
