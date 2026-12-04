# 玄幻 / 修仙 / 3D 国漫：部位方言

> `eyes.md`、`hair.md`、`body-parts.md` 给的是**通用词法**——写实与 2D 都能用。
> 这一份只管一件事：**同一个部位，在 3D 国漫 / 三渲二 / 玄幻修仙语境下，要换一套词。**
> 一句话原则：**先钉介质，再写部位。介质没钉死，五官越写越像欧美 3D 或恐怖谷。**

---

## 〇、先钉介质（三档，选错后面全废）

| 档 | 用户说法 | 必须钉的三句 | 出来是什么 |
|---|---|---|---|
| **A 3D 国漫写实**（漫剧主流） | 3D 国漫、次世代、漫剧人设、玄机风 | `3D 国漫 CG 电影级角色建模` + `面部骨骼偏东方、五官低立体度` + `SSS 次表面散射皮肤` | 国产漫剧立绘（玄机/若森那一路） |
| **B 三渲二** | 三渲二、赛璐璐 3D、动漫渲染 | `cel shading` + `clean lineart` + `simplified hands` | 2D 外观 + 3D 体积 |
| **C 半写实美型 3D**（游戏向） | 原神向、崩铁向、游戏立绘 | `semi-realistic 3D character render` + `anime-style 3D CG character art` + `stylized facial structure` | 游戏角色卡 |

**A 档最容易翻车的一句**：不写 `面部骨骼偏东方、五官低立体度`，AI 默认按欧美 3D 出——深眼窝、高眉骨、厚唇、宽鼻，出来是迪士尼/皮克斯脸，不是国漫脸。

### 0.1 三档的介质隔离反向（防串味）

| 目标 | 反向 |
|---|---|
| A 3D 国漫写实 | `anime 2D, cel shading, flat color, chibi, western cartoon, pixar style, plastic skin, Q版, 平涂` |
| B 三渲二 | `photorealistic, PBR skin pores, hyperreal, oil painting, thick outline, chibi` |
| C 半写实美型 | `photorealistic human, real pores, uncanny valley, western realistic 3D, cartoon` |

**铁律**：`PBR` 与 `cel shading` 不同现；`real pores` 与 `3D 国漫` 不同现（写了就变真人）。

---

## 一、眼：3D 异瞳 / 神性瞳 / 灵纹瞳

### 1.1 3D 眼的第一杀手是"玻璃珠化"

> 一个大黑瞳 + 一个白点 = 玩具。这是 3D 与动漫风出图最常见的好眼障碍。

**修法（三层高光结构）**：

```
瞳孔内有渐变（外深内浅）, 主高光在左上, 底部一道反光弧, 虹膜径向纹理
```

| 高光层数 | 效果 | 实测 |
|---|---|---|
| 1 层 | 眼睛是死的 | — |
| **2 层** | **有神，甜区** | 好眼率 50% → 80%+ |
| 3 层 | 过曝，瞳孔白花花 | 别用 |

**3D 专用补强**：`iris with subsurface glow`（虹膜透光）+ `wet corneal highlight`（角膜湿润反光）——这两句是 3D 眼睛不塑料的关键。

### 1.2 视线必须写

不写视线方向 → 一双"各看各处"的眼，双人图尤其涣散。

| 要的效果 | 写法 |
|---|---|
| 看观众 | `looking at viewer` / `both characters looking at viewer` |
| 看远处 | `gazing into the distance, unfocused pupils` |
| 侧看 | `looking to the side, three-quarter gaze` |
| 垂眸 | `downcast eyes, eyelids lowered` |

### 1.3 3D 异瞳（在 3D 国漫里的写法）

在 `eyes.md` §三四步之上，3D 档要额外做三件事：

```
heterochromia, 左眼琥珀金、右眼浅冰蓝,
两颗虹膜均有径向纹理与深色锁圈, 瞳心各一点湿亮高光,
iris with subsurface glow, wet corneal highlight, 双侧眼白干净一致
```

