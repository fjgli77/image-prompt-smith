# 瞳法：颜色 · 异瞳 · 瞳纹 · 发光

> `face-spec.md` 管"脸像不像同一个人"，其中眼型只占一格。
> 这一份只管**眼珠里的东西**：虹膜颜色、双眼异色、瞳纹、竖瞳、发光、入魔单边。
> 一句话原则：**瞳色是识别锚点，瞳纹是叙事装置。锚点求稳，装置求可控。**

---

## 一、先分清三种需求（写法完全不同）

| 需求 | 典型说法 | 写法 | 权重 |
|---|---|---|---|
| **A 单色瞳** | 金瞳、红眼、墨黑琉璃眼 | 颜色 + 虹膜纹理 + 高光，三件套 | 1.3 |
| **B 异瞳** | 异色瞳、双色瞳、左蓝右金 | 声明 + 左右归属 + 候选色清场 | 1.3 |
| **C 瞳纹 / 瞳术** | 写轮眼、轮回眼、魔瞳、竖瞳、发光瞳 | **几何描述**，绝不写作品名 | 1.1–1.2 |
| **D 美瞳 / 镜片** | 大眼、水光感、混血眼、狗狗眼、"像戴了美瞳" | **六参数**：着色直径 / 锁边 / 花色 / 纹理 / 高光 / 显色 → `eye-lens.md` | 1.2 |

**C 类压过 A/B 时必崩**：瞳纹词和瞳色词同时高权重，模型会在"纹样"和"颜色"之间反复横跳，出四不像。**先定颜色，再叠纹样，纹样权重不高于颜色。**

---

## 二、单色瞳：三件套

```
striking golden eyes, detailed iris pattern, bright catchlight
```

| 件 | 作用 | 不写会怎样 |
|---|---|---|
| 颜色 | 定基色 | 瞳色随机 |
| `detailed iris pattern` | 出虹膜径向纹理 | 平涂色块，像贴了张塑料片 |
| `bright catchlight` | 瞳孔里那点反光 | **眼神是死的**（原文：catchlight 是命门） |

**写实底模的异色瞳最容易变"戴美瞳"**，补两句压回去：

```
single specular highlight, upper eyelid shadow falling across the iris,
subtle iris fibers radiating from the pupil
```

### 2.0 高光只能两层（3D / 动漫尤其明显）

> 一个大黑瞳 + 一个白点 = 玻璃珠 = 玩具。这是 3D 与动漫风"眼睛没神"的头号原因。

把高光拆成**主高光 + 底部反光弧**两层，再加瞳孔内渐变：

```
瞳孔内有渐变（外深内浅）, 主高光在左上, 底部一道反光弧, 虹膜径向纹理
```

| 层数 | 效果 | 实测 |
|---|---|---|
| 1 层 | 眼睛是死的 | — |
| **2 层** | **有神，甜区** | 好眼率 50% → 80%+ |
| 3 层 | 过曝，瞳孔白花花一片 | 别用 |

**视线也必须写**（不写就"各看各处"）：`looking at viewer` / `gazing into the distance` / `downcast eyes`。双人图补 `both characters looking at viewer`。

### 2.1 瞳色词表

| 中文 | 英文 | 附注 |
|---|---|---|
| 墨黑琉璃 | `deep black iris with glassy sheen` | 加 `glassy` 才有琉璃感 |
| 浅冰晶湖蓝 | `pale crystal lake-blue iris` | 短剧女主的甜系冷色 |
| 琥珀蜜金 | `warm amber-honey gold iris` | 最稳的"神性"色 |
| 绯红 | `crimson iris` | 配冷白皮，别配暖调 |
| 灰蓝 | `cool grey-blue iris` | 清冷/隐忍 |
| 紫罗兰 | `violet iris with gradient from dark top to light bottom` | 渐变必写方向 |
| 竖瞳金 | `molten gold iris, vertical slit pupil` | 见 §五 |
| 异色（病变） | `one iris slightly paler, one pupil slightly lighter` | 微观不自然感，比全变色高级 |

> **要"美瞳感"而不是"换瞳色"，走另一份**：着色直径四档、锁边三档、五族花色、纹理六型、定轴高光、深瞳/浅瞳显色 → `eye-lens.md`。

---

## 三、异瞳：四步写法（唯一稳定结构）

### 3.1 四步

| 步 | 写法 | 为什么 |
|---|---|---|
| ① 声明 | `heterochromia` | 打开"双眼异色"这个语义槽 |
| ② **归属** | `(ice-blue) left eye and (amber-gold) right eye` | **必须带 left/right**，不然颜色落点随机 |
| ③ 清场 | `ice-blue eye, amber-gold eye`（候选色单独列一遍） | 防两色互相渗透 |
| ④ 收口 | `1girl` / `1boy` 置前 | 确保瞳色附着到**角色本体**，不跑到特效/灵兽/史莱姆身上 |

