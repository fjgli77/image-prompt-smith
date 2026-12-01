# 发型：四维定发，跨图不漂

> 发型是**识别度第一名**——同一张脸换发型，读起来就是另一个人；同一套衣服换发型，观众仍然认得出是谁。
> 但它最容易被写成一句「长发」，然后每张图长度都不一样。
> 一句话原则：**长度 + 质感 + 刘海 + 扎法，四维缺一就漂；跨图时发型与瞳色同权重（1.3）。**

---

## 一、四维公式（照顺序写）

```
长度 → 质感 → 刘海 → 扎法 →（发丝修饰）
```

| 维 | 必写 | 词表 |
|---|---|---|
| **长度** | ✅ | `short / medium / long / very long / waist-length / shoulder-length / chin-length` |
| **质感** | ✅ | `straight / wavy / curly / layered / messy / sleek / glossy / matte / voluminous` |
| **刘海** | 有才写 | `bangs / blunt bangs / wispy bangs / side-swept bangs / curtain bangs / hime cut / no bangs` |
| **扎法** | 扎才写 | `ponytail / side ponytail / twintails / hair bun / braid / half-up / drill hair / loose` |
| **发丝修饰** | 建议 | 见 §三 |

**长度不写 = 长短随机**，这是跨图不一致的头号原因，比配色漂移更常见。

### 1.1 三种方言

| 模型 | 写法 | 示例 |
|---|---|---|
| FLUX | 整句人话，30–80 词，词序重要 | `A young woman with glossy black hair in a high bun, a few strands falling` |
| SD / Pony | 逗号标签 | `1girl, long black hair, hair bun, wispy bangs` |
| 即梦 / 豆包 | 自然语言短句，嵌进句子里 | `乌黑长发高束成发髻，鬓角留两缕碎发` |

> **语法混用是"头发不听话"的头号原因**：整句和标签混在一个框里，模型会懵。

---

## 二、刘海（最容易出错的维）

| 中文 | 推荐英文 | 备注 |
|---|---|---|
| 齐刘海 | `blunt bangs` | 最稳 |
| 空气刘海 | `wispy bangs` 或 `side-swept bangs` | ⚠️ **别写 `air bangs`**，成功率偏低 |
| 八字刘海 | `curtain bangs` | 中分向两侧 |
| 斜刘海 | `side-swept bangs` | — |
| 法式刘海 | `wispy French bangs, slightly longer at the sides` | — |
| 姬发式 | `hime cut, blunt bangs with straight side locks` | 侧发必须一起写 |
| 无刘海 | `no bangs, forehead exposed, clean hairline` | 不写"无刘海"模型会自己加 |

**刘海压眉线 → 显幼且显脸短**；写 `bangs stop above the eyebrows` 是建模向的硬要求（可见眉毛才好做表情）。

---

## 三、发丝修饰词（一个词决定"真不真"）

> 加了这些词，从"一顶假发"变成"一个人的头发"。

| 中文 | 英文 |
|---|---|
| 颅顶蓬松 | `voluminous crown` |
| 胎毛碎刘海 | `baby hair along the hairline` |
| 耳前龙须碎发 | `wispy strands in front of the ear` |
| 风吹细碎发丝 | `stray strands blown by the wind` |
| 发尾空气感 | `airy tapered ends` |
| 被撩起的几缕 | `a few strands lifted by the wind` |
| 汗湿贴颈 | `damp strands clinging to the neck` |
| 发缝可见 | `visible part line` |
| 分簇成片 | `hair in distinct clumps` |
| 湿发质感 | `wet-look hair with defined strands` |

**3D / 建模向必写** `hair in distinct clumps, visible part line`——糊成一整块无法分片，无法做动力学。

---

## 四、现代款（高频 18 款，直接拼）

| 气质 | 款 | 写法 |
|---|---|---|
| 甜妹 | 高双马尾 | `high twintails, curled ends, wispy bangs, chestnut brown` |
| 甜妹 | 半扎丸子头 | `half-up top knot, loose strands framing the face, voluminous crown` |
| 甜妹 | 空气齐刘海长直 | `long straight hair, wispy bangs, glossy, chest-length` |
| 甜妹 | 羊毛卷短发 | `short wool-curl hair, chin-length, fluffy small curls` |
| 甜妹 | 公主切 | `hime cut, cheek-length side locks, blunt bangs` |
| 清冷 | 黑长直中分 | `waist-length straight black hair, center part, glossy` |
| 清冷 | 低马尾侧分 | `low ponytail, side part, loose strands` |
| 清冷 | 超A短发 | `sharp short cut, side-parted long bangs, sleek` |
| 清冷 | 湿发背头 | `wet-look slicked-back hair, defined strands` |
| 职场 | 齐肩内扣 | `shoulder-length bob, ends curled inward, side part` |
| 职场 | 精致低盘发 | `neat low bun, a few loose strands, glossy` |
| 职场 | 鱼骨辫低马尾 | `fishtail braid low ponytail, clean texture` |
| 松弛 | 慵懒大波浪 | `loose beach waves, voluminous, side part, ash brown` |
| 松弛 | 日系层次短发 | `layered Japanese short hair, ends flipped out, airy bangs` |
| 松弛 | 层次中长发 | `layered medium-length hair, natural volume, tapered ends` |
| 轻熟 | 复古大波浪 | `retro big waves, bouncy curls, curtain bangs, caramel` |
| 轻熟 | 法式慵懒卷 | `French girl waves, effortless, center part` |
| 韩系 | 云朵烫长发 | `cloud perm long hair, soft fluffy waves, airy bangs` |

