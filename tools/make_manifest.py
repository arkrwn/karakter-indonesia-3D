import pathlib,json,hashlib
root=pathlib.Path(__file__).resolve().parents[1]
sources=json.loads((root/'qa/source-inventory.json').read_text())
labels=[
'Sheet 32 — squash & stretch','Sheet 29 — skeleton and full-body controls','Sheet 21 — chunky sneaker','Sheet 24 — high-top sneaker','Facial expressions overview','Sheet 20 — casual sneaker','Sheet 2 — modern formal','Sheet 10 — Minangkabau','Sheet 15 — oversized/distro','Sheet 30 — facial controls','Motion 1 — running','Sheet 3 — Java','Skin 3 — sawo matang','Sheet 31 — weights','Sheet 13 — Bugis/Makassar','Sheet 9 — NTT','Expression 360 part 3','Sheet 54 — long waves','Expression 360 part 1','Sheet 17 — hero cape',
'Skin 2 — kuning langsat','Sheet 28 — cloth physics','Sheet 16 — modern cape','Sheet 53 — double braids','Sheet 43 — comma hair','Expression 360 overview','Sheet 23 — leather boots','Skin 5 — very dark','Sheet 38 — secondary accessories and jiggle','Sheet 51 — ponytail','Sheet 49 — bob','Motion 10 — normal jump','Sheet 45 — buzz fade','Sheet 8 — Maluku','Sheet 18 — tattoo sleeves','Sheet 27 — visemes and blendshapes','Expression 360 part 2','Sheet 33 — prop constraints','Sheet 52 — sanggul','Facial expressions overview (duplicate)',
'Sheet 14 — casual tees','Sheet 46 — side part','Facial expressions (head only)','Sheet 37 — cloth layers and collision','Sheet 26 — mesh topology','Skin 4 — dark brown','Motion 5 — sneak','Sheet 12 — Dayak','Sheet 4 — batik/koko','Motion 6 — walk','Motion 8 — right hand wave','Sheet 35 — footwear rigging and foot roll','Motion 9 — run in place','Expression 360 part 4','Motion 2 — happy jump','Motion 3 — sit','Sheet 11 — Bali','Sheet 36 — headwear constraints','Sheet 25 — joint range and deformation','Sheet 7 — Papua',
'Sheet 55 — side braid','Sheet 44 — short curls','Sheet 22 — outdoor boots','Sheet 19 — tattoo full print','Accessory sheet 2 — body and feet','Motion 4 — lie down','Sheet 42 — undercut','Sheet 50 — long straight','Sheet 40 — facial expression blendshapes','Skin 1 — pale','Sheet 47 — man bun','Sheet 48 — spiky','Sheet 5 — Nusantara','Accessory sheet 1 — head and face','Sheet 6 — Lampung','Sheet 1 — modern casual','Motion 7 — dance','Sheet 34 — cloth collisions','Sheet 39 — pose tests','Sheet 41 — comprehensive rig export']
assert len(labels)==len(sources)==80
for x,label in zip(sources,labels):x['label']=label
assets=[]
for f in sorted((root/'assets').glob('*/*.json')):
 assets.append(json.loads(f.read_text()))
base_src=[70,21,13,46,28]
for i,p in enumerate(sorted((root/'characters/base').glob('*.glb'))):
 assets.append(dict(id=p.stem,category='base',source_contact_indices=[base_src[i]],glb=str(p.relative_to(root)),blend=str(p.with_suffix('.blend').relative_to(root)),fbx=str(p.with_suffix('.fbx').relative_to(root)),status='development_validated_structure_and_import'))
manifest={'version':'0.1.0-dev','license':'3D Indo Char Asset License v1.0','credit':'3D Indo Char (by arkrwn)','reference_count':len(sources),'unique_reference_count':len(set(s['sha256'] for s in sources)),'asset_count':len(assets),'references':sources,'assets':assets}
(root/'manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False))
(root/'docs/SOURCE_MAP.md').write_text('# Reference sheet inventory\n\nNumber is contact sheet index, not original sheet number. Specifications guide multiple assets and are not GLB files themselves.\n\n| # | Reference | File |\n|---|---|---|\n'+'\n'.join(f"| {x['index']} | {x['label']} | [{pathlib.Path(x['file']).name}](../{x['file']}) |" for x in sources)+'\n')
print('Manifest',len(assets),'assets;',len(sources),'reference files')
