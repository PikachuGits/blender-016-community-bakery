# 3468 · 社区面包店 · 基线与最终版评分报告

- 订单：3468 / 100-016，`ch_blender_3468`
- 场景：室内 · 餐饮零售：社区面包店
- Rubric：v1.2，`sha256:13f4e5010c837e53b69b96e7659c21b37d5b341fe1f8f6db2b5abbcd432bed93`（v1.2 仅规范 `verification.method` 枚举，评分项与权重未变）
- 评分者：Doubao（字节跳动 AI 助手，自评）；指导由用户本人撰写
- 评分时间：2026-12-11T17:20:00+08:00
- 结论：**基线 74.00 → 最终 93.00，净分差 19.00；阈值全部通过。**

## 1. 方法

- 基线与最终版都使用同一版 `rubric.json`（v1.2，31 项、14 个关键项、权重合计 100），逐项只在 0/25/50/75/100 五档取一档，再按权重加权；交付分等于逐项加权合计，不取较高分。
- 评分在 6 轮指导全部结束后进行；写指导期间没有向指导者展示任何逐项得分或评分结果。
- 证据来自三张 4K 原图、`result.blend` 工程审计、`solution.py`、两次后台运行日志和独立复跑；对比图见 `comparison/figures/`。

## 2. 总表

| 维度 | 权重 | 基线 | 最终 | 最终 ≥ 本维度 80% |
|---|---:|---:|---:|---|
| 需求符合度 | 22 | 75.00% | 97.73% | ✓ |
| 几何与建模质量 | 18 | 72.22% | 86.11% | ✓ |
| 材质与视觉真实感 | 18 | 48.61% | 83.33% | ✓ |
| 灯光构图与完成度 | 22 | 73.86% | 97.73% | ✓ |
| 工程与可编辑性 | 10 | 100.00% | 100.00% | ✓ |
| 代码与可复现性 | 10 | 95.00% | 95.00% | ✓ |

| 阈值 | 要求 | 实际 | 结果 |
|---|---:|---:|---|
| 最终总分 | ≥ 85 | 93.00 | PASS |
| 需求符合度 | ≥ 80% | 97.73% | PASS |
| 材质与视觉真实感 | ≥ 80% | 83.33% | PASS |
| 灯光构图与完成度 | ≥ 80% | 97.73% | PASS |
| 基线→最终净分差 | ≥ 15 | 19.00 | PASS |
| 关键项 | 全部 ≥ 75 | 14/14 | PASS |

## 3. 逐项评分

> 证据列：B = 基线，F = 最终；完整路径相对包根目录。理由列先写基线，再写最终。

