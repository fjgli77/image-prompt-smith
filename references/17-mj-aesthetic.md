# 17 MJ 美学转换：该不该转、转成什么、转的时候丢什么

> 用户说「转成 MJ 那种」「来个 MJ 咒语」「这条 MJ 会怎么出」「风格代码怎么套」时走这条。
> **先答一个问题：该不该转。** 转错了比不转贵——参数会盖掉你辛苦写出来的结构。
>
> 本文件只管**转换与判断**。MJ 怎么写已在 `03-dialects.md` §Midjourney；这里不重复入门。

---

## 〇 先把两件事分开（九成转错的根源）

**「投 MJ 平台」和「要 MJ 那种味道」是两件事。** 前者要换壳（英文 + 参数），后者只借美学（可视变量），两者的交付物完全不同。

| 情况 | 加什么 | 不加什么 | 为什么 |
|---|---|---|---|
| **A. 投 MJ**（用户明说平台） | 英文短句 + `--ar/--raw/--s/--no`；要一致性再加 `--sref/--sw` 或 V8 Edit | 中文散文、SD 权重括号、`negative prompt:` | MJ 只认 `--` 参数，不认别的方言 |
| **B. 只要 MJ 味**（投即梦/可灵/SD/Nano Banana） | **可视变量**：光比、色温、焦段、颗粒、调色、暗部处理 | `--s`、`--raw`、`--sref` | 那些是 MJ 的旋钮，别的平台没有；搬过去等于把参数写成乱码 |
| **C. 两样都要**（做两版对比） | A 与 B 各出一版，**共用同一份核** | — | 核（主体/结构/数量/方位）压一次就不动，见 `14-compress.md` §2.2 |

**B 是最常被漏掉的一档**。用户说「想要 MJ 那种高级感」但投即梦，你要做的是把 house aesthetic 翻成：`暗部压到近黑但保留纹理、高光滚降不过曝、主色低饱和 + 单一强调色、35mm 胶片颗粒、调色偏青橙`——而不是在中文词后面挂 `--s 500`。

---

## 一 三闸门：默认不转，命中才转

### 1.1 判断顺序（从上往下，命中即停）

| 闸 | 信号 | 判决 | 动作 |
|---|---|---|---|
| **① 平台闸（硬）** | 说出 MJ / Midjourney / 咒语 / `--ar` / `--sref` / 风格代码 / niji / "换到 MJ 怎么写" | **转**（A 档） | 读 §三–§七，出 MJ 壳 |
| **② 用途闸（软）** | 要氛围/电影感/概念探索/KV/封面/海报底图/系列锁风格/想一次看 4 个变体 | **建议转**（A 或 B，看平台） | 附一条 MJ 短壳，标"可选" |
| **③ 反信号闸（一票否决）** | 命中 §1.2 任一条 | **不转** | 出原平台壳，并说明为什么 MJ 不合适 |

### 1.2 反信号：命中就不转（不是"也能凑合"，是"转了必返工"）

| 反信号 | 为什么 MJ 干不了 | 换谁 |
|---|---|---|
| 图上要有**准确文字**（中文标题、价签、logo 字） | MJ 连短英文都常拼错，中文更不可控 | GPT Image / Ideogram / Seedream 5；MJ 只出无字底图 |
| **精确版式**：多格对齐、信息图、UI、栅格 | MJ 是"作品"逻辑，会自作主张破格、加装饰 | Seedream / Nano Banana Pro |
| **精确数量与位置**（恰好 9 条龙、左 3 右 2、第 4 格留白 8%） | 数字与空间清单遵从度低，V8 仍未解决 | 即梦 / 可灵（位置写正文）/ GPT Image |
| **可复现资产**（同一角色 20 张要逐张对齐、要 diff） | 能做但要锁 seed + 版本 + sref，成本高于结构化平台 | Nano Banana Pro 多图参考 / 结构化字段卡（`15-structured.md`） |
| **下游工程图**（正交三视图、材质分区、骨骼视图） | MJ 不做正交投影，必带透视 | 即梦 / Nano Banana + `modeling-handoff.md` |
| **中文原生语境**（中式文案、榫卯/月白釉这类专名） | 译成英文会丢词，MJ 对中文长句识别率下降 | 先出中文壳；确要 MJ，只把那几个专名保留拼音 |
| 客户/平台**禁用 MJ** | — | 直接跳过 |

### 1.3 默认规则（用户什么都没说）

