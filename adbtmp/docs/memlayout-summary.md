# fuxi 8+256（a7ff83be）安卓侧内存布局采集 — Phase 0 结果（2026-12-23）

## 条件
- Android 16，slot `_a`，model 2211133C，uid shell（2000），无 root（`adb root` 被拒，无 `su`）。
- 无 root 下直接读 `/proc/iomem`、`/proc/cmdline`、`dmesg`、`/proc/device-tree/*/reg`（SELinux 拒绝）。
  可读：`/proc/zoneinfo`、`/proc/meminfo`、`/sys/devices/system/memory/` 目录列表、`/proc/device-tree` 目录列表。

## 实测数据
- `/proc/meminfo`：MemTotal = 7,373,212 kB（= 1,843,303 页 = 7,199.4 MiB）
- `/proc/zoneinfo`（Node 0, zone Normal）：
  - start_pfn = 524288 = 0x80000000
  - spanned = 9,961,472 页 = 38 GiB → 线性区末尾 0xA00000000
  - present = 2,019,487 页（7.70 GiB）
  - managed = 1,843,303 页（7.03 GiB，恰等于 MemTotal）
- `/sys/devices/system/memory/` 内存块（64 个，block=128 MiB 可由两端对齐反推）：
  - 16..31 → 0x80000000..0x100000000（低区 2 GiB）
  - 272..319 → 0x880000000..0xA00000000（高区 6 GiB，48 块连续）
  - 说明 Linux 的 /memory 节点声称了整段 0x880000000..0xA00000000（含其中的洞）。

## 与文档/仓库对照（docs/zh/devices/fuxi-*.md，uefi-fuxi c5793bc2）
- 8 GB 机与 12 GB 机共同为 RAM 的高区行："0x880000000 + 0x39D00000"（922 MiB）与 "0x8C0000000 + 0x140000000"（5 GiB）。
- 0x8B9D00000..0x8C0000000（99 MiB）两机之间洞位不同，仓库地图不列。
- 高区可用总物理行 = 922 MiB + 5 GiB = 5.90 GiB。
- 当前 r83 UEFI 窗口：DRAM bank1 = 0x8C0000000 + 0x13FFFF000（到 0x9FFFFF000），owned_memory_size 0x13FE00000。
- 待采纳（outside）候选：0x880000000 + 0x39D00000（922 MiB；zmzmb 8+256 配置另有 reserved "0x880000000:0x4000"）。

## 结论
- r83 窗口已把高区 0x8C0000000 以上的 ~5 GiB 用满；要再加内存只能采纳 0x880000000 处 922 MiB（目标 5.9 GiB 量级）。
- 后续迭代可选：试着把整段 [0x880000000, 0x8C0000000) 都列进 outside（adoption 补丁逐页 load 探测，被拒页跳过并放弃该 run 剩余），看能否多吃 0x8B9D00000.. 的洞位。

## 本目录文件
- zoneinfo.txt / meminfo.txt / memory_blocks.txt / dt_reserved_memory.txt（实测原始输出）
- iomem_raw.txt（Permission denied 记录）