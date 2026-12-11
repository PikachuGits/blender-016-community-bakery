# 3468 100-016 · 社区面包店

本目录是 ClawHunt 上该单的交付工作区（独立 git 仓库，最终推送到自己的 GitHub 仓库）。

## 订单要点

- 任务号：3468；状态 `in_progress`（2026-12-11T12:11:45+08:00 中标，assignment_source=jev_decision）；预算 $30.00，托管已到账
- 交付截止：2026-12-14T12:11:45+08:00（平台 assignment_deadline 为 UTC 2026-12-14T04:11:45，72 小时窗口）
- 场景：室内 · 餐饮零售：社区面包店
- 必须做出：面包陈列柜与各式面包、靠墙货架、收银台、烤盘车、橱窗
- 状态：正常使用、维护良好（可有少量生活痕迹）；光线：白天自然光
- 硬门槛：Blender 5.0.0、Codex + GPT 全程 AI 写 bpy 从零搭建、≥5 条有效真人指导、3 张原生 4K 渲染、加密分卷发布到 GitHub Release

## 目录约定

```text
工作区共两个同级目录：

3468-100-016/
├── prompt.md          # 初始任务 Prompt：做首版时原样发给模型的输入
├── references/        # 随包交付的真实场景参考图 + 来源授权清单（README.md）
├── tests/             # 仓库侧校验脚本（pytest，testpaths 指向这里）
├── pyproject.toml
├── requirements.txt
└── README.md

3468-100-016-internal/
├── task-info.md       # 订单原文、验收标准、场景拆解
├── order.json         # 2026-12-10 API 原始字段快照
├── references-sources-full.md   # 8 单完整来源授权总表
├── rubric.json        # 评分标准（六维权重合计 100，逐项五档锚点），打包时复制到包根目录
├── rubric-freeze.json # rubric.json 的 SHA-256 与记录时间
├── freeze.json        # prompt.md / rubric.json 的冻结记录与时序检查
├── SHA256SUMS         # 冻结时刻的 prompt.md / rubric.json 哈希
└── run-config.json    # 基线所用模型（与 Codex 配置一致）
```

## 当前状态

- `prompt.md` 定稿于 2026-12-10T18:13:03+08:00（sha256 `5a874340…`）；`rubric.json` 冻结于同一时刻（sha256 `ce32d959…`，与 `rubric-freeze.json` 对得上）。
- 基线已冻结于 2026-12-11T13:22:55+08:00：`baseline/`（solution.py、result.blend、execution.log、三张渲染）与 `code_snapshots/before_user_prompt_001/` 同步生成，哈希见 `baseline/baseline_meta.json`。
- 首版规模：2642 objects / 53 materials，CPU 渲染，三张 3840×2160，脚本一次跑通 exit 0（用时 695 s）。
- `freeze.json` 的三项时序检查（rubric 早于基线、基线不晚于首快照、prompt 早于基线）已全部通过。
- 第 1 轮已记账：快照 2026-12-11T13:22:55+08:00 → 指导 2026-12-11T13:41:12+08:00；修改后重渲完成（12 分 10 秒，exit 0）。
- 第 2 轮已记账：快照 2026-12-11T14:06:18+08:00 → 指导 2026-12-11T14:18:15+08:00；修改后重渲完成（exit 0）。
- 第 3 轮已记账：快照 2026-12-11T14:43:23+08:00 → 指导 2026-12-11T14:48:41+08:00；修改后重渲完成（12 分 11 秒，exit 0）。
- 第 4 轮已记账：快照 2026-12-11T15:11:55+08:00 → 指导 2026-12-11T15:17:08+08:00；修改后重渲完成（12 分 36 秒，exit 0）。
- 第 5 轮已记账：快照 2026-12-11T15:38:40+08:00 → 指导 2026-12-11T15:47:20+08:00；修改后重渲完成（2,739,519 面，exit 0），第 6 轮快照 `before_user_prompt_006` 于 16:27:05 拍好，等第六轮指导。
- 仓库侧 `.venv` 已建（Python 3.14.7，pytest、Pillow）。
- 打包时包根目录名要用 `ch_blender_3468`，整包 AES-256 加密、按 1.9 GB 分卷。

## 参考图

`references/` 里 3 张，全部开放许可，来源与授权逐张写在 `references/README.md`。缺口：橱窗与门头没有正面参考，按“橱窗”一项用 02 的临街面推。

## 隔离纪律

按工作区 AGENTS.md：本单的读写只在本目录和 `-internal` 目录内；测试用本任务自己的 `.venv`；不跨任务引用、不把产物写到根目录。
