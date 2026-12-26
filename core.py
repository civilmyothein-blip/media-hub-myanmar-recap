"""Media Hub Myanmar Recap core. Ideas adapted from yatosomama/myanmar-video-recap-skills (MIT, Copyright 2026 PiteChen): Edge TTS my-MM voices + word-boundary timing, subtitle sync to voice duration."""
import asyncio, json, os, subprocess, sys, urllib.parse, urllib.request, wave
from pathlib import Path

def ffmpeg_exe():
    try:
        import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception: return "ffmpeg"

def run(cmd):
    kw={}
    if sys.platform=="win32": kw["creationflags"]=0x08000000
    r=subprocess.run(cmd,capture_output=True,text=True,**kw)
    if r.returncode: raise RuntimeError((r.stderr or r.stdout)[-800:])
    return r

def duration(path):
    r=run([ffmpeg_exe(),"-i",str(path)])
    return None

def probe_duration(path):
    import re
    kw={}
    if sys.platform=="win32": kw["creationflags"]=0x08000000
    r=subprocess.run([ffmpeg_exe(),"-i",str(path)],capture_output=True,text=True,**kw)
    m=re.search(r"Duration: (\d+):(\d+):([\d.]+)",r.stderr)
    return int(m.group(1))*3600+int(m.group(2))*60+float(m.group(3)) if m else 0

def transcribe(video, work, model="small", lang="zh"):
    work=Path(work); wav=work/"audio16k.wav"
    run([ffmpeg_exe(),"-y","-v","error","-i",str(video),"-vn","-ar","16000","-ac","1",str(wav)])
    import numpy as np
    with wave.open(str(wav)) as w:
        data=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768
    from faster_whisper import WhisperModel
    local=Path(__file__).parent/"models"/f"whisper-{model}"
    m=WhisperModel(str(local) if local.exists() else model,device="cpu",compute_type="int8",cpu_threads=4,num_workers=1)
    segs,_=m.transcribe(data,language=None if lang=="auto" else lang,vad_filter=True)
    out=[{"start":round(s.start,2),"end":round(s.end,2),"text":s.text.strip(),"my":""} for s in segs if s.text.strip()]
    (work/"segments.json").write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    return out

def google_translate(text, sl="auto", tl="my"):
    q=urllib.parse.urlencode({"client":"gtx","sl":sl,"tl":tl,"dt":"t","q":text})
    req=urllib.request.Request("https://translate.googleapis.com/translate_a/single?"+q,headers={"User-Agent":"Mozilla/5.0"})
    data=json.loads(urllib.request.urlopen(req,timeout=30).read().decode())
    return "".join(p[0] for p in data[0] if p and p[0]).strip()

def mymemory_translate(text):
    q=urllib.parse.urlencode({"q":text,"langpair":"en|my"})
    req=urllib.request.Request("https://api.mymemory.translated.net/get?"+q,headers={"User-Agent":"Mozilla/5.0"})
    return json.loads(urllib.request.urlopen(req,timeout=30).read().decode())["responseData"]["translatedText"].strip()

def translate_segments(segs):
    for s in segs:
        try: s["my"]=google_translate(s["text"])
        except Exception: s["my"]=mymemory_translate(s["text"])
    return segs

def edge_tts_line(text, voice, out_mp3, rate="+0%"):
    import edge_tts
    async def go():
        c=edge_tts.Communicate(text,voice,rate=rate)
        await c.save(str(out_mp3))
    asyncio.run(go())

def make_narration(segs, work, voice="my-MM-ThihaNeural", rate="+0%", log=print):
    """Voice first, measure duration, subtitle = voice duration (sync)."""
    work=Path(work); lines=[]; cursor=0.0
    for i,s in enumerate(segs):
        if not s.get("my","").strip(): continue
        mp3=work/f"line{i}.mp3"; edge_tts_line(s["my"],voice,mp3,rate)
        d=probe_duration(mp3); start=max(float(s["start"]),cursor)
        lines.append({**s,"voice_start":round(start,2),"voice_end":round(start+d,2),"file":str(mp3)})
        cursor=start+d+0.05; log(f"အသံ {i+1}: {d:.1f}s")
    return lines

def ass_time(t):
    h=int(t//3600); m=int(t%3600//60); s=t%60
    return f"{h}:{m:02d}:{s:05.2f}"

def render(video, lines, work, out, blur_y=0.68, blur_h=0.086, watermark="Media Hub MM"):
    work=Path(work); total=probe_duration(video)
    # narration mix
    inputs=[]; filters=[]
    for i,l in enumerate(lines):
        inputs+=["-i",l["file"]]; ms=int(l["voice_start"]*1000)
        filters.append(f"[{i+1}:a]aresample=44100,adelay={ms}|{ms}[a{i}]")
    mix="".join(f"[a{i}]" for i in range(len(lines)))+f"amix=inputs={len(lines)}:normalize=0,apad,atrim=0:{total}[narr]" if lines else ""
    # ASS subs in blur band + watermark top-left
    ass=work/"subs.ass"
    head="""[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
[V4+ Styles]
Style: Sub,Noto Sans Myanmar,44,&H00FFFFFF,&H000000FF,&H80000000,&H80000000,-1,0,0,0,100,100,0,0,1,3,1,2,30,30,300,1
Style: WM,Arial,30,&H00FFFFFF,&H000000FF,&H80000000,&H80000000,-1,0,0,0,100,100,0,0,1,2,1,7,24,24,72,1
[Events]
"""
    ev=f"Dialogue: 0,{ass_time(0)},{ass_time(total)},WM,,0,0,0,,{watermark}\n"
    for l in lines:
        ev+=f"Dialogue: 0,{ass_time(l['voice_start'])},{ass_time(l['voice_end'])},Sub,,0,0,0,,{l['my']}\n"
    ass.write_text(head+ev,encoding="utf-8")
    by=int(1280*blur_y)//2*2; bh=int(1280*blur_h)//2*2
    vf=(f"[0:v]scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,hflip,split[a][b];"
        f"[b]crop=720:{bh}:0:{by},boxblur=12:2[blur];[a][blur]overlay=0:{by},"
        f"subtitles='{ass.as_posix().replace(':','\\\\:')}'[v]")
    cmd=[ffmpeg_exe(),"-y","-v","error","-i",str(video)]+inputs+["-filter_complex",vf+";"+mix+";[0:a]volume=0.08[orig];[narr][orig]amix=inputs=2:normalize=0[aout]",
        "-map","[v]","-map","[aout]","-c:v","libx264","-preset","veryfast","-crf","24","-pix_fmt","yuv420p","-c:a","aac","-b:a","128k","-movflags","+faststart","-t",str(total),str(out)]
    run(cmd); return out