| 项 | 权重 | 基线 | 最终 | 证据 | 轮次 | 理由 |
|---|---:|---:|---:|---|---|---|
| RF-01 | 8 | 75 | 100 | [B main](../baseline/renders/main.png) / [F main](../renders/main.png) | R1/R2/R3/R5 | 五项都在，但面包陈列以同质圆面包为主，陈列柜层次和价签偏简。<br>→ 五项全部清楚：陈列柜与六类面包、靠墙货架、收银台、烤盘车、橱窗；尺度与摆放可信。 |
| RF-02 | 5 | 75 | 100 | [B main](../baseline/renders/main.png) / [F main](../renders/main.png) | R1/R6 | 空间完整，但窗边吧台与陈列柜之间的通道偏挤，部分角落靠单一镜头成立。<br>→ 三视角围合完整，入口/后门在工程中存在；通道、窗边吧台和收银区的关系成立。 |
| RF-03 | 2 | 100 | 100 | [B main](../baseline/renders/main.png) / [F main](../renders/main.png) | R4 | 无人物、无动画、无真实品牌；Alderfold 为自拟。<br>→ 无人物、无动画、无真实品牌；Alderfold、GAT CRISPS 等均为自拟。 |
| RF-06 | 2 | 50 | 75 | [B main](../baseline/renders/main.png) / [F main](../renders/main.png) | R3/R4/R6 | 表面几乎全新，缺少订单允许的少量使用痕迹。<br>→ 托盘与可颂周围有碎屑，纸袋有折痕，木作有轻微色差；地面仍偏干净，但整体符合维护良好。 |
| RF-04 | 3 | 75 | 100 | [B main](../baseline/renders/main.png) / [F main](../renders/main.png) | R4/R5 | 陈列柜、收银台、货架、橱窗关系基本成立；收银台与陈列柜的衔接偏生硬。<br>→ 陈列柜位于顾客/店员之间，收银台紧邻，货架沿墙，烤盘车不挡通道，窗边吧台留出通行。 |
| RF-05 | 2 | 75 | 100 | [B main](../baseline/renders/main.png) / [F main](../renders/main.png) | R2/R3/R5 | 有乡村面包、法棍、黑麦等 4 种左右，形态偏同质。<br>→ 乡村面包、法棍、吐司、牛奶卷、黑麦、可颂等 6 种以上；价签可读。 |
| GM-01 | 6 | 50 | 75 | [B blend](../baseline/result.blend) / [F blend](../result.blend) | R1/R4/R5 | 整体接触成立，但收银台显示器与台面的支撑偏薄，个别面包与层板有轻微悬浮感。<br>→ 面包贴板、烤盘车轮落地、陈列柜与货架落地；近景未见明显穿插，仅个别接触边略硬。 |
| GM-02 | 4 | 75 | 75 | [B blend](../baseline/result.blend) / [F blend](../result.blend) | R1/R5 | 无可见破面/黑面；部分叶片与纸袋为单面片，近看略薄。<br>→ 关键网格无可见破面或翻转法线；叶片与纸袋仍以薄片/单面为主，属于可控简化。 |
| GM-03 | 4 | 100 | 100 | [B blend](../baseline/result.blend) / [F blend](../result.blend) | — | 关键结构独立成件，8 个集合，命名可读。<br>→ 4690 个对象、8 个集合；陈列柜、面包、货架、收银台、烤盘车、橱窗均可单独选中。 |
| GM-04 | 2 | 75 | 100 | [B blend](../baseline/result.blend) / [F blend](../result.blend) | R5 | 米制单位，主要尺度接近；陈列柜与货架高度略粗。<br>→ 米制单位；陈列柜台面约 0.9 m、货架约 1.8–2 m、单个面包在 0.08–0.4 m 内。 |
| GM-05 | 2 | 75 | 100 | [B blend](../baseline/result.blend) / [F blend](../result.blend) | R1/R5 | 陈列柜有柜体/层板/玻璃/价签，但玻璃和层板偏简；烤盘车轮子落地。<br>→ 柜体、层板、玻璃、价签齐全；面包贴板；烤盘车多层、轮子落地；收银台有台面厚度和柜体。 |
| MR-01 | 5 | 50 | 75 | [B main](../baseline/renders/main.png) / [F main](../renders/main.png) | R1/R2/R3/R4/R5/R6 | 面包像统一材质，玻璃几乎不可见，木/石/金属层次偏平。<br>→ 木、石、黄铜、玻璃、牛皮纸、面包的粗糙度/反射可区分；玻璃有厚度和边缘色，面包仍略偏陶土。 |
| MR-02 | 4 | 50 | 75 | [B main](../baseline/renders/main.png) / [F main](../renders/main.png) | R1/R6 | 地面/墙面以大面积纯色和简单分缝为主，顶面几乎空白。<br>→ 地砖有分缝与轻微色差，墙砖有釉面/缝深，顶面有梁和涂料；顶面仍偏干净。 |
| MR-03 | 3 | 25 | 75 | [B main](../baseline/renders/main.png) / [F main](../renders/main.png) | R3/R4 | 表面全新，几乎没有使用痕迹。<br>→ 可颂/托盘有碎屑，纸袋有折痕，木作有轻微色差；地面磨损仍少。 |
| MR-04 | 2 | 75 | 100 | [B main](../baseline/renders/main.png) / [F main](../renders/main.png) | R4/R5 | 程序纹理为主，比例基本正确；部分木纹重复。<br>→ 无图片贴图，木纹/砖缝/纸纹为程序纹理，比例方向正确；字体在 assets/ 并有许可。 |
| MR-05 | 4 | 50 | 100 | [B main](../baseline/renders/main.png) / [F main](../renders/main.png) | R1/R4/R6 | 陈列柜分层与货架位置大体对，但色调和收银区关系偏概念化。<br>→ 陈列柜分层、货架、收银区关系与参考图一致；色调落在米白/深绿/黄铜范围。 |
| LC-01 | 5 | 75 | 100 | [B main](../baseline/renders/main.png) / [F main](../renders/main.png) | R1/R6 | 主体可读，窗外偏暗，室内高光略平。<br>→ 主体、暗部、窗外都有层次；窗外不过曝；曝光值 0，未靠视图曝光提亮。 |
| LC-02 | 4 | 100 | 100 | [B main](../baseline/renders/main.png) / [F main](../renders/main.png) | — | 48 samples + denoise，画面干净。<br>→ 48 samples + denoise，4K 原图无明显噪点/伪影。 |
| LC-03 | 5 | 50 | 100 | [B main](../baseline/renders/main.png) / [F main](../renders/main.png) | R1/R6 | 有日光方向，但整体偏平，天光/补光层次少。<br>→ 主光从左侧窗进入，天光补亮暗部，冷暖与明暗过渡自然；与参考图亮度相当。 |
| LC-04 | 2 | 75 | 75 | [B main](../baseline/renders/main.png) / [F main](../renders/main.png) | R4/R6 | 三视角互补（整体/结构/细节），但结构图右侧墙字被切。<br>→ 三视角互补；结构图右侧墙字仍被切掉一小截，属于轻微构图瑕疵。 |
| LC-05 | 2 | 50 | 100 | [B main](../baseline/renders/main.png) / [F main](../renders/main.png) | R1/R4/R5/R6 | 主要内容齐全，但货架、顶面、窗外偏空。<br>→ 陈列、包装、面包、灯具、窗外街景层次充分；每个视角都有内容，无明显未完成空白。 |
| LC-06 | 2 | 100 | 100 | [B main](../baseline/renders/main.png) / [F main](../renders/main.png) | — | 3 张 3840×2160 PNG，渲染器直出，无裁切/放大；同一版工程。<br>→ 3 张 3840×2160 PNG，渲染器直出，无裁切/放大；同一版工程。 |
| LC-07 | 2 | 75 | 100 | [B main](../baseline/renders/main.png) / [F main](../renders/main.png) | R6 | 窗外有简单实体轮廓，但立面/树/雨棚偏薄。<br>→ 窗外为实体街道：立面进深、窗台、门洞、雨棚支撑、路缘、树池、树干/主枝/叶簇；世界无图片贴图。 |
| EE-01 | 3 | 100 | 100 | [F blend](../result.blend) | — | 8 个集合，家具/器械有父级或空物体，命名可读。<br>→ 8 个集合，家具/器械有父级或空物体，命名可读。 |
| EE-02 | 3 | 100 | 100 | [F blend](../result.blend) | R5 | 重复构件已实例化/编号；2642 objects 中同名数据共享。<br>→ 234 个共享网格数据块、2576 个关联对象；对象名全部带 3 位编号。 |
| EE-03 | 2 | 100 | 100 | [F blend](../result.blend) | — | 0 负缩放、0 非单位缩放；命名一致。<br>→ 0 负缩放、0 非单位缩放；命名一致。 |
| EE-04 | 2 | 100 | 100 | [F blend](../result.blend) | — | 24/24/54mm，exposure 0。<br>→ 24/24/53mm，exposure 0；室内亮度由天光/面光实现。 |
| CR-01 | 3 | 100 | 100 | [F code](../solution.py) / [F log](../execution.log) | — | 817 行代码，后台一次跑通，exit 0，695 s。<br>→ 1553 行代码，后台一次跑通，exit 0，797 s；生成 result.blend + 3 张 4K。 |
| CR-02 | 3 | 100 | 100 | [F code](../solution.py) / [F log](../execution.log) | — | 基线代码有固定 seed，结构可复跑（基线只做一次冻结）。<br>→ 独立目录复跑：4690 objects / 3902 meshes / 91 materials / 8 collections，对象名、父级、变换、材质、相机签名与交付工程完全一致（SHA-256 95f5affad0690f99ab46cec0fc57b1f68a28a17f2135f591bfacf515abb9d96f）。 |
| CR-03 | 2 | 100 | 100 | [F code](../solution.py) / [F log](../execution.log) | — | 无 open_mainfile/import_scene/外部模型；无网络请求/绝对路径。<br>→ 无 open_mainfile/import_scene/外部模型；无网络请求/绝对路径；仅 assets/xits-math.otf 相对路径。 |
| CR-04 | 2 | 75 | 75 | [F code](../solution.py) / [F log](../execution.log) | — | 参数集中在脚本前部，函数分段；单文件 817 行，部分常量散落。<br>→ 单文件 1553 行，函数分段、seed 固定、相对路径；参数未完全集中到一处。 |

