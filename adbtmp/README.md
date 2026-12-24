# adbtmp — 小米 13（fuxi）iOS 27.0.1 移植工作区归档

这是小米 13（`fuxi`，8+256GB，slot a = Android，slot b = iOS 27.0.1 `24A446`，`iPhone18,3`）在 Mrioosts/ZMZMB 成熟线上的移植工作快照。只收录可复现的脚本、工作流、源码补丁和文档；大体积 boot 镜像放在 Releases。

## 镜像（Releases）

发布页：<https://github.com/zyilov/UniXNU-fuxi/releases/tag/fuxi-adbtmp-r92>

| 镜像 | 说明 | 大小 |
| --- | --- | --- |
| [boot_gfx3_persist_r61h.img](https://github.com/zyilov/UniXNU-fuxi/releases/download/fuxi-adbtmp-r92/boot_gfx3_persist_r61h.img) | r61h 高帧基线，持久化图形路径 | 188 MB |
| [boot_r83_mrio_fixed_window.img](https://github.com/zyilov/UniXNU-fuxi/releases/download/fuxi-adbtmp-r92/boot_r83_mrio_fixed_window.img) | 修复 8+256 设备 DRAM 窗口越界后首次成功进系统 | 188 MB |
| [boot_r84_mrio_appleid.img](https://github.com/zyilov/UniXNU-fuxi/releases/download/fuxi-adbtmp-r92/boot_r84_mrio_appleid.img) | 补齐 Apple ID 运行时，App Store 链路正常 | 188 MB |
| [boot_r85_mrio_outside.img](https://github.com/zyilov/UniXNU-fuxi/releases/download/fuxi-adbtmp-r92/boot_r85_mrio_outside.img) | 采纳低地址 ~922MiB outside-DRAM，总内存约 5.8–5.9GiB | 188 MB |
| [boot_r87_stallfix.img](https://github.com/zyilov/UniXNU-fuxi/releases/download/fuxi-adbtmp-r92/boot_r87_stallfix.img) | 去掉 `kt_fixed_zones=120`，加入 `vsync=120` 等实验参数；未解决卡死 | 188 MB |
| [boot_r88_gpudiag.img](https://github.com/zyilov/UniXNU-fuxi/releases/download/fuxi-adbtmp-r92/boot_r88_gpudiag.img) | `vsync=60` + `gpu-diag=5` 诊断版，捕获到 GPU 冻结现场 | 188 MB |
| [boot_r89_gpufix.img](https://github.com/zyilov/UniXNU-fuxi/releases/download/fuxi-adbtmp-r92/boot_r89_gpufix.img) | **当前已知最好**：按 r61h 恢复 GPU 链路（去掉 `-Oz`、去掉两处 RenderTarget 注入），能进抖音推荐流；直播页/退桌面仍会 GPU 提交停摆 | 188 MB |
| [boot_r90_vsync120.img](https://github.com/zyilov/UniXNU-fuxi/releases/download/fuxi-adbtmp-r92/boot_r90_vsync120.img) | 仅把 `vsync=60` 改为 `vsync=120`；实测约 38.9 fps，更差，已回退 | 188 MB |
| [boot_r91_videofix.img](https://github.com/zyilov/UniXNU-fuxi/releases/download/fuxi-adbtmp-r92/boot_r91_videofix.img) | 恢复上游两处 `MTLTextureUsageRenderTarget` 注入；抖音卡在启动页 | 188 MB |
| [boot_r92_texbuf.img](https://github.com/zyilov/UniXNU-fuxi/releases/download/fuxi-adbtmp-r92/boot_r92_texbuf.img) | 只保留 `textureOnBuffer` 的 RenderTarget 注入；抖音仍卡启动页 | 188 MB |

## 目录结构

- `docs/`：移植总览、交接文档、内存布局摘要、r61h 成功报告。
- `source/`：`board.toml`、Adreno740 kits 构建脚本、DarwinBoot 入口与打包脚本。
- `ci/`：
  - `runs/`：r79–r93 的 `mrio_mature_package_*.yml` 工作流，以及 r88–r93 的 `make_*.py` / `dispatch_*.py` / `download_*.py`。
  - `mrio_repo/`：本地产出的 GPU addon、FairPlay/AppleID/SAPD 源码与打包脚本副本。
  - `refs/`：r89 与 r88 的 diff 参考（`r89_ref/`）。
  - `mrio_fuxi_src/`：电池、ADSP、SourceStorage 等探针与补丁片段。
- `scripts/`：本地诊断/分析辅助脚本。
- `zmzmb/`：触摸/按键/基带 overlay 源码、`genpatch.py`、数据种子脚本等。
- `uefi/`、`memlayout/`：UEFI 内存表和内存布局分析文本。

## 关键结论（供后续接手）

1. **内存**：8+256GB 设备高位 DRAM 只有 5GiB，误用 12GB 版布局会在 `0xA00000000` 越界。r85 采纳低地址约 922MiB outside-DRAM 后，总内存约 5.8–5.9GiB；低区 2GiB 暂不能动。
2. **GPU 冻结**：r89 日志 `video_diag.log` 在 `16:31:44` 显示 `q=6229 fb=2086 irq=4753 to=14 gq=1045`，之后 `irq/gq` 不再前进；按 Home 后 `q/flips` 仍每 5 秒 +300（重复最后一帧），但 `irq=4903`、`gq=1068`、`busy=0%`、`err=0`，无 GPU reset、无 Aweme 崩溃报告。结论是 **GPU 命令提交/中断回执停摆，驱动没有复位恢复**，不是抖音进程崩溃。
3. **RenderTarget 注入**：`newTextureWithDescriptor` 与 `textureOnBuffer` 两处 `MTLTextureUsageRenderTarget` 注入都会让抖音在启动页就触发 GPU 提交停摆（r91/r92）。r89 两处都去掉才能进推荐流。
4. **`vsync=120`**：只是 `NativeLegacyDisplay.cpp` 的软件合成 tick，不是面板/DPU 真实扫描时序；单独改成 120 反而降到约 38.9 fps。真正 120Hz 要改 DPU/DSI 时序或面板刷新模式。

## 构建与刷机

- CI 仓库：`zyilov/fuxi-ci`，工作流 `.github/workflows/package-zmzmb-mature.yml`，分支 `zmzmb-mature`/`main`。
- 构建 pin：`9717b407e75364bfce15680cf3d98bb3b58d58ce`（含 r85 8+256 outside-DRAM 补丁）。
- 刷机只做：`fastboot -s a7ff83be flash boot_b <image>` + `fastboot -s a7ff83be set_active b`；重启由用户长按电源完成。

## 未包含的内容

`macos_vm/`、`toywl/`、`zmzmb/*.img`、`device_diag/` 中的大日志和截图、`.ghpat`、FairPlay 凭证 `fuxi_fairplay_credential.bin` 均未提交到仓库；镜像见 Releases，凭证请勿上传到公开仓库。