| 3D 专属要点 | 为什么 |
|---|---|
| `两颗虹膜均有…` 重复写 | 3D 渲染会把"材质描述"只挂到主眼，另一眼变平涂 |
| `眼白干净一致` | 异瞳最常见的 3D 崩坏是一只眼白偏红/偏灰，像发炎 |
| 锁圈两边都写 | 少了锁圈，两色眼会被读成"拼贴" |

> ⚠️ **普通角色反向加 `heterochromia`** ——这是 3D 与动漫出图里防"两眼颜色不一致"的有效护栏。**异瞳角色必须删掉它**（详见 `eyes.md` §3.3）。

### 1.4 神性瞳（玄幻 / 修仙专用）

| 档 | 写法 | 视觉 |
|---|---|---|
| **神性**（帝君/神女/仙尊） | `molten gold iris with soft inner glow`、`pupil radiating faint golden light`、`no visible sclera veins` | 金/琥珀，光从瞳内透出，眼白极干净 |
| **仙气**（剑仙/医仙） | `clear pale-blue iris like polished glass`、`single soft catchlight`、`calm unreadable gaze` | 冰蓝/浅银，玻璃质，情绪压平 |
| **魔性**（魔尊/圣女） | `deep crimson iris`、`faint dark ring around the iris`、`glow only in the pupil center` | 暗红/酒红，光只在瞳心 |
| **妖异**（狐妖/鲛人） | `vertical slit pupil`、`iridescent teal-to-purple iris`、`eyes reflecting water light` | 竖瞳 + 变色 |
| **瞳纹**（瞳术/契灵） | 几何描述，见 `eyes.md` §四；3D 加 `engraved pattern on the iris surface, catching light at the edges` | 纹样有厚度、边缘受光 |

**3D 口径的一句话**：玄幻瞳不要写"发光的大眼睛"，要写**"光从虹膜内部透出来"**（`inner glow` / `subsurface glow`），否则整颗眼变成 LED 灯珠。

### 1.5 眼崩修复（3D 档参数）

| 症状 | 手段 |
|---|---|
| 大小眼 / 一眼死 | 蒙版框**整只眼含眼眶边缘**（别只涂瞳孔），幅度 **0.5 → 0.6 → 0.7** 递进，蒙版模糊 4–8px |
| 两眼颜色不一致 | 框坏的那只，提示只写该眼；反向加 `heterochromia`（当角色不是异瞳时） |
| 高光错位（两眼反光方向不同） | 补 `consistent light direction in both eyes` |
| 眼神涣散（双人图） | 补 `both characters looking at viewer` |
| 眼白泛红/发炎 | 补 `clean white sclera`，降幅度到 0.45 |

> 眼睛修图的重绘幅度**高于手**（0.5–0.7 vs 0.35–0.45）——眼睛区域小、结构少，容忍度更高。

---

## 二、手：3D 修长手 / 法相手 / 结印

### 2.1 3D 国漫的手要"修长 + 关节可见"

```
修长手指, 指节分明, 指甲圆润, 手背可见骨节与浅淡血管,
soft skin texture, relaxed hand posture, five fingers on each hand
```

| 词 | 作用 | 不写会怎样 |
|---|---|---|
| `five fingers on each hand` | 数量锚定 | 多/少一根 |
| `correct finger count` | 二次强调 | — |
| `visible knuckles` | 关节分段 | 手指糊成面条 |
| `relaxed hand posture` | 姿态放松 | 随机扭曲 |
| `soft skin texture` | 3D 质感 | 塑料手 |

### 2.2 姿态崩坏率（实测，按这个排序决定构图）

| 姿态 | 崩坏率 |
|---|---|
| 自然下垂 | ~15% |
| 握拳 | ~35% |
| 比心 | >60% |
| OK 手势 | ~70% |

→ **玄幻立绘的构图次序**：拢袖 > 垂手 > 握剑柄 > 单手托腮 > 结印 ≫ 比心/OK。

### 2.3 法相手 / 结印（玄幻高危区，但不得不写时）