## 4. 指导轮次与前后图

> 以下路径均相对**包根目录**，可直接在交付包内打开；R1 的“前”同时给出 `baseline/renders/main.png`（基线冻结图）和第一轮快照图，二者内容一致。R1–R5 计为 5 条有效真人指导；R6 是用户在讨论后转述的窗外细化指令，未计入有效专家指导数。

| 轮次 | 快照 → 指导时间 | 指导要点（原文节选） | 前图（包内路径） | 后图（包内路径） | 相关评分项（基线→最终） |
|---|---|---|---|---|---|
| R1 | 13:22:55 → 13:41:12 | 缺阴影/光源方向；地板、墙砖、木作、玻璃、金属没有接缝和粗糙度；面包与托盘接触假；面包同质化。 | `baseline/renders/main.png`（基线）；`code_snapshots/before_user_prompt_001/renders/main.png` | `code_snapshots/before_user_prompt_002/renders/main.png` | LC-01 75→100，LC-03 50→100，MR-01 50→75，MR-02 50→75，GM-01 50→75，GM-05 75→100，RF-05 75→100 |
| R2 | 14:06:18 → 14:18:15 | 面包纹理不应一样，要酥软感；不要放烤盘；裂口应断茬；类型要多样（软式/硬式/起酥/面包片）。 | `code_snapshots/before_user_prompt_002/renders/detail.png` | `code_snapshots/before_user_prompt_003/renders/detail.png` | RF-05 75→100，MR-01 50→75，MR-05 50→100，GM-05 75→100 |
| R3 | 14:43:23 → 14:48:41 | 面包仍假；补硬壳/软式/起酥/摆放/碎屑的实物描述；不要工业复制品。 | `code_snapshots/before_user_prompt_003/renders/detail.png` | `code_snapshots/before_user_prompt_004/renders/detail.png` | RF-05 75→100，MR-01 50→75，MR-03 25→75，GM-05 75→100 |
| R4 | 15:11:55 → 15:17:08 | 纸袋“Alderfold”标签镜像；纸袋像塑料壳；小票要自然弯曲；花瓶/植物纸片感；收银机穿模。 | `code_snapshots/before_user_prompt_004/renders/main.png` | `code_snapshots/before_user_prompt_005/renders/main.png` | RF-03 100→100，MR-01 50→75，MR-04 75→100，GM-01 50→75，GM-03 100→100，LC-04 75→75 |
| R5 | 15:38:40 → 15:47:20 | 面数太少（加 1–2 倍）；吐司/切面气孔不自然像纸板；收银机应为钱箱+键盘+显示器；纸盒要牛皮纸。 | `code_snapshots/before_user_prompt_005/renders/detail.png` | `code_snapshots/before_user_prompt_006/renders/detail.png` | GM-02 75→75，GM-05 75→100，MR-01 50→75，MR-04 75→100，EE-02 100→100 |
| R6 | 16:27:05 → 16:34:09 | 窗外立面/雨棚/路缘/树池/树枝要实体进深；招牌改乙烯字；窗外亮度与室内一致。 | `code_snapshots/before_user_prompt_006/renders/main.png` | `renders/main.png`（最终三视图之一） | LC-03 50→100，LC-07 75→100，MR-02 50→75，MR-05 50→100，RF-02 75→100 |

