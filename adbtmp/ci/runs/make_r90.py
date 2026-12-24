import pathlib, sys
sys.stdout.reconfigure(encoding='utf-8')
runs = pathlib.Path(r'D:\ai\deepseek\adbtmp\kerfand_ci\runs')
src = (runs / 'mrio_mature_package_r89.yml').read_text(encoding='utf-8')

# r90: keep the r89 GPU chain, but lift the 60 Hz vsync cap to 120 Hz
# using ONLY vsync=120 (no vsync-fixed=1, no kt_fixed_zones).
old = '''      - name: r88 restore vsync=60 + lightweight GPU telemetry
        working-directory: UniXNU-fuxi
        run: |
          python3 - <<'PY'
          import pathlib, tomllib
          p = pathlib.Path('board.toml')
          text = p.read_text()
          old_kt = '  "kt_fixed_zones=120",\\n'
          old_v = '  "vsync=60",\\n'
          if old_kt not in text:
              raise SystemExit('Expected kt_fixed_zones=120 in board.toml kernel_args')
          if old_v not in text:
              raise SystemExit('Expected vsync=60 in board.toml kernel_args')
          text = text.replace(old_kt, '', 1)
          text = text.replace(old_v, '  "vsync=60",\\n  "stall-diag=0",\\n  "gpu-diag=5",\\n', 1)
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
'''
new = '''      - name: r90 enable vsync=120 + lightweight GPU telemetry
        working-directory: UniXNU-fuxi
        run: |
          python3 - <<'PY'
          import pathlib, tomllib
          p = pathlib.Path('board.toml')
          text = p.read_text()
          old_kt = '  "kt_fixed_zones=120",\\n'
          old_v = '  "vsync=60",\\n'
          if old_kt not in text:
              raise SystemExit('Expected kt_fixed_zones=120 in board.toml kernel_args')
          if old_v not in text:
              raise SystemExit('Expected vsync=60 in board.toml kernel_args')
          text = text.replace(old_kt, '', 1)
          text = text.replace(old_v, '  "vsync=120",\\n  "stall-diag=0",\\n  "gpu-diag=5",\\n', 1)
          p.write_text(text)
          board = tomllib.loads(text)
          cmdline = ' '.join(board['payload']['kernel_args'])
          print(f'r90 kernel_args={len(cmdline)}/1000 B')
          print(cmdline)
          if len(cmdline) >= 1000:
              raise SystemExit(f'kernel_args too long: {len(cmdline)} >= 1000')
          for arg in ('vsync=120', 'stall-diag=0', 'gpu-diag=5'):
              assert arg in cmdline, arg
          assert 'vsync=60' not in cmdline and 'vsync-fixed=1' not in cmdline and 'kt_fixed_zones' not in cmdline
'''
if old not in src:
    raise SystemExit('r89 telemetry step block not found')
out = src.replace(old, new, 1)
assert out != src
assert 'r90 enable vsync=120' in out
assert "'vsync=120',\\n  'stall-diag=0',\\n  'gpu-diag=5',\\n'" in out or '"vsync=120"' in out
(runs / 'mrio_mature_package_r90.yml').write_text(out, encoding='utf-8')
print('wrote', runs / 'mrio_mature_package_r90.yml', len(out))