| 需求 | 安全写法 | 高危写法 |
|---|---|---|
| 掐诀 | `fingers loosely curled, thumb touching the middle finger, hand at chest level` | `hand seal` / `mudra` / `结印`（模型自由发挥成鸡爪） |
| 托法器 | `palm open upward, holding a floating jade orb` | `casting spell with both hands` |
| 剑指 | `index and middle fingers extended together, other fingers curled, pointing forward` | `sword finger gesture` |
| 掌心生光 | `open palm facing viewer, faint rune glowing on the palm` | `magic hands` |

**通用降崩三招**：① 只让**一只手**做动作，另一只手垂放/拢袖；② 动作写"手指状态 + 手的高度"，不写动作名；③ 出图量翻倍去挑。

### 2.4 3D 修手（框选范围要比 2D 大）

- 框选**连手腕带小臂**（只框指尖，AI 不理解整体姿势，会画歪）
- 提示词写"手指 + 手在干什么"：`修长手指按在琵琶弦上, 食指微勾, 指节分明`
- 幅度 0.35–0.45；蒙版边缘羽化
- 3D 档额外补 `subsurface scattering on fingertips`（指尖透光）——不加，修完的手和原图肤色接不上

---

## 三、足：赤足 / 仙履 / 玉足

### 3.1 赤足（玄幻最高频——仙人不穿鞋）

```
bare feet, five toes on each foot, visible arch of foot,
prominent ankle bone, defined heel, 皮肤冷白通透, 趾尖微粉
```

3D 档补两句：`soft shadow under medial arch`、`subtle sheen on the instep`（脚背柔光）。

**玄幻专属加法**（不写就没有仙气）：

| 件 | 写法 |
|---|---|
| 悬空 | `feet floating slightly above the ground, no contact shadow`（配"踏空"仙人） |
| 踏水/踏云 | `toes touching the water surface, faint ripples spreading` |
| 铃铛 | `silver bells tied at the ankle`（走动时有声，静态时是细节） |
| 纹路 | `faint silver runes tracing the ankle` |
| 尘土不染 | `clean soles, no dirt`（凡人才脏） |

### 3.2 仙履（写鞋时的四层）

| 层 | 写法 |
|---|---|
| 鞋型 | `云头履` / `翘头履` / `软底绣鞋` / `boots with cloud-pattern cuff` |
| 材质 | `凝玉软底` / `霜银缎面` / `暗纹锦` |
| 纹样 | `极简镇渊纹路` / `银线流云暗纹` |
| 状态 | `鞋面微沾晨露` / `崭新如初` |

> 玄幻鞋履最忌"现代厚底鞋"——写 `platform shoes` / `chunky sneakers` 立刻出戏。

### 3.3 3D 脚趾的两个专属崩坏

1. **脚趾粘连成一片**（3D 渲染把五个趾当一整块曲面）→ 补 `toes clearly separated, ambient occlusion between toes`
2. **趾甲缺失或长在肉上** → 补 `visible toenails, natural nail bed`

视角：`from slightly above, three-quarter view` 是脚最好看的角度；`low angle` 必崩（见 `body-parts.md` §7.1）。

---

## 四、身：仙骨 / 玉肌 / 灵纹 / 法相

### 4.1 三档身形（玄幻/修仙别写成健身模特）

| 型 | 写法 | 谁用 |
|---|---|---|
| **仙骨型** | `slender and upright build, narrow shoulders, long limbs, 体态挺拔如松` | 剑仙、仙尊、清冷女主 |
| **战神型** | `broad shoulders, defined deltoid, lean muscular, 肩宽约两倍头宽` | 战神、魔将、体修 |
| **少年型** | `slim youthful build, 7-head proportion, 骨架小而轻` | 弟子、少年主角 |

**共同铁律**：必写头身比（`7 头身` / `7.5 头身`）；不写必漂向可爱或欧美超模。

### 4.2 玉肌：3D 玄幻皮肤的四句

```
皮肤冷白通透, 有次表面散射的通透感（SSS）,
不出现真人毛孔与油光, 也不出现塑料反光,
锁骨与颈侧有柔和透光
```