```
中文主壳照给（这是默认交付）
→ 若命中②用途闸：附一条 MJ 短壳（≤35 词），标「可选，投 MJ 用」
→ 若命中③反信号：只给中文壳，末尾一句「这条不建议转 MJ，原因：__」
→ 不追问平台，不默认把词写成英文
```

**报账格式**（写在交付末尾一行）：

```
MJ 转换：转（平台闸）｜美学档 写实胶片｜--raw --s 80｜丢：第 4 格留白比例（MJ 不读分格）
```

---

## 二 MJ 美学到底是什么：三层 house aesthetic

MJ 默认会给每张图叠一层自己的审美。官方把 `--style raw`（V8 写作 `--raw`）解释成"关掉这层 house aesthetic"，由此可以反推出它由三层构成：

| 层 | MJ 默认怎么处理 | 想要 / 不要时怎么写 |
|---|---|---|
| **影调** | 中间调提亮、暗部抬灰、对比偏"画意" | 要电影感：`deep shadows with retained detail, highlights roll off, contrast 1:8`；要平实：`--raw` + 低 `--s` |
| **色彩** | 饱和度上调、偏暖、常用互补色对撞 | 要克制：`muted palette, single accent color under 5% area, desaturated skin`；写死色温 `3800K` 比写 `warm` 有效 |
| **介质感** | 抹平纹理、往"数码插画"靠 | 要实拍：`Kodak Portra 400, visible grain, micro-texture on skin, sensor noise`；`--raw` 是总开关 |

**一句话**：MJ 味 = 参数 + 介质词，不是形容词。写 `cinematic, premium, aesthetic` 只会得到"很 MJ 但没有内容"的图。

---

## 三 转换五步

```
① 抽核 → ② 定档 → ③ 排句 → ④ 挂参数 → ⑤ 报账
```

### ① 抽核：只搬 11 格里的"核"

| 搬 | 不搬 |
|---|---|
| 主体（谁/几个/什么状态）、动作（一个）、场景（地点+时间）、光（光位+色温）、镜头（景别+焦段）、色材（主色+材质）、画幅 | 版式规则（第几格留白多少）、字数层级、平台参数（CFG/steps/尺寸）、解释句、抽象评价 |

**判据**：搬过去之后，能在图上指出位置的才搬。指不到的（"叙事感""情绪张力"）一律不进 MJ 词。

### ② 定档：六个美学档选一个（§五）

档位决定 `--s` 与 `--raw`，也决定词块。**一次只选一档**，混档 = 出"四不像"。

### ③ 排句：MJ 的权重系统就是词序

MJ 对**开头**最敏感，越往后越像"随口一提"。所以：

```
[主体 + 状态] → [镜头/景别] → [光] → [介质/调色] → [风格锚] → --参数
   前 20 词        第 2–3 位      中段        收尾          收尾
```

**中文摄影师实测**：`85mm` 放句尾，人像背景十张有六张是实的；挪到主体后第 2–3 位，虚化率升到八九成。**位置就是权重**，这比任何"强调"词都有效。

**错的排法**（结构全在，权重全散）：

```
a woman in a black coat standing on a rainy street at night,
cinematic, moody, premium, high detail, 85mm, shallow depth of field,
neon reflections, film grain --ar 3:4 --s 600
```

**对的排法**（同一份核，20 词）：

```
a woman in a black wool coat, half-body, 85mm, shallow depth of field,
standing on a wet street at night, neon reflections from the left,
teal and amber grade, 35mm film grain --ar 3:4 --raw --s 120 --no text
```

### ④ 挂参数：按档位给一条短参数带

见 §七。**参数 ≤5 个**，多一个就多一个失控点。

### ⑤ 报账：转了什么、丢了什么、什么版本

```
MJ 转换：平台闸｜档 电影剧照｜--raw --s 150 --ar 3:4
丢：分格留白比例、中文标题（改后期）
版本：V8.2｜若账号仍为 V7：角色锁改 --oref URL --ow 200
```

---

## 四 语序：四条硬规则

| # | 规则 | 反例 → 正例 |
|---|---|---|
| 1 | **主体必须在前 20 词内**，且先形态后形容 | `beautiful cinematic woman…` → `a 27-year-old woman, sharp jaw, short black bob…` |
| 2 | **镜头词紧跟主体**（第 2–3 位），别丢句尾 | `…, 85mm, f/1.8` 放最后 → 放主体后 |
| 3 | **光写"从哪来 + 多硬 + 多少 K"**，一个主光就够 | `dramatic lighting` → `hard side light from the left, 1:8, 3200K` |
| 4 | **风格锚放收尾**，且 ≤2 个、跨类（介质 + 调色） | `cinematic, moody, epic, premium` → `anamorphic, teal-orange grade` |