> 最关键的是 ②。**"必须明确异色瞳归属，否则模型常把括号外的颜色同时作用于双眼。"**

完整可粘贴段：

```
1girl, heterochromia, pale crystal lake-blue left eye and warm amber-honey gold right eye,
detailed iris pattern in both eyes, bright catchlight, thin dark limbal ring around each iris
```

`limbal ring`（虹膜外圈的深色锁圈）是让异瞳"不假"的性价比最高一句——两颗不同色的眼睛会因为共有的锁圈而被读成同一个人的两只眼，而不是拼贴。

### 3.2 配色配对（从成图反查，可直接抄）

| 配对 | 写法 | 读出来 |
|---|---|---|
| 冰蓝 + 绯红 | `ice-blue left, crimson right` | 神秘、掌控感 |
| 湖蓝 + 蜜金 | `pale crystal lake-blue left, warm amber-honey gold right` | 纯真带电、玩偶感 |
| 金 + 灰蓝 | `warm gold right, cool grey-blue left` | 不安而迷人 |
| 血红 + 亮蓝（竖瞳） | `glowing red left, bright blue right, vertical slit pupils` | 妖异、哥特 |
| 单边金竖瞳 + 正常眼 | `single golden vertical-slit pupil on the right, normal pupil on the left` | 入魔专用（见 §六） |

**配色铁律**：一暖一冷。双暖（金 + 橙）读不出"异"，双冷（蓝 + 灰）像光线问题。

### 3.3 异瞳的反向词陷阱（最容易踩）

| 反向词 | 对普通角色 | 对异瞳角色 |
|---|---|---|
| `asymmetric eyes` | ✅ 防大小眼 | ❌ **直接杀死设定** |
| `different eye color` | ✅ 防跑偏 | ❌ **直接杀死设定** |
| `heterochromia` | ✅ **反向写，防两眼颜色不一致**（最有效的一条） | ❌ 必须删 |
| `cross-eyed` | ✅ | ✅ 保留 |
| `deformed face` | ✅ | ✅ 保留 |

> `tag-library.md` 的人像反向词默认含 `asymmetric eyes`——**异瞳角色必须删掉这一条**，否则设定与护栏互殴，出图结果是不稳定的（有时异瞳，有时对称）。

### 3.4 修异瞳（只改一只眼）

| 症状 | 修法 |
|---|---|
| 两眼变同色 | 框**被改坏的那只眼**，幅度 0.3，蒙版提示只写该眼的颜色 |
| 两眼都变竖瞳（"猫成精"） | 框正常的那只眼，提示写 `normal round pupil`，负面挂 `vertical slit in both eyes` |
| 变色溢出到眼白 | 补 `clean white sclera`，幅度降到 0.25 |
| 一眼翻白（入魔题高频） | 负面挂 `blank white eyes, glowing sclera` |
| 异瞳位置左右颠倒 | 不改图，改词序——`left` / `right` 与镜头左右是**镜像关系**，先确认机位 |

---

## 四、瞳纹：喂几何，不喂作品名

> 写「写轮眼 / 轮回眼 / 魔眼」→ 瞳纹排布、颜色、光效全往原作设定集上凑。约稿场景里这叫事故。
> **解法：把纹样拆成几何语言，描述层数与角度。**

### 4.1 四种瞳纹 + 可用率

| 瞳纹 | 几何写法 | 发光搭配 | 翻车 | 可用率 |
|---|---|---|---|---|
| **同心圆** | `iris pattern of three concentric rings`, 半径比 1:0.6:0.3 | 环缝内透光 `light seeping through the gaps between rings` | 层数多了变靶盘 | ~60% |
| **勾玉** | `two comma-shaped arcs, counterclockwise, 20-degree gap at each end` | 弧线尾端拖光 `comma tails trailing light` | 拖尾过头成旋涡 | ~70% |
| **几何网格** | `hexagonal fine-line mesh laid over the iris` | 网格交点亮起 `nodes of the mesh lighting up` | 网格溢出眼眶 | ~50% |
| **放射细纹** | `fine radial lines from pupil center outward` | 线端渐亮 `line tips glowing brighter` | 与睫毛走向打架，整只眼显脏 | ~40% |

**选型建议**：
- 要"原创且不撞车"→ 勾玉（自带方向感，静图也能读出"瞳在转"）
- 要"稳"→ 同心圆（但层数封顶三层，内圈半径不超过 0.4，否则瞳孔被挤没）
- 要"科技/神性"→ 几何网格
- 放射细纹最挑机位，眉头一压就显脏，**新手别碰**

### 4.2 中文环境同构写法

```
三层同心圆环，半径比 1:0.6:0.3，环上两段逗点弧线，逆时针排布，弧线末端留 20 度缺口；
瞳心一点高光，环缝内透出冷光。
```

### 4.3 瞳纹三条纪律

1. **不点作品名**，一个都不点。
2. **纹样不跨眼眶**：写 `contained within the iris`。
3. **纹样与瞳色分层写**：先 `deep crimson iris`，再 `three concentric rings`；两句相邻，不要揉进一句。

