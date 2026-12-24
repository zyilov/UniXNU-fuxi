import pathlib, sys
sys.stdout.reconfigure(encoding='utf-8')
runs = pathlib.Path(r'D:\ai\deepseek\adbtmp\kerfand_ci\runs')
src = (runs / 'mrio_mature_package_r89.yml').read_text(encoding='utf-8')

start_marker = '          # Remove the entire textureOnBuffer patch block added after r61h.'
end_marker = '          # Verify all GPU boot args are still the exact r61h/high-FPS chain.'
a = src.index(start_marker)
b = src.index(end_marker, a)
new_block = '''          # r92: KEEP the textureOnBuffer RenderTarget injection for surface-backed
          # (IOSurface/video) textures, while newTextureWithDescriptor stays at the
          # r61h behavior (r91 restoring both hung Douyin at launch splash).
          if 'old_tex_buf = (' not in s or 'old_rp_col = ' not in s:
              raise SystemExit('textureOnBuffer patch block missing')
          gpu.write_text(s)
          print('r92: newTexture RenderTarget injection disabled; textureOnBuffer injection kept')

'''
out = src[:a] + new_block + src[b:]
out = out.replace('r89 restore r61h high-FPS GPU chain (kits + Metal addon)',
                  'r92 keep high-FPS kits + r61h newTexture + keep textureOnBuffer fix', 1)
out = out.replace('r88 restore vsync=60 + lightweight GPU telemetry',
                  'r92 vsync=60 + lightweight GPU telemetry', 1)
out = out.replace("print(f'r88 kernel_args=", "print(f'r92 kernel_args=", 1)
out = out.replace("print('r89: GPU boot args intact", "print('r92: GPU boot args intact", 1)
out = out.replace("print('r89: adreno740 kits -Oz removed", "print('r92: adreno740 kits -Oz removed", 1)
out = out.replace("print('r89: gpu addon Metal texture path restored to r61h (no forced RenderTarget)')",
                  "print('r92: newTextureWithDescriptor r61h; textureOnBuffer RenderTarget kept')", 1)
assert out != src
(runs / 'mrio_mature_package_r92.yml').write_text(out, encoding='utf-8')
print('wrote', runs / 'mrio_mature_package_r92.yml', len(out))