**第 4 条的依据**：风格修饰词同类堆叠会互相抵消（"cinematic + dramatic + atmospheric + moody + epic" 平均成一锅糊），跨类才叠加（介质 + 光位 + 色彩方向）。

---

## 五 六个美学档（一次选一个）

| 档 | 触发 | `--s` | `--raw` | 词块（照抄，替换主体） | 禁 |
|---|---|---|---|---|---|
| **① 写实胶片** | 人像/生活/纪实，要"像拍的" | 50–120 | **开** | `Kodak Portra 400` / `Cinestill 800T` / `Ilford HP5`, `visible grain`, `natural skin texture` | 不加 `8k, hyperdetailed` |
| **② 电影剧照** | 叙事、KV、封面、剧情感 | 100–250 | 开 | `cinematic film still`, `anamorphic`, `motivated practical light`, `teal and amber grade` | 不加"epic/dramatic"这类评价词 |
| **③ 编辑大片** | 时尚/产品/杂志 | 100–200 | 开 | `editorial photography`, `85mm`, `large softbox`, `seamless backdrop` | 不加装饰性背景 |
| **④ 艺术插画** | 海报、绘本、艺术化 | 250–500 | 关 | `gouache on cold-press paper` / `risograph`, `limited palette`, `visible paper grain` | 不同时写 `photorealistic` |
| **⑤ 动画 / 二次元** | 动漫、国漫、赛璐璐 | 100–300 | 关 | `--niji 7`, `cel shading`, `clean line art`, `anime key visual` | 不加 `PBR / photorealistic`（与画风互斥） |
| **⑥ 概念探索** | 找方向、moodboard、一次看 4 个 | 500–800 + `--c 20–40` | 关 | `matte painting`, `concept art`, `atmospheric depth` | 不用于交付稿（偏离文字） |

**每档一条成品**（主体都是"夜行女剑客"，便于横向对比）：

```text
① a female swordswoman in a black coat, half-body, 85mm wide open, standing in a narrow alley at dusk,
   soft window light from the left, 1:4, 5200K, Kodak Portra 400, visible grain --ar 3:4 --raw --s 80

② a female swordswoman in a black coat, medium close-up, 50mm anamorphic, backlit by a single street lamp,
   rain haze, teal and amber grade, cinematic film still --ar 2.35:1 --raw --s 150 --no text

③ a female swordswoman in a black coat, three-quarter, 85mm, single large softbox from upper left,
   seamless charcoal backdrop, editorial photography --ar 4:5 --raw --s 120

④ a female swordswoman in a black coat, half-body, gouache on cold-press paper, limited palette of ink blue
   and rust, visible paper grain --ar 3:4 --s 350

⑤ a female swordswoman in a black coat, half-body, cel shading, clean line art, anime key visual
   --ar 3:4 --niji 7 --s 150

⑥ a female swordswoman in a black coat, half-body, matte painting, atmospheric depth, cold rim light
   --ar 3:4 --s 650 --c 30
```

---

## 六 源 → MJ：五类来源的改写对照

| 来源 | 特征 | 改成 MJ 时 | 必丢 |
|---|---|---|---|
| **SD 标签串** | 逗号堆标签、`(x:1.3)`、独立 negative | 合成 1–2 句；删权重；negative 搬 `--no`；只留前 8–10 个关键标签的语义 | 权重、`masterpiece/8k`、采样参数 |
| **即梦/Seedream 中文散文** | 版式优先、中文、长 | 抽核译英，压到 20–35 词；版式规则全丢 | 版式、字数层级、中文专名（保留拼音可选） |
| **Nano Banana 长指令** | 分段、编号、约束清单 | 只取"主体+光+镜头+介质"；约束清单转 `--no`（≤8 项） | 分段结构、逐项禁令 |
| **可灵 铺开式** | 位置/朝向/五官/服装/光/镜头/背景/前景 | 保留位置与朝向，删"节奏"句与评价；合句 | 节奏句、过多背景物件 |
| **中文口语**（"来个电影感的"） | 无结构 | 先按 11 格补齐（缺的标推断），再转 | 无（这是正常路径） |

