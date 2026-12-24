import pathlib, ast
runs = pathlib.Path(r'D:\ai\deepseek\adbtmp\kerfand_ci\runs')
src = (runs / 'mrio_mature_package_r87.yml').read_text(encoding='utf-8')
start_marker = '      - name: r87 fps + disable fuxi-stall-diag kernel args\n'
end_marker = '      - name: package\n'
i = src.index(start_marker)
j = src.index(end_marker, i)

script = r'''import pathlib, tomllib
p = pathlib.Path('board.toml')
text = p.read_text()
old_kt = '  "kt_fixed_zones=120",\n'
old_v = '  "vsync=60",\n'
if old_kt not in text:
    raise SystemExit('Expected kt_fixed_zones=120 in board.toml kernel_args')
if old_v not in text:
    raise SystemExit('Expected vsync=60 in board.toml kernel_args')
text = text.replace(old_kt, '', 1)
text = text.replace(old_v, '  "vsync=60",\n  "stall-diag=0",\n  "gpu-diag=5",\n', 1)
p.write_text(text)
board = tomllib.loads(text)
cmdline = ' '.join(board['payload']['kernel_args'])
print(f'r88 kernel_args={len(cmdline)}/1000 B')
print(cmdline)
if len(cmdline) >= 1000:
    raise SystemExit(f'kernel_args too long: {len(cmdline)} >= 1000')
for arg in ('vsync=60', 'stall-diag=0', 'gpu-diag=5'):
    assert arg in cmdline, arg
assert 'vsync=120' not in cmdline and 'vsync-fixed=1' not in cmdline

lp = pathlib.Path('package/LegacyDisplayProbe.cpp')
s = lp.read_text()
anchor = 'static void fuxiStallDiagThread(void *, wait_result_t) {'
if anchor not in s:
    raise SystemExit('fuxiStallDiagThread anchor missing')
if 'fuxiGpuDiagThread' in s:
    raise SystemExit('fuxiGpuDiagThread already present')
gpu_fn = """
static void fuxiGpuDiagThread(void *, wait_result_t) {
    unsigned interval = 0;
    if (!PE_parse_boot_argn("gpu-diag", &interval, sizeof(interval)) || !interval)
        thread_terminate(current_thread());
    if (interval < 2) interval = 2;
    if (interval > 60) interval = 60;
    thread_set_thread_name(current_thread(), "fuxi-gpu-diag");
    IOSleep(15000);
    unsigned sec = 15;
    for (;;) {
        const volatile uint32_t *d = native_legacy_direct;
        char gbuf[224];
        snprintf(gbuf, sizeof gbuf,
                 "[fuxi-snap-gpu t=%us] dcvs L%u chg=%u err=%u busy=%u%% tb=%u wb=%u max=%uus@%uM | latch late=%u max=%uus avg=%uus fb=%u | e1 q=%llu fb=%llu cont=%llu/%lluus irq=%llu to=%llu | gq=%llu/%llu/%llu | flips=%u",
                 sec,
                 native_gpu_dcvs[1], native_gpu_dcvs[2], native_gpu_dcvs[3], native_gpu_dcvs[4],
                 native_gpu_dcvs[13], native_gpu_dcvs[14],
                 native_gpu_dcvs_windows[4], native_gpu_dcvs_windows[5],
                 d[3], d[4], d[0] ? d[5] / d[0] : 0u, d[7],
                 (unsigned long long)native_legacy_e1_stats[1], (unsigned long long)native_legacy_e1_stats[5],
                 (unsigned long long)native_legacy_e1_stats[6], (unsigned long long)native_legacy_e1_stats[8],
                 (unsigned long long)native_legacy_e1_stats[12], (unsigned long long)native_legacy_e1_stats[13],
                 (unsigned long long)native_adreno_fence_wake[0], (unsigned long long)native_adreno_fence_wake[1],
                 (unsigned long long)native_adreno_fence_wake[2], d[0]);
        printf("%s\\n", gbuf);
        IOSleep(interval * 1000u);
        sec += interval;
    }
}

"""
s = s.replace(anchor, gpu_fn + anchor, 1)
start_anchor = 'thread_t stallDiag = nullptr;\n                            if (kernel_thread_start(fuxiStallDiagThread, nullptr, &stallDiag) == KERN_SUCCESS)\n                                thread_deallocate(stallDiag);'
if start_anchor not in s:
    raise SystemExit('stallDiag creation anchor missing')
start_new = start_anchor + '\n                            unsigned gpuDiagInterval = 0;\n                            PE_parse_boot_argn("gpu-diag", &gpuDiagInterval, sizeof(gpuDiagInterval));\n                            if (gpuDiagInterval) {\n                                thread_t gpuDiag = nullptr;\n                                if (kernel_thread_start(fuxiGpuDiagThread, nullptr, &gpuDiag) == KERN_SUCCESS)\n                                    thread_deallocate(gpuDiag);\n                            }'
s = s.replace(start_anchor, start_new, 1)
lp.write_text(s)
print('patched LegacyDisplayProbe.cpp: fuxiGpuDiagThread + boot arg gpu-diag')'''

# Validate script syntax and test against a temp copy of source
ast.parse(script)
import shutil, subprocess, sys
tmp = runs / 'tmp_r88_test'
if tmp.exists():
    shutil.rmtree(tmp)
(tmp / 'package').mkdir(parents=True)
shutil.copyfile(runs / 'r85_work' / 'fuxi_src' / 'board.toml', tmp / 'board.toml')
shutil.copyfile(runs / 'r85_work' / 'fuxi_src' / 'package' / 'LegacyDisplayProbe.cpp', tmp / 'package' / 'LegacyDisplayProbe.cpp')
r = subprocess.run([sys.executable, '-c', script], cwd=tmp, capture_output=True, text=True, timeout=20)
print('test rc', r.returncode)
print(r.stdout[-1200:])
print(r.stderr[-1200:])
if r.returncode != 0:
    raise SystemExit(1)
patched = (tmp / 'package' / 'LegacyDisplayProbe.cpp').read_text()
assert patched.count('fuxiGpuDiagThread') == 2, patched.count('fuxiGpuDiagThread')
assert 'gpuDiagInterval' in patched

# Build YAML step: indent every script line by 10 spaces
step_lines = ['      - name: r88 restore vsync=60 + lightweight GPU telemetry',
              '        working-directory: UniXNU-fuxi',
              '        run: |',
              "          python3 - <<'PY'"]
for line in script.splitlines():
    step_lines.append(('          ' + line) if line else '')
step_lines.append('          PY')
new_step = '\n'.join(step_lines) + '\n'
out = src[:i] + new_step + src[j:]
dst = runs / 'mrio_mature_package_r88.yml'
dst.write_text(out, encoding='utf-8')
print('wrote', dst, len(out))