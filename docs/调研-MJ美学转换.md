# 调研：怎么把一条提示词转成「MJ 美学」

> 检索时间：2026-11-22。目的：决定 v1.9.2 要不要新增「MJ 美学转换」层，以及这一层该写什么。
> 结论先给：**要加，但不能加成"翻译器"**。MJ 美学不是一套形容词，是**语序 + 参数 + 参考图**三件东西，翻译解决不了。

---

## 一、先纠正一个前提：MJ 已经不是 v7 了

这是本次检索最重要的一条。仓库现有三处（`03-dialects.md`、`character/cross-model.md`、`14-compress.md`）写的都是 **v7 + `--cref`/`--cw`**，而：

| 事实 | 来源 | 对本项目的意义 |
|---|---|---|
| **V8.2 自 2026-07-24 起是默认版本** | gradually.ai《Midjourney Parameters》／dreamdrive.ai《Learn Midjourney》／claudegpt.si（引官方 docs，2026-11-16 版） | 用户不写 `--v` 就是 V8.2，旧参数直接报错 |
| **V8.1 / V8.2 用 Edit Model 取代 Omni Reference 与 Character Reference**，一次最多 4 张参考图 | claudegpt.si／aibirdview.com | 一致性写法从「`--cref` 挂图」变成「把图拖进 prompt + 描述要它做什么」 |
| `--oref` / `--ow` **只在 V7 可用**；V8 上传会直接拒绝 | EvoLink《Midjourney V8.2 提示词参数手册》 | 网上 2025–2026 上半年教程里的 `--oref` 照抄即错 |
| `--cref` / `--cw` 属 V6 与 Niji 6，**已降级为 legacy** | 同上／dreamdrive.ai | 现有文档必须改 |
| `--q`、`--turbo` 只属 V6/V7；V8 无 | gradually.ai（明确列出"不属于标准 V8.2 提示词"的参数） | 质量词退场，"参数纪律"更重要 |
| 多提示词 `::` 只属 V6 及更早，**V8 拒绝** | dreamdrive.ai（"weighting parts with :: belongs to multi-prompts, V6.1 and earlier only"）／EvoLink | 旧式 `a::2 b::1` 权重写法在 V8 失效 |
| `--hd`（2048px）/ `--sd` 属 V8.1/8.2；`--draft` 在 V8 网页端出 **24 张**低分辨率 | aibirdview.com／dreamdrive.ai／gradually.ai | 探索成本下降，写法应鼓励先草稿后精修 |
| `--sw` 0–1000 默认 100；`--iw` 0–3 默认 1；`--s` 0–1000 默认 100 | gradually.ai／promptmake.net | 权重档位可直接写进文档 |
| 风格代码（numeric sref）只在 `--sv 4` / `--sv 6` 下解析；**2025-06-16 之前的老码可能不复现**；moodboard 会关掉 `--sw`/`--sv` | prompt-architects《--sref Explained 2026》 | 存 sref 必须同时存版本与 `--sv` |

**结论**：v1.9.2 的第一件事不是加新功能，是**把 MJ 段从 v7 校正到 V8.2**，并把版本分水岭写成表。

---

## 二、「MJ 美学」到底是什么：官方叫 house aesthetic

检索里最有价值的概念，是 `--style raw` 的官方解释：MJ 默认会给每张图叠一层 **house aesthetic**——自动调色、讨喜的光、构图打磨，不管你写没写。

| 观察 | 来源 | 可迁移结论 |
|---|---|---|
| house aesthetic = 饱和偏高、打光偏画意、构图偏"作品集" | geratools《--style raw Guide》 | 「MJ 味」是**参数现象**，不是形容词现象 |
| `--raw` 关掉这层，让模型更字面；`--raw` 之后 `--s` 仍生效 | 同上 | 写实 = `--raw` + 低 `--s`；艺术化 = 不加 raw + 高 `--s` |
| `--stylize` 控制 house aesthetic 强度：0–50 字面 / 100 默认 / 250–400 画意 / 600–1000 最"MJ"但偏离文字 | prompt-architects《Style Modifiers 2026》／geratools | 美学档位可以量化成区间，和 `11-style-block.md` 的区间思路一致 |
| 风格修饰词一次 2–3 个，且要**跨类**（介质 + 光 + 色）；5 个以上互相抵消；同类同义堆叠 = 糊 | prompt-architects | 现有「风格词 ≤3 且同族」铁律在 MJ 上要再加一条「跨类」 |
| 只要一个作者名作锚，效果弱；作者名 + 具体介质 + 自己的主体才稳 | 同上 | 与 11 §五「专名转译」一致 |

**所以「转成 MJ 美学」不是把中文换成英文美学词，而是三件事**：

1. **语序**：谁在前谁权重高（MJ 对开头最敏感）。
2. **参数**：`--s` / `--raw` / `--sref` / `--sw` 决定"像不像 MJ"。
3. **参考图**：一张 sref 胜过五十个形容词（多篇独立文章都给出同一句结论）。

---

## 三、中文社区的实际做法（抖音/B站/公众号/知乎系教程）

检索到的中文教程（taoapex、uugu、mfchange、CSDN、guunn 等）高度同构，可归成四条：

