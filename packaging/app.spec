# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_all
datas=[('../logo.png','.'),('../LICENSE-MIT.txt','.')]
binaries=[]; hidden=[]
for p in ['edge_tts','imageio_ffmpeg','faster_whisper','ctranslate2','av']:
    d,b,h=collect_all(p); datas+=d; binaries+=b; hidden+=h
a=Analysis(['../app.py'],pathex=['..'],binaries=binaries,datas=datas,hiddenimports=hidden,excludes=['torch','tensorflow'])
pyz=PYZ(a.pure)
exe=EXE(pyz,a.scripts,[],exclude_binaries=True,name='MediaHubMyanmarRecap',console=False,icon='../app.ico')
coll=COLLECT(exe,a.binaries,a.datas,name='MediaHubMyanmarRecap')