## 5. 技术复核（自动/半自动）

| 项 | 基线 | 最终 |
|---|---|---|
| objects / meshes / materials / collections | 2642 / 2147 / 53 / 8 | 4690 / 3902 / 91 / 8 |
| 相机焦距 | 24 / 24 / 54 mm | 24 / 24 / 53 mm |
| 曝光 / 色彩管理 | 0 / AgX Medium High Contrast | 0 / AgX Medium High Contrast |
| 负缩放 / 非单位缩放 | 0 / 0 | 0 / 0 |
| 动画 / actions | 0 / 0 | 0 / 0 |
| 图片贴图 / 世界贴图 | 0 / 无 | 0 / 无（仅 Background 颜色） |
| 实例/关联复制 | 已有共享网格 | 234 个共享网格、2576 个关联对象；4690 个对象名全部带 3 位编号 |
| 后台一次跑通 | exit 0，695 s | exit 0，797 s |
| 4K 渲染 | 3 × 3840×2160 | 3 × 3840×2160 |
| 独立复跑 | 基线只冻结一次 | 对象/父级/变换/材质/相机签名完全一致（SHA-256 `95f5aff…`） |

## 6. 剩余弱点（不构成阈值失败）

- **MR-03 = 75**：有碎屑、纸袋折痕和木作色差，但地面磨损仍偏少；“正常使用、维护良好”成立，生活痕迹还可以再多一点。
- **LC-04 = 75**：结构补充图右侧墙字仍被切掉一小截，属于轻微构图瑕疵；三视角互补成立。
- **GM-01 / GM-02 = 75**：近景没有明显穿插/破面；叶片、纸袋等薄片件的边缘仍偏薄，属于可控简化。
- **MR-01 = 75**：玻璃已有厚度/边缘色，面包仍略偏陶土；主要材质可区分，但不是完美近景。
- **材质维度 83.33%**：距 80% 线只有 3.33 个百分点，是本单最窄的一项；外部质检若更严格，可能要求补地面磨损或玻璃反射。

## 7. 结论

最终版相对基线提升明显：需求五项齐全，窗外从平面布景变成实体街道，面包类型/切面/碎屑和收银机构造都补齐，4K 三视角同源，工程可复跑。按本单 rubric 自评：**93.00 / 100，净分差 19.00，三个指定维度均 ≥ 80%，14 个关键项全部 ≥ 75，达到交付线。**