**一条对照实例**

```
【源·即梦】
3:4 竖版海报主视觉。版面上部 35% 为纯净留白用于标题。一位女剑客立于雨中石阶，
位于画面中央偏左，侧身朝右，右手持剑垂于身侧。冷调侧逆光，光比 1:6，7200K。
画面中不出现任何文字与水印。

【转·MJ V8.2】
a female swordswoman on wet stone steps, side profile facing right, sword held low in her right hand,
50mm, cold backlight from behind left, 1:6, 7200K, rain haze, Kodak Portra 400
--ar 3:4 --raw --s 120 --no text, watermark
```

丢了：上部 35% 留白（MJ 不读版式比例，靠 `--ar` 与出图后裁切）、海报属性。**丢的必须报**。

---

## 七 参数带（V8.2 现行）

### 7.1 六个必会

| 参数 | 作用 | 常用值 | 备注 |
|---|---|---|---|
| `--ar` | 画幅比例（不是像素） | `3:4` `4:5` `16:9` `2.35:1` `9:16` | 改比例会改构图，不只是裁切 |
| `--raw` | 关掉 house aesthetic | 写实/产品/参考图**必开** | 与高 `--s` 互相打架 |
| `--s`（`--stylize`） | house aesthetic 强度 | 0–1000，默认 100 | 见 §五 档位 |
| `--c`（`--chaos`） | 4 张差异度 | 0–100，默认 0 | 探索 20–40，交付 0 |
| `--no` | 排除项，逗号分隔 | `--no text, watermark, extra people` | **≤8 项**，越多越压主体 |
| `--sref` + `--sw` | 风格参考 + 强度 | `--sref URL/CODE --sw 100` | 见 §八 |

### 7.2 版本分水岭（照抄旧教程前先看这张）

| 能力 | V6 | V7 | **V8.1 / V8.2（现行默认）** |
|---|---|---|---|
| 默认版本 | — | 2025-06-17–2026-06-09 | **2026-07-24 起默认** |
| 角色/物体一致性 | `--cref` + `--cw` | `--oref` + `--ow`（0–1000，默认 100） | **Edit Model**：拖图进 prompt（最多 4 张）+ `--edit` 描述要做什么 |
| 多提示词 `::` 权重 | 可用 | 不支持 | **不支持** |
| `--q` / `--turbo` | 可用 | 可用 | **无** |
| `--hd`（2048px）/ `--sd` | — | — | **有** |
| `--draft` | — | 有 | 网页端有，一次 **24 张** |
| `--sref` / `--sw` | 有 | 有 | 有 |
| 风格代码 `--sv` | `4` | `4` / `6` | `4` / `6`（代码与版本绑定） |
| 动画模型 | `--niji 6` | `--niji 6` | `--niji 7` |

**规则**：交付默认按 V8.2 写；用户说"我还在 V7"才切 V7 语法（角色锁用 `--oref`）；写 V6 语法必须显式 `--v 6`，否则报错。

### 7.3 被拒参数（写了会报错或被静默忽略）

```
--cref  --cw  --oref  --ow  --q  --turbo  --stop  ::（多提示词）
```

在 V8.1/8.2 里这七个都属于"上一代语法"。要角色一致：**把参考图拖进 prompt + 用一句话描述"保留什么、改什么"**。

### 7.4 参数纪律

1. **≤5 个参数**。`--ar --raw --s` 是骨架，`--no` 是保险，`--sref/--sw` 是锁风格；五个之外每加一个都在赌。
2. **`--no` ≤8 项**，且只排"一定会出现的失败物"（文字、水印、多余人物、变形手）。
3. **参数只能放末尾**，不许插进正文；`--no` 的排除项之间才用逗号。
4. **不要用 `--s 1000` 解决"不够好看"**——那是拿遵从度换画意，改词更便宜。

---

## 八 sref 工作流：锁住一种味道

### 8.1 三种参考各管什么（别用错）

| 想锁 | 用 | 语法 | 说明 |
|---|---|---|---|
| **风格**（色/光/质感/介质） | Style Reference | `--sref URL` 或 `--sref 1234567890` | 不复制内容，只复制"怎么画" |
| **内容 + 构图** | Image Prompt | 图 URL 放**最前面** | 会连内容一起带，用 `--iw` 调 |
| **同一角色/物体** | V8：Edit Model；V7：Omni Reference | V8 拖图 + `--edit`；V7 `--oref URL --ow 200` | V8 最多 4 张参考 |