| 要写 | 别写 |
|---|---|
| `subsurface scattering`、`translucent`、`soft sheen` | `real pores`、`oily`、`plastic` |
| `冷白如玉` / `冰感` / `瓷感` | `pale dead skin`（会出病态） |

> 3D 玄幻的皮肤只有两个失败方向：**塑料**（缺 SSS）与**真人**（写了毛孔）。中间那条窄缝就是"玉"。

### 4.3 灵纹 / 契纹 / 咒印（身体纹样）

| 类 | 写法 | 位置纪律 |
|---|---|---|
| 额印（神格） | `faint silver crescent mark between the brows, softly glowing` | 只一处，眉心 |
| 花钿 | `tiny ice-blue floral mark on the forehead` | 小，不压眉 |
| 手臂灵纹 | `thin golden runes winding along the forearm, fading at the elbow` | **单侧**，且有"渐隐" |
| 契纹（禁忌） | `dark red seal patterns on the wrist, partially hidden under the sleeve` | 半遮，比全露高级 |
| 全身咒印 | `runic circuit lines over the shoulder blade` | 大面积只给一次，别铺满 |

**三条纪律**：① 纹样必须写"边界"（`fading at` / `contained within`）；② 只有一处会发光；③ 纹样不跨关节（跨关节的纹路会让图看不出结构）。

### 4.4 法相 / 虚影（体量）

详见 `fantasy-elements.md` §二；这里只记部位相关的一条：**法相的手/眼要与本体同形**（`a giant spectral hand mirroring the character's own hand shape`），否则出成"另一个怪物的手"。

---

## 五、发：3D 发丝建模 + 古风髻口径

### 5.1 3D 与 2D 的发不是一套词

| 维度 | 3D 国漫 | 2D |
|---|---|---|
| 质感 | `单根发丝清晰, 发丝各向异性透光, 发丝自然垂落` | `发束分块, 一处高光带` |
| 分片 | `hair in distinct clumps, visible part line` | `发丝分束，刘海一片高光` |
| 体积 | `voluminous crown, soft shadow under the hair mass` | `发块投影落在额头` |
| 忌 | `flat hair` / `sticker hair`（贴片感） | `单根发丝`（画不出来） |

**3D 档必写的一句**：`anisotropic strand highlight`（发丝各向异性高光）——这是 3D 头发"是头发不是塑料条"的唯一标志。

### 5.2 古风发髻的 3D 口径

在 `hair.md` §五 的髻名之上，3D 档补三件（缺一件就像假发套）：

1. **髻形体积**：`高髻有明显的体块与收束点`（不写 = 一团）
2. **固定物**：`鎏金云纹发冠束发` / `一支玉簪斜插` / `发带缠绕两圈`
3. **垂落方式**：`两缕鬓发垂至锁骨` / `后发披散及腰` / `无多余碎发`

**髻 + 冠 + 簪的关系要写清谁在外**：`发冠罩住发髻，玉簪穿过冠孔`——不写就出"簪子浮在头发上"。

---

## 六、面：东方骨相三句

### 6.1 三句定国漫脸

```
面部骨骼偏东方, 五官低立体度, 眼窝浅, 眉骨平缓, 鼻梁细直而不高挺
```

| 不写会怎样 | 具体表现 |
|---|---|
| 缺"偏东方" | 出欧美 3D：深眼窝、高眉骨、宽鼻翼、厚唇 |
| 缺"低立体度" | 出真人：面部起伏过大，恐怖谷 |
| 缺"眼窝浅" | 出混血脸，且眼影位置不对 |

### 6.2 国漫脸的三个失败方向（各对应一句反制）

| 失败 | 反制 |
|---|---|
| **欧美 3D 脸** | `东方骨相, 面部骨骼偏东方, 五官低立体度` |
| **恐怖谷真人** | `符合动画美学而非恐怖谷, 不出现真人毛孔` |
| **网红 AI 脸** | 一个不对称特征（见 `face-spec.md` §5.1）+ 独家瞳色（琥珀金 / 浅紫 / 酒红） |

