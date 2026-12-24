import re, pathlib, subprocess
wf = pathlib.Path(r"D:\ai\deepseek\adbtmp\zmzmb\r61h\wf_.github_workflows_package-v74.yml")
raw = wf.read_text(encoding="utf-8")
t = raw

# edit 1: drop_params 移除 offline-mobile-graphics-load=1
d1 = "              'offline-mobile-graphics-load=1',\n\n"
assert t.count(d1) == 1
t = t.replace(d1, "", 1)

# edit 2: bb_params 去掉 fuxi-ipa-txstatus=0
d2 = "              'fuxi-ipa-txstatus=0',\n\n"
assert t.count(d2) == 1
t = t.replace(d2, "", 1)

# edit 3: ROUND60 block (lines 509..528) -> ROUND62 block
ls = t.split("\n")
i0 = next(i for i,l in enumerate(ls) if l.strip() == '"        if _dfresh:",')
i1 = next(i for i,l in enumerate(ls) if l.strip() == '"        info = self.roots[\'__PRELINK_INFO\']",')
print("block lines", i0+1, i1, "last:", ls[i1-1][:60])
assert i1 - i0 == 20, (i0, i1, i1-i0)

nb = [
"        if _dfresh:",
"            # Too large for the in-place run: relocate native __DATA to a fresh",
"            # allocation AFTER the linkedit root is sealed (so its fixup sites",
"            # match exactly one root).",
"            # ROUND62: keep the collection __DATA root name on the collection",
"            # (kext) data region and give the native kernel data a synthetic",
"            # __DATA_NATIVE root. XNU's fileset arm_vm_init derives the kext",
"            # prelink-data mapping from the native header:",
"            #   segKCDATAB = container __DATA start;",
"            #   segPRELINKDATAB = native __PRELINK_DATA (size-0 marker);",
"            #   segSizePRELINKDATA = segSizeKCDATA - (segPRELINKDATAB - segKCDATAB)",
"            # so it requires segKCDATAB <= segPRELINKDATAB and maps",
"            # [segPRELINKDATAB, segPRELINKDATAB + segSizePRELINKDATA).",
"            # With the native data owning __DATA (ROUND60), segKCDATAB sat at",
"            # the native data end and the kext RW data (collection remainder)",
"            # was never mapped: data abort at the first corecrypto kmod scan",
"            # (pc 0xad5d78c, far 0xb9bdd38). So keep __DATA = collection region,",
"            # put native data in __DATA_NATIVE, and pin __PRELINK_DATA to the",
"            # collection start so the derived size covers the kext data.",
"            _daddr = self.allocate(_dseg['size'])",
"            self.reserve('__DATA', _daddr)",
"            if '__DATA' in self.roots:",
"                _coll = self.roots.pop('__DATA')",
"                _coll['maxprot'] = 3",
"                _coll['initprot'] = 3",
"                self.roots['__DATA'] = _coll",
"                self.reserve('__PRELINK_DATA', _coll['va'])",
"            self.roots['__DATA_NATIVE'] = dict(_dseg, name='__DATA_NATIVE', va=_daddr,",
"                                       fileoff=_daddr - self.cache.base,",
"                                       filesize=_dseg['size'], maxprot=3, initprot=3)",
"            print('LAYOUTMAP ROUND62 native __DATA -> __DATA_NATIVE at %#x size %#x; collection __DATA @ %#x; __PRELINK_DATA @ %#x' % (_daddr, _dseg['size'], self.roots['__DATA']['va'], self.placements['__PRELINK_DATA']), file=_sys.stderr)",
]
assert all('"' not in x for x in nb)
newblock = ['              "%s",' % x for x in nb]
ls[i0:i1] = newblock
t = "\n".join(ls)

newp = wf.parent / "wf_new.yml"
newp.write_text(t, encoding="utf-8")
r = subprocess.run(["git","diff","--no-index","--unified=4",str(wf),str(newp)], capture_output=True)
d = r.stdout.decode("utf-8", "replace")
d = re.sub(r"^diff --git .*$", "diff --git a/.github/workflows/package-v74.yml b/.github/workflows/package-v74.yml", d, flags=re.M)
d = re.sub(r"^--- .*$", "--- a/.github/workflows/package-v74.yml", d, flags=re.M)
d = re.sub(r"^\+\+\+ .*$", "+++ b/.github/workflows/package-v74.yml", d, flags=re.M)
pathlib.Path(r"D:\ai\deepseek\adbtmp\zmzmb\r61h\fix_r62.patch").write_text(d, encoding="utf-8")
print("patch chars", len(d))
print(d)