### 8.2 采码 → 试码 → 锁码

```
① 采：--sref random 跑同一个中性主体（如"woman by a window"），记下喜欢的码
② 试：同一码跑四种主体（人 / 物 / 景 / 平面），看是否都成立
③ 锁：记下 码 + --sw 值 + 模型版本 + --sv，写进项目备注
```

**为什么必须记版本**：风格代码只在 `--sv 4` / `--sv 6` 下解析，且 2025-06-16 之前的老码在新模型上可能不复现；moodboard 会直接关掉 `--sw`/`--sv`。

### 8.3 `--sw` 档位（默认 100）

| 值 | 效果 | 用在 |
|---|---|---|
| 30–75 | 只借色彩与调子，文字仍主导 | 品牌色微调、写实人像 |
| 100（默认） | 风格与文字平衡 | 通用 |
| 150–250 | 风格明显压过文字 | 系列统一、封面 |
| 300–400 | 基本换皮 | 强风格稿 |
| 600+ | 参考图主导，主体细节被抹 | 只做底纹/氛围，不用于要细节的图 |

### 8.4 六个失效原因（按出现频率排）

1. **没写文字提示词**——只给 sref 不算 prompt。
2. **文字与参考图打架**（写了 `warm sunlight` 却挂了冷调 sref）——删形容词，让参考图主导。
3. **URL 不是直链**（是网页不是图片），或已失效。
4. **老码配新模型**——加 `--sv 4` 或降到 `--v 6`。
5. **群里开了 moodboard**——`--sw`/`--sv` 被关掉。
6. **参考图本身没有强风格**（白底产品图）——先把风格写成词，再考虑 sref。

---

## 九 七个崩坏点（对应机检码）

| 码 | 症状 | 原因 | 修法 |
|---|---|---|---|
| **MJ-01** | 报参数错误 / 参数被无视 | 在 V8 写了 `--cref/--oref/--q/--turbo/::` | 按 §7.3 删；角色锁改 Edit Model |
| **MJ-02** | 图很"MJ"但不像自己要的 | `--s` 过高或没开 `--raw` | 写实降 `--s` 到 50–150 + `--raw` |
| **MJ-03** | 画面漂亮但空、细节糊成一团 | 风格词堆 5 个以上、同类同义 | 砍到 2 个、跨类（介质 + 调色） |
| **MJ-04** | 主体弱、像背景板 | 前面 20 词是风格/氛围词 | 主体前置，风格后移 |
| **MJ-05** | 关键词被"排除"掉了 | `--no` 列了十几项 | 收敛到 ≤8 项，只留失败物 |
| **MJ-06** | 出图全是"AI 脸/塑料皮肤" | 没开 `--raw`、没给胶片与皮肤纹理 | `--raw` + `Kodak Portra 400, visible grain, natural skin texture` |
| **MJ-07** | sref 套上后人物变形、细节消失 | `--sw` 过高（>400）或参考图内容泄漏 | 降 `--sw` 到 100–150；确认用的是 sref 不是 image prompt |

---

## 十 机检

```bash
python scripts/prompt_lint.py --file mj.txt --platform mj --mj-version 8.2
python scripts/prompt_lint.py --text "..." --platform mj --mj-version 7 --json
```

新增检查（v1.9.2）：

- **被拒参数**：V8 下出现 `--cref/--cw/--oref/--ow/--q/--turbo/--stop/::` → P0
- **`--sref` 无 `--sw`** → P2；**用了数字码但没 `--sv`** → P2（跨版本会漂）
- **写实用途缺 `--raw`** → P2（house aesthetic 会盖掉质感）
- **词数**：>60 词 → P1（MJ 甜点 20–35 词）；>100 词 → P0
- **`--no` 超过 8 项** → P2
- **参数写进正文**（`--ar` 出现在第一个 `--` 之前） → P1

---

## 十一 三条纪律

1. **不默认转。** 平台闸没命中、用途闸没命中，就老实给中文壳。MJ 不是"高级版"，是"另一种取舍"。
2. **转的时候必须报丢项。** 版式、字数层级、分格留白在 MJ 里不存在，静默丢失 = 用户出图后才发现海报不能用。
3. **参数带必须带版本。** 一句"V8.2；V7 用 `--oref`"能省掉一半返工，因为 2026 年市面上的教程有一半还是 V6/V7 语法。