**男款高频**：微分碎盖 `textured crop with a subtle part` / 韩式中分 `Korean middle-part, curtain bangs` / 狼尾鲻鱼头 `wolf cut, mullet, layered shag` / 三七分侧背 `3/7 side-part slick back` / 寸头 `buzz cut` / 脏辫 `dreadlocks`

---

## 五、古风发髻（古装直接抄，别自己编）

### 5.1 女

| 类 | 款 |
|---|---|
| 少女闺秀 | 双丫髻、垂挂髻、半披半扎、双侧细麻花辫、蝴蝶结束发、簪花小髻、留仙髻、随云髻 |
| 华贵宫廷 | 高耸云盘髻、望仙髻、鸾凤髻、惊鸿髻、金凤衔珠冠、满头珠翠的朝凤髻、珍珠盘发配玉簪步摇 |
| 江湖侠女 | 古风高束马尾、额前细辫、粗麻绳束发、斗笠压住的长直发、被风吹得凌乱的高马尾 |
| 清冷仙者 | 一支玉簪挽住的松散发髻、侧边单股麻花辫、不束不冠的及腰银发、松散披发 |

### 5.2 男

| 类 | 款 |
|---|---|
| 仙尊道长 | 头顶丸子道髻 + 玉簪、莲花冠束发、玉簪固定盘发、白色发带飘垂 |
| 江湖侠客 | 黑发低束马尾、发带捆束高马尾、松散中分披发、斗笠遮住的凌乱长发 |
| 世家公子 | 半扎长发、白玉发冠束起的墨发、两肩柔顺垂落 |
| 反派魔尊 | 凌乱松散及腰黑发、野性层次碎发、风中飞舞的漆黑长发、半遮住脸的散乱发丝 |

> 古风发髻有固定形制，**别用现代词硬凑**（"高马尾"配"玉簪"会出缝合怪）。写清三件：**髻形 + 固定物（簪/冠/带）+ 垂落方式**。

---

## 六、一致性（跨图不漂）

| 手段 | 做法 |
|---|---|
| 权重 | 发型 **1.3**（与瞳色同级，高于服饰 1.2） |
| 逐字复用 | 发型串整句进锚点块，**只改动作与场景**，不改长度与刘海 |
| 负面 | `extra hair, clumped hair mass, messy hair mass, hair color change, hairstyle change` |
| 反向隔离 | 要长发就别写 `short` 的近义词；`medium length` 与 `waist length` 不许同现 |
| 转换视角 | 侧面写 `hair falling behind the shoulder`，背面写 `visible part line at the crown` + `hairline at the nape` |

**崩坏**：不写发缝 → 换角度发量忽多忽少；不写发际线 → 额头忽高忽低（跨图不一致的高频原因）。

---

## 七、崩坏点（8 条）

| # | 症状 | 根因 | 改法 |
|---|---|---|---|
| 1 | 每张长度都不一样 | 只写"长发" | 写死 `waist-length` 这类具体档位 |
| 2 | 头顶扁塌 | 缺颅顶体积 | 补 `voluminous crown` |
| 3 | 发丝糊成一整块 | 缺分簇 | 补 `hair in distinct clumps` |
| 4 | 空气刘海出成厚刘海 | 用了 `air bangs` | 改 `wispy bangs` / `side-swept bangs` |
| 5 | 发尾毛躁像枯草 | 缺质感词 | 补 `glossy, healthy ends`；要蓬松写 `fluffy` 不写 `dry` |
| 6 | 古装出成现代盘发 | 只有"盘发"没有形制 | 写死髻形名 + 固定物 |
| 7 | 刘海遮眉挡住表情 | 未限高 | 补 `bangs stop above the eyebrows` |
| 8 | 换画风时发型跟着换 | 风格块与发型块混写 | 发型段独立成块，换风格只改风格段 |

---

## 八、可复制的「发段」模板

```
【现代·清冷】黑长直中分，及腰，发丝顺滑有光泽，发根蓬松不贴头皮，耳前两缕龙须碎发，发尾空气感。
【现代·甜】高双马尾，发尾微卷，空气齐刘海，栗棕色，头顶蓬松，碎发自然散落修饰脸型。
【古风·少女】双丫髻，两侧细麻花辫垂至胸前，髻间点缀粉色绒花，鬓角留两缕碎发。
【古风·仙者】及腰银发，一支玉簪挽住松散发髻，余发披散于背后，不束不冠。
【古风·魔尊】凌乱及腰黑发，野性层次碎发，几缕半遮住脸，风中向一侧飞扬。
【建模向】头发分簇成片，发缝清晰可见，齐刘海止于眉线以上，发丝走向一致。
```