---

## 五、竖瞳 / 兽瞳 / 龙瞳

```
sharp vertical slit pupil, molten gold iris,
reflection of distant flames on the eye surface, fine scales around the eye socket
```

| 要素 | 写法 | 作用 |
|---|---|---|
| 瞳孔 | `vertical slit pupil` / `cat-like slit` / `diamond-shaped pupil` | 非人感 |
| 虹膜 | `molten gold` / `iridescent teal to purple` | 自发光色 |
| 映象 | `reflection of flames / a burning castle / an arcane array` | **给眼睛加叙事的唯一手段** |
| 眼周 | `scales around eye socket` / `cracked skin` | 兽化程度 |
| 收口 | `but otherwise a human iris` | 人形角色带竖瞳时压住兽化 |

**同框两只眼必须同规格**，只改一只 = 入魔（走 §六），不是兽化。

---

## 六、入魔单边异瞳（立绘最高频）

四个锚点，少一个味道散，多一个开始吓人：

| 锚点 | 写法 | 放任不管的后果 |
|---|---|---|
| **黑气** | 墨色雾气从袖口、眼底**缓缓渗出**（`seeping` / `creeping along the skin`） | 黑烟头罩把全脸糊掉 |
| **异瞳** | **单只**金色竖瞳，另一眼正常 | 双眼都变竖瞳（"猫成精"）或直接翻白眼 |
| **神态** | 嘴角微勾，笑意**不达眼底** | 给你一张狰狞恶人脸 |
| **留白** | 白衣主体保留，黑气只占边缘两成 | 整张黑成一团，小屏全是噪点 |

- **"渗"不要"喷"**：写 `seeping from the cuffs and the corner of the eye`，不写 `swirling around` / `shrouded in`
- **高级写法（被压制的邪性）**：`a barely visible dark-red tint deep in one iris, not glowing, not demonic`——只在仔细观察时发现，比全红高级得多
- 修法：框**正常的那只眼**单独重绘，幅度 **0.3**，蒙版提示「左眼黑色正常瞳孔」，负面挂「双眼竖瞳、翻白眼」

---

## 七、一致性（跨图锁瞳）

| 手段 | 写法 |
|---|---|
| 权重 | 瞳色 **1.3**（易漂特征最高档）；服饰 1.2；体型 1.1 |
| 逐字复用 | 异瞳串整句进锚点块，**词序不换**（`left` 在前 `right` 在后，换序等于换人） |
| 负面（普通角色） | `different eye color, mismatched eyes` |
| 负面（异瞳角色） | **删除** `asymmetric eyes` / `different eye color` |
| 种子 | 已定稿的瞳色配种子锁；换种子只换构图不换瞳 |

---

## 八、崩坏点（10 条）

| # | 症状 | 根因 | 改法 |
|---|---|---|---|
| 1 | 两眼同色（异瞳失效） | 只写 `heterochromia` 没写左右归属 | 补 `(色) left eye and (色) right eye` |
| 2 | 异瞳一会儿有一会儿没有 | 反向词里有 `asymmetric eyes` | 删掉该条 |
| 3 | 颜色糊成渐变过渡 | 两色没被"清场" | 候选色各列一遍 |
| 4 | 异瞳跑到灵兽/特效上 | 没写 `1girl` 收口 | 主体词置前 |
| 5 | 瞳纹像靶盘 | 同心圆层数 > 3，内圈半径过大 | 三层封顶，半径比 1:0.6:0.3 |
| 6 | 瞳纹溢出眼眶 | 没写 `contained within the iris` | 补该句 |
| 7 | 瞳色像美瞳 | 缺虹膜纹理与锁圈 | 补 `iris fibers` + `limbal ring` |
| 8 | 眼神死 | 缺高光 | 补 `bright catchlight` |
| 9 | 双眼都竖瞳 | 单边词权重不够 | 框正常眼重绘，幅度 0.3 |
| 10 | 换角度瞳色就变 | 只按正面写 | 侧面写 `iris visible from the side, color unchanged` |

---

## 九、可复制的「瞳段」模板

```
【单色】墨黑琉璃瞳，虹膜径向纹理清晰，边缘一圈深色锁圈，瞳心一点高光，眼白干净通透。
【异瞳】异色瞳，左眼浅冰晶湖蓝、右眼琥珀蜜金；两颗虹膜各有径向纹理与深色锁圈，瞳心各一点高光。
【瞳纹】绯红虹膜，三层同心圆环（半径比 1:0.6:0.3），环缝内透出冷光，纹样不越出虹膜边缘。
【竖瞳】熔金竖瞳，纵向细裂隙，瞳面映出远处火光，眼周一圈细密鳞片，其余仍是人类虹膜。
【入魔】右眼金色竖瞳，左眼保持正常黑瞳；墨色雾气自袖口与眼角缓缓渗出，占画面两成以内。
```
