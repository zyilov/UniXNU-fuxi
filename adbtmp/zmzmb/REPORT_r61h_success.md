# fuxi UniXNU iOS 27.0.1 启动成功报告（r61h）

时间：2026-12-19 15:05（Asia/Shanghai）
基线构建：ZMZMB/fuxi-ios27-ci `v77-wifi` @ `593588da5c`（run 50445172991，r61f 产物）
本地测试镜像：`D:\ai\deepseek\adbtmp\zmzmb\r61h\boot_gfx2.img`（197144598 B）
串口日志：`D:\ai\deepseek\adbtmp\zmzmb\r61h\serial_r61h_ok_1456.log`（14028 行，~3 分钟）/ `serial_long.log`（持续运行 >6 分钟，9800+ 行）
待推送补丁：`D:\ai\deepseek\adbtmp\zmzmb\r61h\fix_r62.patch`（针对 `.github/workflows/package-v74.yml`）

## 结果

`fastboot boot boot_gfx2.img` 后系统完整进入 iOS 用户态并稳定运行：

- 用户确认：**锁屏/桌面已显示，触摸有响应**。
- 串口 FXLOG 到 368 s 仍正常，`sheng-exc`/`rebooting due`/`vfs_unmountall`/`panic` 均 0。
- display：`display: stage=10 meta=0 init=1 surf=0/1 dt=1 probe=1 start=1 scale=0`
  `video: rc=0 base=b8000000 disp=1 row=4320 1080x2400 depth=32 gop=b8000000/10368000 (1080x2400)`
  `gpu: stage=0x97 metal=5 done=1 addon=3/0x2 zap=9(0,0,0,0)`（与 r57 成功态一致）
- 触摸：`[fuxi-touch] contact ... hid=121/135/...` 16 条；`[fuxi-hid] digitizer usage pair (0x0d,4) published on AppleUserHIDEventService`。
- Wi-Fi 112 行（wcn7850）、backlight 27 行、FUXI_MODEM/COACHZ/IPA/QRTR 大量日志、SpringBoard[30] 存活（fp=78MB thr=35）。
- 关键证据行号（`serial_r61h_ok_1456.log`）：L329-330 `fuxi launch policy: 22 ...`；L235 `[fuxi-touch] stage 4/4 ... ready`；L5680/L6367 digitizer；L5685-5688 与 L9361-9364 display/gpu diag；L10383+ 触摸 contact；L4810/L5704/L7129 SpringBoard 存活；无 `sheng-exc`。

## 三个根因（均在本地镜像中修复并实测）

### 1) ROUND60 布局破坏 XNU fileset 的 prelink-data 映射（r60/r61f 早期 panic 的根因）

- XNU `osfmk/arm64/arm_vm_init.c` fileset 分支：`segKCDATAB=getsegdata(kc_mh,"__DATA")`、`segPRELINKDATAB=getsegdata(&_mh_execute_header,"__PRELINK_DATA")`，`segSizePRELINKDATA = segSizeKCDATA - (segPRELINKDATAB - segKCDATAB)`，映射 `[segPRELINKDATAB, segPRELINKDATAB+segSizePRELINKDATA)`。
- ROUND60 把容器 `__DATA` 交给 native 数据（0xc734000）、把 collection 余量改名 `__DATA_DIRTY`（0xb71c000）；入口 `__PRELINK_DATA` 又在 0xc910000 → `segSizePRELINKDATA=0`，kext RW 数据整段未映射。
- 故障：pc `0xad5d78c`（XNU 查 original corecrypto kmod_info 的记录扫描，读 corecrypto `__DATA` 首条记录）far `0xb9bdd38`，L3 translation fault。
- 修复（ROUND62）：容器 `__DATA` 保留给 collection 数据（0xb71c000..0xb9c4000），native 数据改名 `__DATA_NATIVE`（0xc734000），入口 `__PRELINK_DATA` = 0xb71c000（`reserve('__PRELINK_DATA', _coll['va'])`）。
- 本地镜像对 boot.img 内嵌内核：容器 `__DATA`(cmd@0x3d0)→`__DATA_NATIVE`、`__DATA_DIRTY`(cmd@0xdf0)→`__DATA`、入口 `__PRELINK_DATA`(cmd@0x1812d0) vmaddr→`0xfffffff00b71c000`（节 addr 同步）。

