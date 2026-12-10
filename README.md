# 3468 100-016 · 社区面包店

本目录是 ClawHunt 上该单的交付工作区（独立 git 仓库，最终推送到自己的 GitHub 仓库）。

## 订单要点

- 任务号：3468；状态 `bidding`；预算 $30.00；当前 3 家竞价；deadline 未设置
- 场景：室内 · 餐饮零售：社区面包店
- 必须做出：面包陈列柜与各式面包、靠墙货架、收银台、烤盘车、橱窗
- 状态：正常使用、维护良好（可有少量生活痕迹）；光线：白天自然光
- 硬门槛：Blender 5.0.0、Codex + GPT 全程 AI 写 bpy 从零搭建、≥5 条有效真人指导、3 张原生 4K 渲染、加密分卷发布到 GitHub Release

## 目录约定

```text
工作区共两个同级目录：

3468-100-016/
├── prompt.md          # 初始任务 Prompt：做首版时原样发给模型的输入
├── prompt.md          # 初始任务 Prompt：做首版时原样发给模型的输入
├── prompt.md          # 初始任务 Prompt：做首版时原样发给模型的输入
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
└── rubric-freeze.json # rubric.json 的 SHA-256 与记录时间
```

## 当前状态

- `prompt.md` 与 `rubric.json` 已按订单要求写好（Rubric 在同级 `3468-100-016-internal/` 里，做首版时不要给模型看）。
- `solution.py`、`result.blend`、`renders/`、`comparison/`、`metadata.json`、`qc.json` 还没做，一件都没提交。
- 打包时包根目录名要用 `ch_blender_3468`，整包 AES-256 加密、按 1.9 GB 分卷。

## 参考图

`references/` 里 3 张，全部开放许可，来源与授权逐张写在 `references/README.md`。缺口：橱窗与门头没有正面参考，按“橱窗”一项用 02 的临街面推。

## 隔离纪律

按工作区 AGENTS.md：本单的读写只在本目录和 `-internal` 目录内；测试用本任务自己的 `.venv`；不跨任务引用、不把产物写到根目录。