| 做法 | 原话/例 | 评价 |
|---|---|---|
| **万能公式**：主体 + 环境 + 风格 + 光线 + 画质 + 参数 | "你不说的，AI 就自己猜" | 方向对，但**"画质词"是 V4/V5 遗产**，V7 起属废词；照抄会拉低 |
| **四段语序**：主体 → 镜头 → 光线 → 参数 | 摄影师实测："85mm 放句尾，人像背景十张有六张是实的；挪到主体后第二三位，虚化率上到八九成" | **可直接采用**，是"词序 = 权重"的实操证据 |
| **写实必带 `--style raw`** | "不加它，MJ 默认提亮、磨皮、加饱和，人脸滑得像开了直播美颜" | 与官方 house aesthetic 解释互证 |
| **风格代码流**：`--sref 109585890` 之类一键复刻 | 新浪转载的 12 组风格代码、emtybrain 的 50+ 码库 | 有用，但**代码跨版本漂移**，必须连 `--sv` 与版本一起存 |

**没找到的东西**（这才是空位）：中文教程教"怎么写一条 MJ 词"，但**没有一篇教"手上已有一条中文词/即梦词/SD 词，怎么判断该不该转、转了要丢什么"**。这正是本 Skill 该补的位置。

---

## 四、GitHub 与开源工具：它们解决的是"词库"，不是"转换"

| 项目 | 做法 | 局限 |
|---|---|---|
| `Amery2010/midjourney-prompt-generator` | 中文想法 + 风格模板 → 英文 MJ 词，自动拼 `--ar`/`--v`/`--q` | 模板化拼接，参数停在 V6 时代；不理解"该不该转" |
| `rockbenben/img-prompt`（373★） | 5,040 个双语标签、16 主题 212 类，点选生成 MJ/FLUX/GPT-Image 词 | 只有**正向词库**，不看图、不判平台、不做压缩 |
| `pixelastic/oroshi · midjourney-writer` | 一段任意语言描述 → **一条**英文 V8.2 词，不问问题、只给一条 | 思路与我们的"一句话→一条"接近，但无结构校验、无中文壳 |
| `openclaw-skills/prompt-artist` | 单平台优化 + 多平台并出 + 风格库 | 收费、模板化，无"反信号"判断 |
| `awesome-gpt-image-2` 系（v1.9.1 已吸收） | Prompt-as-Code 字段卡 | 通用，不针对 MJ 的 house aesthetic |

**结论**：开源侧已经把"词库/模板"做满了，空位在**决策与减损**——判断该不该转、转的时候哪些信息必须留、哪些必须丢、丢了怎么在交付里说清楚。

---

## 五、由此定下的四条设计决策

1. **新增 `17-mj-aesthetic.md`，定位是"转换与判断"，不是"MJ 入门"**。MJ 怎么写已在 `03-dialects.md`；新文件只回答三问：该不该转 / 转成什么 / 转的时候丢什么。
2. **判断做成三闸门 + 一票否决**（平台信号 → 用途信号 → 反信号），默认不转、按需转，禁止"见 MJ 就转"。
3. **把「平台」与「美学」拆开**：投 MJ 才加参数；不投 MJ 但想要那种味道，只借**可视变量**（光比/色温/焦段/颗粒/调色），不搬 `--s`——因为别的平台没有 house aesthetic 这个旋钮。
4. **参数带必须带版本**：默认按 V8.2 写，同时给出 V7 回退写法（角色锁 `--oref --ow`），并在交付里标版本——这是本次检索里返工率最高的一处。

---

## 六、来源清单

- gradually.ai，《Midjourney Parameters: Current Guide with Examples》（V8.2 参数表、版本边界）
- claudegpt.si，《How to use a reference image in Midjourney》（官方 docs 2026-11-16 版转述：V8 Edit 取代 oref/cref）
- dreamdrive.ai，《Learn Midjourney》/《--sref: how to get a consistent style》/《Find Midjourney --sref Codes》
- prompt-architects，《Midjourney Style Modifiers: The Complete 2026 Reference》/《--sref Explained 2026》
- geratools，《Midjourney --style raw Guide》（house aesthetic 的机制解释）
- promptmake.net，《Midjourney Prompt Guide 2026》（参数工作流、`--sv` 陷阱）
- aibirdview.com，《How to Use Midjourney (2026): V8.2》（`--hd`、`--draft`、Edit Model）
- EvoLink，《Midjourney V8.2 提示词参数手册》（**参数被拒清单**：`--oref`/`--cref`/`--q`/`--stop`/`::`）
- aiunpacking.com，《How to Write Prompts for Midjourney… in 2026》（三层参考：sref/oref/prompt reference）
- mfchange.cn，《mj 镜头提示词怎么写才出片》（中文实测：镜头词位置影响虚化率）
- taoapex.com，《Midjourney 提示词助手完全指南》（五格法 + 四类模板）
- 新浪转载《一键复刻！12 组 Midjourney 风格代码》、emtybrain《50+ SREF Codes 2026 Vault》（风格代码实践）
- GitHub：`Amery2010/midjourney-prompt-generator`、`rockbenben/img-prompt`、`pixelastic/oroshi`（`midjourney-writer`）、`openclaw-skills/prompt-artist`
