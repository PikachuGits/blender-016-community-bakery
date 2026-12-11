# 独立复跑验证 · ch_blender_3468

## 目的

证明 `solution.py` 在 **空场景 + 包内 `assets/`** 条件下，用 Blender 5.0.0 后台模式可独立重建最终工程与三张 4K 渲染，并且重建结果与交付的 `result.blend` 在对象、父级、变换、材质、相机、场景设置上一致。

## 环境

- macOS 27.2.1，Apple M4 Max，36 GB
- Blender 5.0.0，build 2025-11-18 10:00:50，hash `a37564c4df7a`
- 工作目录：`/tmp/3468-verify-final`（空目录，仅复制 `solution.py` 与 `assets/`）
- 未读取、未打开交付的 `result.blend`

## 命令

```bash
cd /tmp/3468-verify-final
/Applications/Blender-5.0.0/Blender.app/Contents/MacOS/Blender \
  -b --factory-startup --python-exit-code 1 --python solution.py
```

## 结果

- `exit_code.txt` = 0；脚本自报 `Completed in 799.40 seconds. Script exit code 0.`；`/usr/bin/time -p` 的 `real` = 800.37 s。
- 构建：4690 objects / 3902 meshes / 91 materials / 8 collections；3,109,339 faces。
- 三张复跑渲染：3840×2160、RGB、PNG；`main` 17:07、`structure` 17:11、`detail` 17:16。
- 复跑 `result.blend` 的 SHA-256：`7ba42b676dd70c3a8b3b99b030aa620c3079f3abd127117a471d66cf47fd5028`（与交付 `result.blend` 字节不同，属 Blender 保存内部顺序差异）。
- 场景签名（对象名、类型、父级、世界矩阵、网格名、材质列表、相机、渲染设置）：
  - 交付：`95f5affad0690f99ab46cec0fc57b1f68a28a17f2135f591bfacf515abb9d96f`
  - 复跑：`95f5affad0690f99ab46cec0fc57b1f68a28a17f2135f591bfacf515abb9d96f`
  - **逐字相同**，见 `repro_signature_delivered.txt` / `repro_signature_rerun.txt`。
- 复跑三张图与交付三张图的像素哈希不同（Cycles CPU 多线程采样噪声差异），但场景签名一致、构图与内容一致；验收以场景签名和可复现性为准。

## 文件

| 文件 | 说明 |
|---|---|
| `repro_execution.log` | 复跑 Blender 原始日志（命令头、构建计数、三次渲染、退出码、耗时） |
| `repro_exit.json` | 命令、退出码、耗时、签名、计数、复跑渲染哈希 |
| `repro_signature.py` | 签名脚本；对任一 `result.blend` 运行即可得到同一格式的 SIG |
| `repro_signature_delivered.txt` | 交付 `result.blend` 的签名输出 |
| `repro_signature_rerun.txt` | 复跑 `result.blend` 的签名输出 |
| `repro_result_sha256.txt` | 复跑 `result.blend` 的 SHA-256 |
| `repro_main_sha256.txt` / `repro_structure_sha256.txt` / `repro_detail_sha256.txt` | 复跑三张图的 SHA-256 |
| `repro_renders/` | 复跑三张 4K 图（仅作验证证据，不替代交付 `renders/`） |
| `final-freeze.json` | 最终冻结记录（第 6 轮快照 → 指导 → 重渲时序） |
| `baseline-freeze.json` | 基线冻结记录（prompt/rubric 早于基线、基线不晚于首快照） |
| `age-public-key.txt` | 本单 age 公钥（交付正文密码密文用） |
