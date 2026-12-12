# Blender 5.0.0 · 社区面包店（ch_blender_3468）

ClawHunt 订单 3468 / 100-016 的交付仓库（第 2 版返修）：室内 · 餐饮零售 · 社区面包店，由 Codex + GPT 6.2 Astra 在 Blender 5.0.0 中写 bpy 从零搭建，真人专家 6 轮看图指导（R1–R5 计 5 条有效指导，R6 为窗外细化 polish），最终三张原生 4K 渲染。

## 返修 v2（2026-12-12）

平台对第 1 次交付给出 `rework_requested`，共 10 条数据/格式/证据问题；场景、三张 4K 渲染和 6 轮指导本身已被认可，本版不重做场景，只修交付数据：

- 交付正文下载区只列加密分卷 Release 直链；哈希区每卷一个 SHA-256；场景签名另置，不再混入下载/哈希区。
- `comparison/scores.json` 按 rubric 31 项完整评分（第 1 版已含 CR-01～CR-04）；本版补评分项编号清单与 Rubric 哈希引用，加权总分为 74.00 → 93.00，未变。
- `metadata.json` 规范 `blender_version`（字符串 `5.0.0`）、`scene_type`（`indoor`）、`human_intervention`（布尔 `true`），补 `baseline.captured_at`，并把 `qc.json` 纳入 `file_hashes`/`FINAL_SHA256SUMS`。
- `conversation/` 改为未经改写的 4 个 Codex 原始 rollout；每轮 `code_files`/`snapshot_artifacts` 登记快照全部 7 个文件。
- `comparison/report.md` 逐轮引用包内真实前后图路径与相关评分项得分；快照打包保留真实 mtime。
- `rubric.json` 的 `verification.method` 改为 `human`/`automatic`/`mixed` 枚举，原说明移入 `verification.steps`；评分项与权重未变，版本记为 v1.2。

## 交付

- **完整加密包**：[GitHub Releases](https://github.com/PikachuGits/blender-016-community-bakery/releases/latest) 中的 `ch_blender_3468.7z`
- 包根目录：`ch_blender_3468/`
- 大小：约 440 MiB（461,174,050 字节），单卷，远低于 1.9 GB 上限
- 加密：7z AES-256，同时加密文件名（`-mhe=on`）
- 卷 SHA-256：`0e0ef9c5a8179a443e991d2ca4f6f982f534e55b61b8cca48a714fba55e3f8ec`
- 解压密码：以 age 公钥加密后的密文放在平台交付正文；本仓库和包内都没有明文密码

## 最终结果

- 最终总分 **93.00 / 100**；基线 74.00；净分差 **19.00**
- 需求符合度 97.73%、几何与建模质量 86.11%、材质与视觉真实感 83.33%、灯光构图与完成度 97.73%、工程与可编辑性 100%、代码与可复现性 95%
- 14/14 关键项 ≥ 75；阈值全部通过（最终 ≥85、三个指定维度 ≥80%、净分差 ≥15）
- 最终工程：4690 objects / 3902 meshes / 91 materials / 8 collections / 3,109,339 faces
- 三张渲染：3840×2160、RGB、PNG，48 samples，Cycles CPU，同一版最终工程
- 独立复跑：空目录 + 包内 assets，exit 0，799.40 s；场景签名 `95f5aff…` 与交付工程逐字相同

## 仓库内容

```text
.
├── solution.py                  # 最终 bpy 代码（从空场景重建）
├── prompt.md                    # 最初任务 Prompt（冻结）
├── rubric.json                  # 评分标准 v1.2（字段规范化）
├── user_prompt_rounds.jsonl     # 6 轮指导记录（原文/时间/快照/哈希）
├── guidance/                    # round_001…006.md 指导原文
├── comparison/
│   ├── scores.json              # 31 项逐项 baseline/final
│   └── report.md                # 评分报告（含轮次前后图说明）
├── metadata.json                # 版本、模型、轮数、文件哈希
├── qc.json                      # 自动检查、问题、有效指导、最终质量
├── verification/                # 独立复跑日志、签名、退出码与耗时
├── references/                  # 3 张真实参考图 + 来源/许可
├── assets/                      # XITS Math 字体 + OFL 许可
└── tests/                       # 仓库侧校验
```

完整包（含 `baseline/`、`code_snapshots/`、`renders/`、`result.blend`、`execution.log`、`conversation/` 原始 rollout、`FINAL_SHA256SUMS`）在 Release 的加密 7z 中；本仓库只保留可公开的源文件与报告。

## 复跑

在包根目录或本仓库根目录（需先有 `assets/`）：

```bash
/Applications/Blender-5.0.0/Blender.app/Contents/MacOS/Blender \
  -b --factory-startup --python-exit-code 1 --python solution.py
```

- Blender 5.0.0（build 2025-11-18 10:00:50，hash `a37564c4df7a`）
- 只读包内 `assets/xits-math.otf`；不联网、不导入成品模型/工程
- 生成 `result.blend`、`renders/main.png|structure.png|detail.png`、`execution.log`
- 本机 CPU 实测 797 s（最终版） / 799 s（独立复跑）

## 场景与合规

- 必须项齐全：面包陈列柜与 6 类以上面包、靠墙货架、收银台、烤盘车、橱窗
- 无人物、无动画、无真实品牌；招牌/包装文字自拟（“Alderfold”）
- 窗外为实体街道（立面进深、窗台、门洞、雨棚支撑、路缘、树池、树干/主枝/叶簇），未用环境贴图
- 参考图只用于建模比对，未作为贴图进入场景；场景内 0 图片贴图
- 父子层级：4620/4690 个对象有父级，104 个空物体，8 个集合；4690 个对象名均带 3 位编号
- 共享网格：234 个共享网格数据块、2576 个关联对象

## 参考图与许可

- `references/01-面包陈列柜.jpg` — Brassluff，CC0 1.0
- `references/02-面包店-整体内景.jpg` — Christophe95，CC BY-SA 4.0
- `references/03-面包货架与烤盘车.jpg` — Bohemian Baltimore，CC BY-SA 4.0
- `assets/xits-math.otf` — XITS Math，SIL Open Font License 1.1

逐张来源、下载地址与 SHA-256 见 `references/README.md`；字体许可见 `assets/OFL.txt`。

## 说明

- 样本按订单要求只通过平台交付给委托方，不另行公开或转售；本仓库只承载可公开的源文件与加密 Release。
- 评分是 AI 助手按冻结 rubric v1.2 的自评，评分者为 Doubao（字节跳动 AI 助手）；指导由用户本人撰写。
