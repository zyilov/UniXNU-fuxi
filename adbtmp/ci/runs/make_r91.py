import pathlib, sys
sys.stdout.reconfigure(encoding='utf-8')
runs = pathlib.Path(r'D:\ai\deepseek\adbtmp\kerfand_ci\runs')
src = (runs / 'mrio_mature_package_r89.yml').read_text(encoding='utf-8')

start_marker = '          # 2) GPU addon Metal frontend: restore r61h texture descriptor behavior.'
end_marker = '          # Verify all GPU boot args are still the exact r61h/high-FPS chain.'
a = src.index(start_marker)
b = src.index(end_marker, a)
new_block = '''          # 2) GPU addon Metal frontend: KEEP upstream post-r61h RenderTarget injection.
          # r89 log showed repeated [fuxi-metal-refuse] AttachmentUsage refusals for
          # BGRA8UnormSRGB / RGBA8Unorm in MapKit.SnapshotService and cameracaptured;
          # restoring the upstream injection avoids those refused render encoders.
          gpu = pathlib.Path('scripts/build-fuxi-gpu-addon.py')
          s = gpu.read_text()
          if 'old_tex_buf = (' not in s or 'MTLTextureUsageRenderTarget' not in s:
              raise SystemExit('expected upstream RenderTarget texture patch in gpu addon script')
          print('r91: kept upstream MTLTextureUsageRenderTarget texture injection')

'''
out = src[:a] + new_block + src[b:]
out = out.replace('      - name: r89 restore r61h high-FPS GPU chain (kits + Metal addon)',
                  '      - name: r91 keep high-FPS kits optimization + restore upstream Metal AttachmentUsage fix', 1)
out = out.replace('      - name: r88 restore vsync=60 + lightweight GPU telemetry',
                  '      - name: r91 vsync=60 + lightweight GPU telemetry', 1)
out = out.replace("print(f'r88 kernel_args=", "print(f'r91 kernel_args=", 1)
out = out.replace("print('r89: GPU boot args intact", "print('r91: GPU boot args intact", 1)
out = out.replace("print('r89: adreno740 kits -Oz removed", "print('r91: adreno740 kits -Oz removed", 1)
out = out.replace('# r89: redo the GPU user-space chain', '# r91: r89 high-FPS kit optimization + upstream Metal texture fix', 1)
assert out != src
assert 'old_tex_buf = (' in out
(runs / 'mrio_mature_package_r91.yml').write_text(out, encoding='utf-8')
print('wrote', runs / 'mrio_mature_package_r91.yml', len(out))