> **独家瞳色是 3D 国漫最便宜的辨识度**：市面黑瞳扎堆，琥珀金、浅紫、酒红、冰蓝、翠绿这五个一上，立刻"告别黑色瞳仁网红脸"。

### 6.3 3D 五官的五件材质

| 部位 | 3D 写法 |
|---|---|
| 皮肤 | `SSS 次表面散射`, `no plastic`, `soft sheen` |
| 眼 | `wet corneal highlight`, `iris subsurface glow` |
| 唇 | `subtle translucency at the lip edge`, `低饱和唇色` |
| 眉/睫 | `single-strand eyebrows`, `睫毛根根分明` |
| 发 | `anisotropic strand highlight` |

---

## 七、玄幻专属小件（写一个人物时最容易漏的五处）

| 件 | 写法 | 注意 |
|---|---|---|
| 耳 | `slightly pointed ears`（精灵/妖族）／`鱼鳃纹理 on the neck`（鲛人） | 写"轻微"，写"尖长"会变精灵族 |
| 角 | `small pale horns above the temples, matte bone texture` | 位置在额角，不在头顶正中 |
| 瞳光溢出 | `faint light spilling from the eyes onto the cheekbones` | 只写一处，别满脸发光 |
| 指甲 | `long translucent nails with faint pearl sheen` | 长度到指尖 1/3，再长就变妖魔 |
| 体温可视 | `breath visible in cold air` / `frost forming where fingers touch` | 比"气场强大"有效十倍 |

---

## 八、崩坏点（12 条，全部是"介质没钉死"的派生）

| # | 症状 | 根因 | 改法 |
|---|---|---|---|
| 1 | 出成欧美 3D 脸 | 没写"东方骨相/低立体度" | 补三句 |
| 2 | 皮肤像塑料 | 缺 SSS | 补 `subsurface scattering` |
| 3 | 皮肤像真人（恐怖谷） | 写了毛孔/油光 | 删 `real pores`，加 `动画美学` |
| 4 | 眼睛像玻璃珠 | 一层高光 + 平涂虹膜 | 两层高光 + 瞳孔渐变 + 底部反光弧 |
| 5 | 两眼反光方向不同 | 没锁光照方向 | 补 `consistent light direction in both eyes` |
| 6 | 异瞳第二只眼变平涂 | 3D 材质只挂主眼 | 两颗虹膜各写一遍材质 |
| 7 | 异瞳一只眼白偏红 | 缺眼白描写 | 补 `clean white sclera, both eyes` |
| 8 | 手糊成面条 | 缺 `visible knuckles` | 补关节词 + 换简单姿态 |
| 9 | 结印出成鸡爪 | 写了动作名 | 改"手指状态 + 手的高度" |
| 10 | 脚趾粘成一片 | 3D 把五趾当一曲面 | 补 `toes clearly separated` + 趾间 AO |
| 11 | 发髻像假发套 | 缺髻形体积/固定物/垂落 | 三件补齐 |
| 12 | 簪子浮在头发上 | 没写层叠关系 | 写"冠罩髻、簪穿冠" |

---

## 九、可复制的整段模板（3D 国漫口径）

### ① 仙侠女主（清冷系）

```
3D 国漫 CG 电影级角色建模, 次世代, 面部骨骼偏东方, 五官低立体度, 眼窝浅, 眉骨平缓。
皮肤冷白通透, 次表面散射质感, 无真人毛孔也无塑料反光。鹅蛋脸, 下颌线柔和干净。
远山淡眉, 细长杏眼, 浅冰蓝虹膜如磨砂玻璃, 主高光在左上、底部一道反光弧,
虹膜有径向纹理与深色锁圈, 眼白干净, 视线平视, 情绪压平。
发为墨黑长直及腰, 单根发丝清晰, 发丝各向异性高光, 发缝可见;
高髻有明确体块, 鎏金云纹发冠罩住发髻, 一支玉簪穿过冠孔, 两缕鬓发垂至锁骨。
身形挺拔修长, 7.5 头身, 肩宽约 1.6 头宽, 腰细。
双手拢在广袖中, 只露出指尖, 指节分明。
赤足, 五趾分明, 足弓可见, 踝骨突起, 悬空离地一寸, 无接触阴影。
纯白背景, 柔和棚拍柔光叠加冷调侧光, 8K。
```

