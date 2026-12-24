# adbtmp — 小米 13（fuxi）iOS 27.0.1 移植与从零重建手册

这是小米 13（`fuxi`，骁龙 8 Gen 2 / SM8550，8+256GB）在 **Mrioosts / ZMZMB 成熟线** 上的移植工作归档，目标配置为：

- slot a：Android（保持不动）
- slot b：iOS 27.0.1（`24A446`，`iPhone18,3` / `V57AP`，arm64e）
- 启动方式：电脑 fastboot 刷 `boot_b` 并切到 slot b；重启由用户长按电源完成

**这份 README 的目标：即使本机磁盘全部丢失，也能按步骤下载镜像、重新构建 boot.img、重新刷机并排障。**  
代码、工作流和文档在仓库 `adbtmp/`；10 个 boot 镜像在 GitHub Releases。私有密钥和 FairPlay 凭证不在仓库里，见第 4 节，需要单独备份。

---

## 0. 最快路径：先判断你要恢复什么

| 场景 | 需要的东西 | 看哪一节 |
| --- | --- | --- |
| 只想把手机恢复成 iOS 可用 | Release 里的 `boot_r89_gpufix.img` + fastboot | [第 2 节](#2-releases-镜像直接下载推荐) → [第 6 节](#6-刷机只动-boot_b) |
| 想改代码后重新构建 boot.img | `zyilov/fuxi-ci` + 3 个仓库 secret | [第 5 节](#5-从零用-github-actions-重新构建-bootimg) |
| 连 iOS 数据卷 / `unixnu` 分区也要重建 | 额外构建 `userdata-root-sparse.img`，并重新导入 FairPlay 凭证 | [第 4 节](#4-必须单独备份的私有材料) → [第 5.6 节](#56-可选的根镜像重建第一次安装或数据卷损坏时才做) → [第 6 节](#6-刷机只动-boot_b) |
| 想完全离线在本机编译 | macOS 26 + Xcode + 本地三个仓库 | [第 7 节](#7-本地离线构建可选) |

> 当前已知最好版本是 **r89**：能进入抖音推荐流并播放视频；但在直播页、退后台或上滑杀进程时仍可能触发 GPU 命令提交停摆。r91/r92 恢复 RenderTarget 注入后反而会卡在抖音启动页，不要作为日常镜像。

---

## 1. 设备与硬约束

| 项目 | 值 |
| --- | --- |
| 机型 | 小米 13 / `fuxi` / 8+256GB |
| 芯片 | 骁龙 8 Gen 2（SM8550） |
| 屏幕 | 1080×2400 |
| iOS 目标 | 27.0.1（`24A446`），`iPhone18,3`，`V57AP` |
| fastboot 序列号 | `a7ff83be`（以 `fastboot devices` 实际输出为准） |
| usbmux UDID | `366d83ef56341758878adc846d257a4ed99fab64` |
| boot 分区 | `boot_a` = Android，`boot_b` = iOS；分区上限 192 MiB |

必须遵守：

1. **不要刷 `boot_a`、不要擦 `userdata`、不要动 slot a 的 Android。** 常规更新只执行 `flash boot_b` + `set_active b`。
2. **不要自动重启/关机。** 刷完后长按电源键开机。
3. **8+256 设备的高位 DRAM 只有 5GiB**，不能套用 12GB 版内存布局；r85 起通过低地址 outside-DRAM 扩到约 5.8–5.9GiB，低区 2GiB 不能动。
4. **boot.img 实际大小约 188 MiB（197,144,576 字节）**，仍小于 192 MiB 分区上限。
5. 启动参数长度已接近 1000 字节上限，新开关优先改代码默认值，不要无限往 `args` 里加。
6. **不要提交**：`.ghpat`、平台种子、`a740_zap.mbn`、FairPlay 凭证、Apple 二进制、`.img`、固件、日志、截图、Apple 推送证书。
7. 排查应用卡死时先读日志/GPU 计数，不要反复让手机重启或用 DVT 反复启停 App。

---

## 2. Releases 镜像（直接下载，推荐）

发布页：<https://github.com/zyilov/UniXNU-fuxi/releases/tag/fuxi-adbtmp-r92>

下载前缀：`https://github.com/zyilov/UniXNU-fuxi/releases/download/fuxi-adbtmp-r92/<文件名>`

| 镜像 | 用途 | SHA-256 |
| --- | --- | --- |
| [boot_gfx3_persist_r61h.img](https://github.com/zyilov/UniXNU-fuxi/releases/download/fuxi-adbtmp-r92/boot_gfx3_persist_r61h.img) | r61h 高帧基线，约 100+ fps 的旧图形链路 | `e4e3340f2fe1f3cc680713d390f3eaa7f3e6310db837fdb3a06ca025181f8d37` |
| [boot_r83_mrio_fixed_window.img](https://github.com/zyilov/UniXNU-fuxi/releases/download/fuxi-adbtmp-r92/boot_r83_mrio_fixed_window.img) | 修复 8+256 内存窗口越界后首次进系统 | `242ec614afaebaeac6459ba529fb1c858717234205d1a30c90776a920ac66696` |
| [boot_r84_mrio_appleid.img](https://github.com/zyilov/UniXNU-fuxi/releases/download/fuxi-adbtmp-r92/boot_r84_mrio_appleid.img) | 补齐 Apple ID 运行时，App Store 链路可用 | `06d6ff7aeab51aede3785bffc3496808b67e2491ceb15161a2476e4f6fb0312f` |
| [boot_r85_mrio_outside.img](https://github.com/zyilov/UniXNU-fuxi/releases/download/fuxi-adbtmp-r92/boot_r85_mrio_outside.img) | 采纳低地址 ~922MiB outside-DRAM，总内存约 5.8–5.9GiB | `bc53721444607da1e21fda50348f67cdeff773ec607c5ea15a67d255e6628d00` |
| [boot_r87_stallfix.img](https://github.com/zyilov/UniXNU-fuxi/releases/download/fuxi-adbtmp-r92/boot_r87_stallfix.img) | 去 `kt_fixed_zones=120` + `vsync=120` 实验；未解卡死 | `3f3ddc3eeddf93be0b77601d5397ed70e11cd297cea10ea20d5ff896360c4a6a` |
| [boot_r88_gpudiag.img](https://github.com/zyilov/UniXNU-fuxi/releases/download/fuxi-adbtmp-r92/boot_r88_gpudiag.img) | `vsync=60` + `gpu-diag=5` 诊断版，抓到 GPU 冻结现场 | `fb5fc383a4f0db7c88a8a67f3c3f7bb52fadbcbb638d3f481d21a3557edc7dd4` |
| **[boot_r89_gpufix.img](https://github.com/zyilov/UniXNU-fuxi/releases/download/fuxi-adbtmp-r92/boot_r89_gpufix.img)** | **当前最优**：按 r61h 恢复 GPU 链路，能进抖音推荐流；直播页/退桌面仍可能停摆 | `6355f1fc9c83fe7f1e762ef3ac0f971dd1f24ce078fa1b73caadbdf33ae2ed38` |
| [boot_r90_vsync120.img](https://github.com/zyilov/UniXNU-fuxi/releases/download/fuxi-adbtmp-r92/boot_r90_vsync120.img) | 仅改 `vsync=120`；实测约 38.9 fps，更差 | `df84459e8dc74064ed7b6048acf57c24138555bc1ddf0540bfec9612d417f6bf` |
| [boot_r91_videofix.img](https://github.com/zyilov/UniXNU-fuxi/releases/download/fuxi-adbtmp-r92/boot_r91_videofix.img) | 恢复两处 RenderTarget 注入；抖音卡启动页 | `23ac5ef6bcd8d7ffeb8bf1349528af787906f03e6e61522803f24c4526efcbef` |
| [boot_r92_texbuf.img](https://github.com/zyilov/UniXNU-fuxi/releases/download/fuxi-adbtmp-r92/boot_r92_texbuf.img) | 只保留 `textureOnBuffer` 注入；抖音仍卡启动页 | `13f2669cc33c5a0683d24baf1486209e1275edc75bd4a154bf4a524469e80442` |

除 r61h 为 197,144,598 字节外，其余均为 197,144,576 字节。

PowerShell 下载并校验 r89：

```powershell
$dir = "$env:USERPROFILE\Downloads\fuxi-boot"
New-Item -ItemType Directory -Force $dir | Out-Null
$url = 'https://github.com/zyilov/UniXNU-fuxi/releases/download/fuxi-adbtmp-r92/boot_r89_gpufix.img'
Invoke-WebRequest -Uri $url -OutFile "$dir\boot_r89_gpufix.img"
Get-FileHash "$dir\boot_r89_gpufix.img" -Algorithm SHA256
# 期望：6355F1FC9C83FE7F1E762EF3AC0F971DD1F24CE078FA1B73CAADBDF33AE2ED38
```

---

## 3. 用过的相关仓库

### 3.1 主仓库

| 仓库 | 关系 | 用途 / 备注 |
| --- | --- | --- |
| [zyilov/UniXNU-fuxi](https://github.com/zyilov/UniXNU-fuxi) | 本仓库，fork 自 `Kerfand/UniXNU-fuxi` | 归档 `adbtmp/` 文档/脚本/工作流；Releases 放 boot 镜像。r92 工作流固定到提交 `9717b407e75364bfce15680cf3d98bb3b58d58ce` |
| [Kerfand/UniXNU-fuxi](https://github.com/Kerfand/UniXNU-fuxi) | 本仓库的直接 fork 父仓库 | Kerfand 设备仓库，提供上游设备配置、补丁和移植文档 |
| [Mrioosts/UniXNU-fuxi](https://github.com/Mrioosts/UniXNU-fuxi) | Mrioosts 设备仓库 | Mrioosts / ZMZMB 成熟线基础；工作流里的 8+256 内存补丁、GPU addon 和成熟线打包步骤来源于这条线 |
| [zyilov/UniXNU](https://github.com/zyilov/UniXNU) | fork 自 `Mrioosts/UniXNU` | 构建框架，工作流固定提交 `bcb5d24b3b83e7d86a6e6a4cdd66747079ea0905` |
| [Mrioosts/UniXNU](https://github.com/Mrioosts/UniXNU) | `UniXNU/UniXNU` 的 fork | Mrioosts 构建框架上游 |
| [UniXNU/UniXNU](https://github.com/UniXNU/UniXNU) | 最上游 | UniXNU 主框架 |
| [Mrioosts/uefi-fuxi](https://github.com/Mrioosts/uefi-fuxi) | UEFI 固件仓库 | 8+256 高区 DRAM 窗口补丁的修改目标；r92 工作流按默认分支拉取（编写时 `main` = `c69d1d7d50a15fe1ec2f1f778489a1717510797a`） |
| [zyilov/fuxi-ci](https://github.com/zyilov/fuxi-ci) | CI 工作流仓库（不是 fork） | 存放 `.github/workflows/package-zmzmb-mature.yml` 和 Actions secrets；分支 `main`、`zmzmb-6229`、`zmzmb-diag-serial`、`zmzmb-mature`、`zmzmb-v77`。另发布 `fp-engines-arm64-v8a` |

> `Mrioosts/fuxi-ci` 不存在（GitHub API 404），不要照抄成有效仓库。

### 3.2 GPU / 外设 / 底层组件

| 仓库 | 用途 | 版本 / 分支 |
| --- | --- | --- |
| [Kerfand/NativeMetal](https://github.com/Kerfand/NativeMetal) | GPU 驱动（Adreno 740 / Turnip Darwin / metal2vulkan / AirNir） | `fuxi-ios27` 分支 |
| [UniXNU/NativeMetal](https://github.com/UniXNU/NativeMetal) | NativeMetal 上游 | — |
| [UniXNU/UniXNU-sm8550-common](https://github.com/UniXNU/UniXNU-sm8550-common) | SM8550 共享 SoC 支持 | `mrio_feeds.toml` 锁 `2dc650ca76ae38715cd0712e60a44b14fe251745`；上游仓库快照 feeds 里也出现过 `507be685956d29a7e0f256f44547b732618c5375` |
| [qusno1/ShengUfs](https://github.com/qusno1/ShengUfs) | 独立 `unixnu` 根分区 UFS 驱动（保留 Android `userdata` 不动） | `3475e76e3342ad6a5197347cebfb1f80e821534c` |
| [ljhhkx529/QcomXnuUsbDebug](https://github.com/ljhhkx529/QcomXnuUsbDebug) | USB CDC-ACM 串口调试（`usb_debug=true` 时启用） | `de6d7548cf85f7c4f10eee3d6936790eb30bf97d` |
| [OddlyLabs/FuxiFtsTouch](https://github.com/OddlyLabs/FuxiFtsTouch) | 小米 13 的 STMicro FTM5 SPI 触摸协议 | `a923703792a94196cefaf49293c162a4919e202a` |
| [UniXNU/ShengHidInput](https://github.com/UniXNU/ShengHidInput) | IOHID 多指触摸 / iOS 27 边缘手势桥 | `114061452959a547aaa08f9ca5aa54033394ca2f` |
| [UniXNU/QcomDwc3](https://github.com/UniXNU/QcomDwc3) | SM8550 DWC3 USB 控制器（AppleUSBXDCI 底层） | `f5edd26d8c539a4faff2c6de151ba4a3c8796bde` |

### 3.3 文档/对照参考（非构建依赖）

- [yigezhong011-ops/ios-fuxi](https://github.com/yigezhong011-ops/ios-fuxi)
- [akshaynexus/OneiOS](https://github.com/akshaynexus/OneiOS)
- `adbtmp/docs/fuxi-readme.md` 里链接的 UniXNU 官方文档：<https://unixnu.com/zh/>

---

## 4. 必须单独备份的私有材料

> GitHub 只保存了可公开的代码和工作流；下面这些不会进公开仓库，**请现在复制到密码管理器 / 私有加密盘 / 私有仓库**。本机全删后，如果没有这些，最多只能重新编译出“能开机”的镜像，App Store / FairPlay 或设备唯一身份可能无法恢复。

| 材料 | 是什么 | 丢了怎么办 |
| --- | --- | --- |
| `.ghpat` | GitHub Personal Access Token（repo / workflow 权限） | 重新在 GitHub 生成即可；不要提交 |
| `UNIXNU_UNIQUE_CHIP_ID` | 8–16 位十六进制平台种子，会烧进镜像，绑定设备 | 优先从 `zyilov/fuxi-ci` → Settings → Secrets 读取后备份；丢失后换新种子会改变镜像设备身份 |
| `FUXI_A740_ZAP_MBN_B64` | 小米量产签名 `a740_zap.mbn`（12,088 字节）的 base64 | 从小米 13 官方固件重新提取（见 4.1） |
| `fuxi_fairplay_credential.bin` | 16 字节 FairPlay 凭证，导入到设备 `/private/var/db/fuxi-fairplay` | **仓库无法重新生成**；必须提前私密备份。只要手机里的凭证还在，也可以从手机侧备份 |
| `fp-engines-arm64-v8a.zip` | Apple Music arm64-v8a 的 `libCoreFP.so` / `libstoreapi.so` 集合 | 目前仍可从 [zyilov/fuxi-ci Release](https://github.com/zyilov/fuxi-ci/releases/tag/fp-engines-arm64-v8a) 下载；建议顺手备份 |
| iOS 27.0.1 `24A446` IPSW / trust 缓存 | CI 用 `unixnu ipsw fetch` 从 Apple 拉取 | 正常可重新拉取；若 Apple 下架或网络受限，提前备份 IPSW |

### 4.1 重新生成 `a740_zap.mbn`（只有丢失时才需要）

从小米 13 官方线刷包解出 `vendor.img`，取 `/vendor/firmware_mnt/image/` 下：

```text
a740_zap.mdt
a740_zap.b00
a740_zap.b01
a740_zap.b02
```

按 `.mdt` → `.b00` → `.b01` → `.b02` 顺序拼接，长度必须是 **12,088 字节**，SHA-256 必须是：

```text
4d6dc27cd353e5833e18c7566e0d7f8d91e2357eb99dac1ff4915d7a581ed587
```

PowerShell 按顺序用流拼接、校验并生成 secret 用 base64：

```powershell
$src = 'D:\firmware\vendor\firmware_mnt\image'
$out = "$env:USERPROFILE\Desktop\a740_zap.mbn"
$fs = [IO.File]::Create($out)
foreach ($n in 'a740_zap.mdt','a740_zap.b00','a740_zap.b01','a740_zap.b02') {
  $b = [IO.File]::ReadAllBytes((Join-Path $src $n))
  $fs.Write($b, 0, $b.Length)
}
$fs.Close()
(Get-Item $out).Length
(Get-FileHash $out -Algorithm SHA256).Hash.ToLower()
[Convert]::ToBase64String([IO.File]::ReadAllBytes($out)) | Set-Content "$out.b64" -Encoding ascii
```

### 4.2 备份 FairPlay 凭证

凭证文件很小，建议把二进制或其 base64 存进密码管理器；**不要把内容贴进 README 或提交 Git**。

```powershell
# 仅在你确认文件存在时执行；输出请存到私密位置，不要发出来
[Convert]::ToBase64String([IO.File]::ReadAllBytes('D:\ai\deepseek\adbtmp\device_diag\fuxi_fairplay_credential.bin'))
```

---

## 5. 从零用 GitHub Actions 重新构建 boot.img

这是最省事的重建方式：不需要本机有 macOS，GitHub 的 `macos-26` runner 会完成 Xcode/arm64e 编译、UEFI、payload 和 `boot.img` 打包。

### 5.1 准备

- GitHub 账号能访问 `zyilov` 名下的仓库（或把工作流里的 `repository: zyilov/...` 改成你的账号）。
- 本机安装：
  - Git
  - GitHub CLI `gh`（可选，但下面命令用它最方便）
  - Python 3（只用于生成 base64、运行诊断脚本）
- fastboot：Android platform-tools 里的 `fastboot.exe`（本机原路径 `D:\ai\deepseek\adbtmp\pt\fastboot.exe`，删了就用 platform-tools）。

登录并确认：

```powershell
gh auth login
gh auth status
```

### 5.2 恢复工作流文件

把本仓库的归档工作流复制到 `fuxi-ci` 仓库：

```powershell
cd $env:USERPROFILE\Desktop
git clone https://github.com/zyilov/UniXNU-fuxi.git
git clone https://github.com/zyilov/fuxi-ci.git
cd fuxi-ci
New-Item -ItemType Directory -Force .github\workflows | Out-Null
Copy-Item ..\UniXNU-fuxi\adbtmp\ci\runs\mrio_mature_package_r92.yml `
  .github\workflows\package-zmzmb-mature.yml -Force
git add .github\workflows/package-zmzmb-mature.yml
git commit -m "build(ci): restore fuxi r92 mature workflow"
git push origin main
```

说明：

- r89 的配方在 `adbtmp/ci/runs/mrio_mature_package_r89.yml`；r92 是最新一份完整工作流（含 `r92 keep high-FPS kits + r61h newTexture + keep textureOnBuffer fix` 步骤），做新实验时复制 r92 再改。
- `git push` 如果因网络被 reset，可以改用 GitHub 网页上传 `.github/workflows/package-zmzmb-mature.yml`，或使用 GitHub API 更新文件。
- 工作流固定了 `zyilov/UniXNU-fuxi@9717b407...` 和 `zyilov/UniXNU@bcb5d24b...`；`Mrioosts/uefi-fuxi` 未固定 ref，理论上会跟上游 `main` 漂移，需要完全复现时把该处 `ref:` 改成当时的 `c69d1d7d...`。

### 5.3 配置 secrets（`zyilov/fuxi-ci`）

在 `zyilov/fuxi-ci` → Settings → Secrets and variables → Actions 新建：

| Secret | 必填 | 说明 |
| --- | --- | --- |
| `UNIXNU_UNIQUE_CHIP_ID` | 是 | 8–16 位十六进制设备种子；恢复你原来的值 |
| `FUXI_A740_ZAP_MBN_B64` | 是 | 4.1 生成的 `a740_zap.mbn.b64` 内容（单行 base64） |
| `FUXI_FP_ENGINES_URL` | 否 | 可填 `https://github.com/zyilov/fuxi-ci/releases/download/fp-engines-arm64-v8a/fp-engines-arm64-v8a.zip`；也可在 dispatch 时用 `fp_engines_url` 传入 |

命令行设置：

```powershell
gh secret set UNIXNU_UNIQUE_CHIP_ID -R zyilov/fuxi-ci
# 交互式粘贴 8–16 位十六进制种子

gh secret set FUXI_A740_ZAP_MBN_B64 -R zyilov/fuxi-ci < "$env:USERPROFILE\Desktop\a740_zap.mbn.b64"

gh secret set FUXI_FP_ENGINES_URL -R zyilov/fuxi-ci `
  -b "https://github.com/zyilov/fuxi-ci/releases/download/fp-engines-arm64-v8a/fp-engines-arm64-v8a.zip"

gh secret list -R zyilov/fuxi-ci
```

### 5.4 启动构建

普通 boot 镜像（`root_image=false`）：

```powershell
gh workflow run package-zmzmb-mature.yml -R zyilov/fuxi-ci --ref main `
  -f os=ios-27.0.1-24A446-v57ap `
  -f root_image=false `
  -f root_image_only=false `
  -f usb_debug=false `
  -f fp_engines_url=https://github.com/zyilov/fuxi-ci/releases/download/fp-engines-arm64-v8a/fp-engines-arm64-v8a.zip
```

参数说明：

- `os`：固定 `ios-27.0.1-24A446-v57ap`。
- `root_image=false`、`root_image_only=false`：只编 boot/payload/kernel/data seed。
- `usb_debug=false`：原生 Apple USB Device 模式（`usb=1`，Finder/爱思助手可连）；需要串口内核日志时改 `true`。
- `absinthe_relay` 默认留空，走设备端 `fuxi-sapd` + `FUXI_FP_ENGINES_URL`。
- `fp_engines_url` 可以省略，此时读取 secret `FUXI_FP_ENGINES_URL`。

查看运行：

```powershell
gh run list -R zyilov/fuxi-ci --workflow package-zmzmb-mature.yml -L 5
gh run watch <run-id> -R zyilov/fuxi-ci --exit-status
```

也可以在网页打开 `https://github.com/zyilov/fuxi-ci/actions`。r92 参考 run id：`51558546395`；r89：`51518132065`。

### 5.5 下载并取出 boot.img

```powershell
New-Item -ItemType Directory -Force "$env:USERPROFILE\Desktop\r94" | Out-Null
gh run download <run-id> -R zyilov/fuxi-ci `
  -n images-ios-27.0.1-24A446-v57ap `
  -D "$env:USERPROFILE\Desktop\r94"

Get-ChildItem "$env:USERPROFILE\Desktop\r94" -Recurse -Filter boot.img |
  Select-Object FullName, Length
```

Artifact 里通常还会包含 `payload.img`、`kernel.macho`、`kernel.json`、`kernel.map.json`、`fuxi-data.dbr`、`gpuaddon.json`、`package.manifest.json`。把 `boot.img` 改名为 `boot_r94_xxx.img`，记录 `Get-FileHash -Algorithm SHA256`，确认大小小于 192 MiB（约 197,144,576 字节）。

### 5.6 可选的根镜像重建（第一次安装或数据卷损坏时才做）

只有当手机上的独立 `unixnu` 分区不存在、或你要清空 iOS 数据重装时，才运行 `root_image=true`：

```powershell
gh workflow run package-zmzmb-mature.yml -R zyilov/fuxi-ci --ref main `
  -f os=ios-27.0.1-24A446-v57ap `
  -f root_image=true `
  -f root_image_only=false `
  -f usb_debug=false `
  -f fp_engines_url=https://github.com/zyilov/fuxi-ci/releases/download/fp-engines-arm64-v8a/fp-engines-arm64-v8a.zip

gh run download <run-id> -R zyilov/fuxi-ci `
  -n userdata-ios-27.0.1-24A446-v57ap `
  -D "$env:USERPROFILE\Desktop\r94-root"
```

刷入 `unixnu` 分区（**会清空该分区里的 iOS 数据，不影响 Android `userdata`**）：

```powershell
fastboot -s a7ff83be flash unixnu .\userdata-root-sparse.img
```

刷完后仍需按第 6 节刷 `boot_b` 并重新导入 FairPlay 凭证。

---

## 6. 刷机（只动 boot_b）

### 6.1 常规更新（保留 iOS 数据）

手机进入 fastboot，连接电脑后：

```powershell
$fb = 'D:\ai\deepseek\adbtmp\pt\fastboot.exe'   # 或 platform-tools\fastboot.exe
$img = "$env:USERPROFILE\Downloads\fuxi-boot\boot_r89_gpufix.img"

& $fb devices
& $fb -s a7ff83be getvar current-slot
& $fb -s a7ff83be flash boot_b $img
& $fb -s a7ff83be set_active b
```

补充：

- 如果 `fastboot devices` 显示的序列号不是 `a7ff83be`，把命令里的 `-s a7ff83be` 去掉（只连一台手机时）或换成实际序列号。
- 如果当前已经是 slot b，仍可只执行 `flash boot_b`；`set_active b` 是确保下次从 iOS 启动。
- **不要执行 `fastboot reboot`**。按用户要求，刷完后长按电源键开机。
- 刷完若想回 Android：进入 fastboot 后执行 `fastboot -s a7ff83be set_active a`，不要擦除或重刷 `boot_a`。
- 第一次从 Android 切到 iOS，如果 slot b 的 boot 还是旧的，先完成 `flash boot_b` 再 `set_active b`。

### 6.2 重新导入 FairPlay 凭证

只有在清了 iOS 数据/重建 `unixnu` 分区后需要。先让 iOS 启动并保持解锁、连接 USB，然后：

```powershell
# 安装 pymobiledevice3（只需一次）
python -m pip install -U pymobiledevice3

# 查看 UDID
python -m pymobiledevice3 usbmux list

# 把电脑 16969 端口转发到设备内部 6969（fuxi 内部 HTTP 服务）
python -m pymobiledevice3 usbmux forward 16969 6969 `
  --udid 366d83ef56341758878adc846d257a4ed99fab64
```

另开一个终端：

```powershell
$cred = 'D:\private\fuxi_fairplay_credential.bin'   # 你的私密备份路径
curl.exe -X POST --data-binary "@$cred" `
  "http://127.0.0.1:16969/v1/fairplay/import?selector=3d8200b3:00000002"
curl.exe "http://127.0.0.1:16969/v1/fairplay/status"
```

确认 `/v1/fairplay/status` 返回已加载；然后打开 App Store 验证登录/下载。若需要重新扫描设备上的凭证文件：

```powershell
curl.exe -X POST "http://127.0.0.1:16969/v1/fairplay/scan"
```

---

## 7. 本地离线构建（可选）

> 官方推荐 CI，因为 iOS 27 arm64e 依赖 Xcode Clang、`ld64`、iPhoneOS SDK、macOS `aea`/`hdiutil`。只有长期离线或需要反复调试时才在本机做。详细说明见 [`docs/fuxi-readme.md`](docs/fuxi-readme.md)。

### 7.1 macOS 主机工具

```bash
brew install dtc llvm lld cmake mtools openssl@3 blacktop/tap/ipsw
```

Ubuntu/WSL2 只能做静态检查、UEFI、payload/打包，不能替代 macOS 的 arm64e 内核 + APFS Data seed 构建：

```bash
sudo apt update
sudo apt install -y git python3 make build-essential uuid-dev \
  clang-18 lld-18 llvm-18 device-tree-compiler mtools
```

### 7.2 克隆并固定版本

```bash
mkdir -p ~/unixnu && cd ~/unixnu
git clone --recurse-submodules https://github.com/zyilov/UniXNU.git
git clone --recurse-submodules https://github.com/zyilov/UniXNU-fuxi.git
git clone --recurse-submodules https://github.com/Mrioosts/uefi-fuxi.git

cd UniXNU && git checkout bcb5d24b3b83e7d86a6e6a4cdd66747079ea0905 && cd ..
cd UniXNU-fuxi && git checkout 9717b407e75364bfce15680cf3d98bb3b58d58ce && cd ..
# uefi-fuxi 可按需固定：cd uefi-fuxi && git checkout c69d1d7d50a15fe1ec2f1f778489a1717510797a && cd ..
```

### 7.3 配置与检查

```bash
cd ~/unixnu/UniXNU
ln -s ../../../UniXNU-fuxi/os-profiles/ios-27.0.1-24A446-v57ap \
  profiles/os/ios-27.0.1-24A446-v57ap
./unixnu defconfig fuxi_defconfig -D ../UniXNU-fuxi
./unixnu fetch -D ../UniXNU-fuxi
../UniXNU-fuxi/scripts/package.sh --os ios-27.0.1-24A446-v57ap --check --no-deps
```

### 7.4 生成 Data seed 与打包

```bash
cd ~/unixnu/UniXNU-fuxi

static=$(python3 ../UniXNU/unixnu ipsw fetch --os ios-27.0.1-24A446-v57ap -D . StaticTrustCache | tail -n 1)
systemos=$(python3 ../UniXNU/unixnu ipsw fetch --os ios-27.0.1-24A446-v57ap -D . "Cryptex1,SystemTrustCache" | tail -n 1)
python3 ../UniXNU/scripts/bundle-ipsw-trust.py /tmp/apple-trust.bundle "$static" "$systemos"

python3 scripts/prepare-fuxi-data-seed.py \
  --os ios-27.0.1-24A446-v57ap \
  --output /tmp/fuxi-data.dbr \
  --gib 119 \
  --reuse \
  --skip-setup \
  --update-defconfig configs/fuxi_defconfig

UNIXNU_UNIQUE_CHIP_ID=12345678 scripts/package.sh \
  --os ios-27.0.1-24A446-v57ap \
  --uefi ../uefi-fuxi \
  --edk2 ../uefi-fuxi/Mu_Basecore \
  --trust-cache /tmp/apple-trust.bundle \
  --data-ramdisk /tmp/fuxi-data.dbr
```

> 这里 `UNIXNU_UNIQUE_CHIP_ID=12345678` 只是官方示例；实际请使用你自己的种子并保持一致。

产物：`../UniXNU/out/fuxi/ios-27.0.1-24A446-v57ap/fuxi/boot/boot.img`。

**注意**：本机手工构建不会自动带上 CI 里的 r92 GPU 补丁、FairPlay SAPD、AppleID 运行时、8+256 内存补丁；需要把 `adbtmp/ci/runs/mrio_mature_package_r92.yml` 中对应步骤应用到本地仓库，或直接用 CI 构建。普通验证可以使用官方的 `fastboot boot boot.img` 临时启动到内存，不写分区。

---

## 8. 已得出的排障结论（避免重复踩坑）

1. **内存**：8+256GB 高位 DRAM 只有 5GiB，误用 12GB 版布局会在 `0xA00000000` 越界导致启动失败。r85 采纳低地址约 922MiB outside-DRAM 后总内存约 5.8–5.9GiB；低区 2GiB 暂不能动。
2. **GPU 冻结不是抖音崩溃**：r89 日志 `video_diag.log` 在 `16:31:44` 记录 `q=6229 fb=2086 irq=4753 to=14 gq=1045`；回到桌面后 `q/flips` 每 5 秒仍 +300（重复最后一帧），但 `irq=4903`、`gq=1068`、`busy=0%`、`err=0`，无 GPU reset、无 Aweme 崩溃报告。结论是 **GPU 命令提交/中断回执停摆，驱动没有复位恢复**。
3. **RenderTarget 注入是 r91/r92 回退的原因**：`newTextureWithDescriptor` 与 `textureOnBuffer` 两处 `MTLTextureUsageRenderTarget` 注入都会让抖音在启动页就触发 GPU 提交停摆；r89 两处都去掉才能进推荐流。
4. **`vsync=120` 不是真 120Hz**：它只是 `NativeLegacyDisplay.cpp` 的软件合成 tick，单独改成 120 反而降到约 38.9fps；真 120Hz 需要改 DPU/DSI 时序或面板刷新模式。
5. **60fps 上限 / 低帧率**：当前 r89 仍在约 60fps 以下；旧 r61h 可到 100+ fps，但那是旧图形链路，不代表 r89 的完整功能。若继续调 GPU，优先保留 r61h 的 kits 配置，不要重新引入 `-Oz` 和 RenderTarget 注入。

### 版本状态矩阵

| 版本 | 主要改动 | 结果 |
| --- | --- | --- |
| r61h | 旧高帧图形链路 | 100+ fps，功能不完整 |
| r83 | 8+256 固定窗口修复 | 首次稳定进系统 |
| r84 | Apple ID 运行时 | App Store 链路可用 |
| r85 | outside-DRAM 约 922MiB | 总内存约 5.8–5.9GiB |
| r87 | 去 `kt_fixed_zones=120`、`vsync=120` | 未解决卡死 |
| r88 | `vsync=60` + `gpu-diag=5` | 抓到 GPU 冻结现场 |
| **r89** | **r61h GPU 链路 + 8+256 内存 + AppleID/FairPlay** | **当前最好；可进抖音推荐流，但直播页/退桌面可能停摆** |
| r90 | 仅 `vsync=120` | 约 38.9fps，已回退 |
| r91 | 恢复两处 RenderTarget 注入 | 抖音卡启动页 |
| r92 | 只保留 `textureOnBuffer` 注入 | 抖音仍卡启动页 |
| r93 | 保留上游 `-Oz`、去掉 RenderTarget 注入 | 工作流已保留，未刷机验证，用户已取消运行 |

---

## 9. 归档目录与未归档内容

```text
adbtmp/
├── README.md                 # 本文件
├── docs/                     # 移植总览、交接文档、内存摘要、r61h 报告
├── source/                   # board.toml、GPU kits 脚本、DarwinBoot/打包脚本
├── ci/
│   ├── runs/                 # r79–r93 工作流、make_*/dispatch_*/download_* 脚本、run id
│   ├── mrio_repo/            # GPU addon、FairPlay/AppleID/SAPD 源码与打包脚本副本
│   ├── refs/                 # r88/r89 diff 参考
│   └── mrio_fuxi_src/        # 电池、ADSP、SourceStorage 探针与补丁片段
├── scripts/                  # 本地诊断/分析辅助脚本（已剔除引用 .ghpat 的探测脚本）
├── zmzmb/                    # 触摸/按键/基带 overlay、genpatch.py、数据种子脚本
├── memlayout/                # 内存布局分析
└── uefi/                     # UEFI 内存表等文本
```

**没有进仓库的内容**（体积大或含私密信息）：

- `macos_vm/`（约 45GB）、`toywl/`（约 36GB）、`zmzmb/` 下的大镜像、`device_diag/` 的大日志和截图
- `.ghpat`、`fuxi_fairplay_credential.bin`、FairPlay/APNs 证书
- 所有 `.img` 启动镜像（改放 GitHub Releases）

如果以后还要再做一轮：从 `r89` 或 `r92` 工作流复制出 `mrio_mature_package_rXX.yml`，只改一个变量，dispatch 后下载 artifact，刷 `boot_b`，先看日志再决定是否继续。不要反复重启手机来“碰运气”。