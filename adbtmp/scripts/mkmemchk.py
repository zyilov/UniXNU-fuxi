sh = """#!/system/bin/sh
D=/data/local/tmp/fuxi
OUT=$D/memchk.log
{
  echo "=== id"; id
  echo "=== cmdline"; cat /proc/cmdline
  echo "=== meminfo"; head -5 /proc/meminfo
  echo "=== /proc/iomem"; cat /proc/iomem
  echo "=== dt base"; ls -l /proc/device-tree 2>&1 | head; ls -l /sys/firmware/devicetree/base/memory 2>&1
  echo "=== memory reg raw"; od -A x -t x1 /sys/firmware/devicetree/base/memory/reg 2>&1 || od -A x -t x1 /proc/device-tree/memory/reg 2>&1
  echo "=== memory nodes"; for d in /sys/firmware/devicetree/base/memory*; do echo "NODE $d"; od -A x -t x1 $d/reg 2>&1; done
  echo "=== ddr props"; for f in /sys/firmware/devicetree/base/memory/*; do echo "PROP $f"; od -A x -t x1 $f 2>&1 | head -5; done
} > $OUT 2>&1
echo DONE > $D/memchk.DONE
"""
open(r"D:\ai\deepseek\adbtmp\memchk.sh","w",newline="\n").write(sh)
print("written", len(sh))