### ② 魔尊（入魔单边）

```
3D 国风玄幻 CG, 青年魔尊, 全身立绘, 面部骨骼偏东方。
右眼暗红竖瞳、瞳心有极淡的光, 左眼保持正常黑色圆瞳, 两颗虹膜各写材质与锁圈;
眼白干净, 双侧反光方向一致, 眼尾略带上挑。眉骨平缓, 鼻梁细直。
墨黑长卷发凌乱及腰, 野性层次碎发, 几缕半遮住脸, 发丝各向异性高光。
黑色魔气自袖口与眼角缓缓渗出, 贴皮肤蔓延, 占画面两成以内。
黑金长袍, 龙纹暗纹, 肩宽约两倍头宽, 三角肌分明。
一只手垂在身侧, 手指自然微屈、指节分明; 另一只手拢于袖中。
脚穿黑金战靴, 靴口云纹, 脚下破碎石台。
电影级灯光, PBR 材质但皮肤保留 SSS, 8K。
```

### ③ 剑修男主（战神型）

```
3D 国风动漫写实, 年轻男性剑修, 7.5 头身, 挺拔如松。
剑眉星目, 眼瞳深邃锐利, 虹膜深棕带径向纹理, 双高光, 视线直视。
冷白肤色, SSS 通透, 下颌线清晰, 薄唇紧抿。
黑色长发半束高马尾, 鎏金云纹发冠, 额前碎发利落, 发尾随风轻扬。
月白交领长袍, 云纹浮雕, 玄黑护肩, 腰束玉带。
一手按剑柄, 指节分明、拇指在护手一侧; 另一手垂于身侧自然微屈。
足下云纹白靴, 靴底与地面有接触阴影。
晨曦侧逆光, 发丝边缘有金辉轮廓光, 体积光, 8K。
```

---

## 十、非人附加体（角 / 尾 / 翼 / 触手）

> 妖族、龙裔、魔族、鲛人的识别点**不在脸上**，在附加体上。旧版把眼手足以发面六处都写透了，唯独这一块是空白——结果是"发色一变就当妖"。

### 10.1 角（8 型）

| 型 | 一句写法 | 用在哪 |
|---|---|---|
| **直角** | `额角两侧一对直上的角质短角，表面有环纹` | 牛妖、魔族 |
| **盘角** | `太阳穴上方羊角状盘角，向后卷两圈` | 羊妖、牧神 |
| **鹿角** | `颅顶两侧分叉鹿角，枝端玉质` | 灵族、林神 |
| **龙角** | `额上向后掠的分叉龙角，覆细鳞` | 龙裔、龙君 |
| **独角** | `额心一根独角，根部一圈骨环` | 独角兽、神兽 |
| **骨角** | `不规整的骨角，表面有裂纹与缺口` | 骸骨系、魔修 |
| **水晶角** | `半透水晶角，内部有光丝流动` | 冰系、灵体 |
| **机械角** | `金属角，中段有接口，缝里透蓝光` | 赛博、机甲 |

> 必写**从哪长出来**（额角 / 太阳穴 / 颅顶两侧）+ **是否压住头发**。不写这两项，角会浮在发上。

### 10.2 尾（6 型）

| 型 | 一句写法 | 用在哪 |
|---|---|---|
| **龙尾** | `龙尾自尾椎伸出，覆鳞，尾端有鳍` | 龙裔 |
| **狐尾** | `三条狐尾自身后垂落，尾尖浅色` | 狐妖（几条必须写数字） |
| **猫 / 豹尾** | `细长猫尾，尾尖微卷` | 兽人、妖族 |
| **鲛尾** | `自腰下化为鲛尾，鳞片带虹彩` | 鲛人（此时不写腿） |
| **骨尾** | `骨节相连的尾，末端一截断口` | 骸骨、亡灵 |
| **机械尾** | `分节机械尾，关节处有液压杆` | 赛博、机甲 |