### 2) cmdline 缺 `offline-mobile-graphics-load=1`（SpringBoard 崩溃循环 / 无显示的直接原因）

- `offline-component-load-probes.patch`（UniXNU patches/xnu-12377）：`native_mobile_graphics_load_probe()` 先 `PE_parse_boot_argn("offline-mobile-graphics-load", ...)`，无该参数直接 return → 不调用 `OSKextLoadKextWithIdentifier("com.apple.iokit.IOMobileGraphicsFamily")`、也不调用 `native_legacy_display_probe()`。
- Round61 baseband 补丁为腾预算把 `offline-mobile-graphics-load=1` 放进 `drop_params`；结果 r61g 的 `fuxi-display-diag` 全 0（stage=0、gop=0/0、zap=0），backboardd `reevaluateDisplayLink: wants:NO devices:NO` → SpringBoard 连续 `brk #0 @0x1af89663c`（dyld shared cache）→ launchd `rebooting due to critical process crashes: SpringBoard` → device recovery → 关机时 `vnode_rele_ext` panic。
- 修复：恢复该参数，同时从 `bb_params` 去掉 `fuxi-ipa-txstatus=0`，最终 cmdline 999/1000 B（模拟 CI 两步后 `has gfx: True, has txstatus: False, removed: []`）。

### 3) 本地改 cmdline 必须同步 FAT 目录项大小

- `unixnu.toml` 在 payload FAT32 卷内（boot.img 0x79d9000，目录项 0x3bf8a0，first cluster 0xec37，size 2660）；+22 B 后需把 size 改 2682（0xa7a）。CI 里由 `./unixnu payload` + `bootimg` 重新生成，自动正确。
- 不同步时 loader 读到截断的 TOML → 红字 `config error: unixnu.toml line 32: unterminated string`，内核不启动。

## 交付物 / 如何复现成功镜像

1. 直接使用本地镜像：`D:\ai\deepseek\adbtmp\zmzmb\r61h\boot_gfx2.img`（仅 RAM 启动，不写 flash）：
   `fastboot -s a7ff83be boot boot_gfx2.img`；启动前用 `read9.py` 类脚本等 COM7 采串口。
2. CI 修复（token 只读，需 ZMZMB 推送）：应用 `fix_r62.patch` 到 `v77-wifi` 的 `.github/workflows/package-v74.yml`（`git apply`），重新触发 package-v74，即可产出含修复的 artifacts。改动三处：
   - `bb_params` 删除 `'fuxi-ipa-txstatus=0',`
   - `drop_params` 删除 `'offline-mobile-graphics-load=1',`
   - layout 补丁块的 ROUND60 段替换为 ROUND62 段（`__DATA`=collection、`__DATA_NATIVE`=native、`reserve('__PRELINK_DATA', _coll['va'])`）。

## 遗留/后续观察项

- `fuxi launch policy failed: 22`（EINVAL）：BootWatchdogPolicy 自写 `struct stat64` 布局与内核不一致，`disable-watchdogd=1` 未生效；系统仍稳定运行未因 watchdog 重启。后续可修 stat64 或放宽校验。
- `disable-watchdogd=1` 仍被 drop（预算所限：999/1000 B）；如要恢复需再腾 20 B。
- backboardd 有 `Unsupported image function XRGB` 日志若干，暂未见显示异常。
- 基带数据/Wi-Fi 关联状态、长时间稳定性仍待继续验证（本次为 RAM 启动，重启回 Android）。
