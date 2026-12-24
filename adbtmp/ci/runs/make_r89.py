import pathlib, ast, subprocess, sys, shutil
runs = pathlib.Path(r'D:\ai\deepseek\adbtmp\kerfand_ci\runs')
src = (runs / 'mrio_mature_package_r88.yml').read_text(encoding='utf-8')

insert_marker = '      - name: gpu addon and owner trust\n'
pos = src.index(insert_marker)

script = r'''import pathlib
# r89: redo the GPU user-space chain from the r61h high-FPS baseline.
# Keep later non-GPU features (FairPlay/App Store, sensors, auto-lock, etc.).

# 1) Adreno740 kits: restore the r61h default optimization (remove size-only -Oz).
kit = pathlib.Path('scripts/build-fuxi-adreno740-kits.py')
k = kit.read_text()
if "        '-Oz',\n" not in k:
    raise SystemExit('expected -Oz in build-fuxi-adreno740-kits.py')
k = k.replace("        '-Oz',\n", '', 1)
kit.write_text(k)
assert "'-Oz'" not in k
print('r89: adreno740 kits -Oz removed (restored r61h codegen optimization)')

# 2) GPU addon Metal frontend: restore r61h texture descriptor behavior.
# Remove the post-r61h forced MTLTextureUsageRenderTarget injection in
# newTextureWithDescriptor and textureOnBuffer, while keeping the XR10 remap.
gpu = pathlib.Path('scripts/build-fuxi-gpu-addon.py')
s = gpu.read_text()
if 'textureOnBuffer' not in s:
    raise SystemExit('expected textureOnBuffer anchor in gpu addon script')
# Replace new_tex_new block with the exact r61h definition.
a = s.index('                new_tex_new = (')
b = s.index('                if old_tex_new in updated:', a)
r61_new_tex_new = """                new_tex_new = (
                    '- (id<MTLTexture>)newTextureWithDescriptor:(MTLTextureDescriptor *)d {\\n'
                    ' NmbTextureDescriptor descriptor;if(!textureDescriptor(d,&descriptor))return nil;\\n'
                    ' if(fuxiNeedsXr10Remap() && descriptor.format>=552 && descriptor.format<=555)descriptor.format=MTLPixelFormatRGBA16Float;'
                )
"""
s = s[:a] + r61_new_tex_new + s[b:]
# Remove the entire textureOnBuffer patch block added after r61h.
a = s.index('                old_tex_buf = (')
b = s.index('                old_rp_col = ', a)
s = s[:a] + s[b:]
if 'textureOnBuffer' in s:
    raise SystemExit('textureOnBuffer patch still present')
if 'MTLTextureUsageRenderTarget;\n' in s:
    raise SystemExit('forced RenderTarget injection still present')
gpu.write_text(s)
print('r89: gpu addon Metal texture path restored to r61h (no forced RenderTarget)')

# Verify all GPU boot args are still the exact r61h/high-FPS chain.
import re
bt = pathlib.Path('board.toml').read_text()
for arg in ('gpu-power=9', 'gpu-owned-coherent=1', 'gpu-metal=1', 'fb-gpu=1', 'fb-bgra=1',
            'dpu=2', 'dpu-scanout=2', 'gpu-dcvs=1', 'gpu-addon=1', 'vsync=60',
            'offline-mobile-graphics-load=1', 'offline-legacy-phase=4'):
    if arg not in bt:
        raise SystemExit(f'missing GPU boot arg: {arg}')
print('r89: GPU boot args intact (gpu-power=9, gpu-owned-coherent=1, gpu-metal=1, fb-gpu=1, fb-bgra=1, dpu=2, dpu-scanout=2, gpu-dcvs=1, gpu-addon=1, vsync=60)')
'''

ast.parse(script)

# Local test with exact r88 files fetched from GitHub.
tmp = runs / 'tmp_r89_test'
if tmp.exists():
    shutil.rmtree(tmp)
(tmp / 'scripts').mkdir(parents=True)
ref88 = runs / 'r89_ref' / 'r88'
shutil.copyfile(ref88 / 'scripts__build-fuxi-adreno740-kits.py', tmp / 'scripts' / 'build-fuxi-adreno740-kits.py')
shutil.copyfile(ref88 / 'scripts__build-fuxi-gpu-addon.py', tmp / 'scripts' / 'build-fuxi-gpu-addon.py')
shutil.copyfile(ref88 / 'board.toml', tmp / 'board.toml')
r = subprocess.run([sys.executable, '-c', script], cwd=tmp, capture_output=True, text=True, timeout=30)
print('test rc', r.returncode)
print(r.stdout)
print(r.stderr)
if r.returncode != 0:
    raise SystemExit(1)
# Compare patched GPU addon's texture block against r61 reference
patched = (tmp / 'scripts' / 'build-fuxi-gpu-addon.py').read_text()
old = (runs / 'r89_ref' / 'r61' / 'scripts__build-fuxi-gpu-addon.py').read_text()
def block(t):
    a = t.index('                new_tex_new = (')
    b = t.index('                if old_tex_new in updated:', a)
    return t[a:b]
assert block(patched) == block(old), 'new_tex_new block mismatch vs r61h'
assert 'textureOnBuffer' not in patched
assert "'-Oz'" not in (tmp / 'scripts' / 'build-fuxi-adreno740-kits.py').read_text()
print('verified: GPU addon texture block identically matches r61h; -Oz removed')

# Embed step before gpu addon build.
step_lines = ['      - name: r89 restore r61h high-FPS GPU chain (kits + Metal addon)',
              '        working-directory: UniXNU-fuxi',
              '        run: |',
              "          python3 - <<'PY'"]
for line in script.splitlines():
    step_lines.append(('          ' + line) if line else '')
step_lines.append('          PY')
new_step = '\n'.join(step_lines) + '\n'
out = src[:pos] + new_step + src[pos:]
dst = runs / 'mrio_mature_package_r89.yml'
dst.write_text(out, encoding='utf-8')
print('wrote', dst, len(out))