> 必写**起点**（尾椎 / 腰后）与**姿态**（垂 / 卷 / 甩），以及**与衣摆的关系**（从开衩伸出 / 破衣而出）。

### 10.3 翼（6 型）

| 型 | 一句写法 | 用在哪 |
|---|---|---|
| **羽翼** | `羽翼半展，最长一根飞羽过肩` | 天使、神族、鸟族 |
| **蝠翼** | `蝠翼膜质，翼骨三指，边缘有破口` | 魔修、吸血鬼 |
| **龙翼** | `龙翼以膜连骨爪，翼展约身高 1.5 倍` | 龙裔 |
| **光翼** | `光翼半透，边缘散成粒子`（**亮度压低，别糊脸**） | 神族、飞升 |
| **机械翼** | `折叠机械翼，翼面有散热缝` | 赛博、机甲 |
| **残翼** | `一侧翼残缺，断口结痂` | 堕落、战损 |

> 必写**展开度**与**占画面比例**：满翼会吃掉构图，半身像只露翼根。

### 10.4 触手 / 附肢（4 型）

| 型 | 一句写法 | 用在哪 |
|---|---|---|
| **触手** | `自身后伸出六条触手，内侧有吸盘`（**给数字**） | 深渊、海怪、克苏鲁 |
| **节肢** | `背部四对节肢，关节外翻` | 蛛妖、虫族 |
| **藤蔓** | `自肩胛生出藤蔓，尖端带花苞` | 植物系、木灵 |
| **影手** | `身后浮现两只虚影之手，边缘散成黑雾` | 魔修、亡灵 |

### 10.5 六条纪律

1. **只加 1–2 类**：角 + 尾可以，角 + 尾 + 翼 = 怪物，脸完全看不见。
2. **必写连接处**：角接发际、翼接肩胛、尾接尾椎——连接处不写，附加体就"挂在身上"。
3. **必写与服装的关系**：穿洞 / 压住 / 从开衩出。翼根被衣服盖住却不写穿洞，是最常见的穿帮。
4. **材质必给**：角质 / 鳞 / 骨 / 膜 / 光 / 金属，六选一。
5. **尺度必给参照**：`角高约一头`、`翼展约身高 1.5 倍`、`尾长过膝`。
6. **数量必给数字**：`三条狐尾`、`六条触手`；写"数条"必乱。

### 10.6 崩坏（六条）

1. 角从头发里长出来，没写发际 → 像插上去的。
2. 翼根在背上，衣服完好 → 翼从布里穿出，穿模。
3. 尾没有起点 → 像挂在腰上的道具。
4. 触手数量不定 → 每张图条数不一样。
5. 光翼过亮 → 吃掉半张脸。
6. 附加体比例失衡（角比头大、翼比人长两倍）→ 出怪物而非妖族。

---

## 十一、自检（九问）

1. 介质钉死了吗？（A/B/C 三档选了一个，不是三档混杂）
2. 写了"东方骨相 / 低立体度"吗？（不写必出欧美脸）
3. 皮肤是 SSS 吗？有没有误写 `real pores`？
4. 眼睛是两层高光 + 瞳孔渐变，还是一个大黑点？
5. 异瞳的两颗虹膜，材质是不是都写了一遍？
6. 手只让一只手做动作了吗？动作是写"状态"还是写"名字"？
7. 赤足写了 `five toes on each foot` 吗？足弓/踝骨写了吗？
8. 有附加体时，写了连接处（发际 / 肩胛 / 尾椎）吗？数量给了数字吗？
9. 附加体与服装的关系写了吗（穿洞 / 压住 / 从开衩出）？

> 一题答不上，回去补那一句，别加形容词。**部位词法是"少而准"，不是"多而全"。**
