"""Media Hub Myanmar Recap - Burmese Tkinter GUI, step-by-step check each stage."""
import json, threading, traceback
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import core

BG="#0b1c26"; PANEL="#102a38"; TEAL="#14b8a6"; GOLD="#f5c542"; TEXT="#e8f4f4"; MUTED="#8fb3b8"

class App(tk.Tk):
    def __init__(self):
        super().__init__(); self.title("Media Hub Myanmar Recap"); self.geometry("980x700"); self.configure(bg=BG)
        self.video=None; self.segs=[]; self.lines=[]
        self.work=Path.home()/"Videos"/"MediaHubMyanmarRecap"; self.work.mkdir(parents=True,exist_ok=True)
        style=ttk.Style(self); style.theme_use("clam")
        for n,c in [("TFrame",BG),("TLabel",BG),("TNotebook",BG)]:
            style.configure(n,background=c,foreground=TEXT)
        style.configure("TButton",background=TEAL,foreground="#06202a",font=("Segoe UI",11,"bold"),padding=8)
        tk.Label(self,text="MEDIA HUB MYANMAR",bg=BG,fg=GOLD,font=("Segoe UI",20,"bold")).pack(pady=(12,0))
        tk.Label(self,text="Movie Recap Studio — အဆင့်တိုင်း စစ်ပြီးမှ ဆက်သွားပါ",bg=BG,fg=MUTED).pack()
        self.nb=ttk.Notebook(self); self.nb.pack(fill="both",expand=True,padx=14,pady=10)
        self.tabs=[]
        for title in ["၁ Video","၂ စာတန်း","၃ မြန်မာ Script","၄ အသံ","၅ Render"]:
            f=ttk.Frame(self.nb); self.nb.add(f,text=title); self.tabs.append(f)
        self.status=tk.StringVar(value="Video ရွေးပါ"); tk.Label(self,textvariable=self.status,bg=PANEL,fg=TEAL,anchor="w").pack(fill="x")
        self.build()
    def btn(self,p,t,c): b=ttk.Button(p,text=t,command=lambda:self.bg(c)); b.pack(pady=6); return b
    def bg(self,fn):
        threading.Thread(target=lambda:self.safe(fn),daemon=True).start()
    def safe(self,fn):
        try: fn()
        except Exception as e:
            traceback.print_exc(); self.after(0,lambda:messagebox.showerror("Error",str(e)[:600]))
    def log(self,t): self.after(0,lambda:self.status.set(t))
    def build(self):
        f=self.tabs[0]; self.vlabel=tk.Label(f,text="Video မရွေးရသေးပါ",bg=BG,fg=TEXT); self.vlabel.pack(pady=20)
        ttk.Button(f,text="🎬 Video ရွေးမယ်",command=self.pick).pack()
        tk.Label(f,text="Source language:",bg=BG,fg=TEXT).pack(pady=8)
        self.lang=tk.StringVar(value="zh"); ttk.Combobox(f,textvariable=self.lang,values=["zh","en","my","auto"],state="readonly").pack()
        f=self.tabs[1]; self.btn(f,"📝 စာတန်း ထုတ်မယ် (Whisper)",self.do_transcribe)
        self.transcript=tk.Text(f,height=18,bg=PANEL,fg=TEXT); self.transcript.pack(fill="both",expand=True,padx=10,pady=8)
        f=self.tabs[2]; self.btn(f,"🌐 မြန်မာ ပြန်မယ် (Google free, key မလို)",self.do_translate)
        self.script=tk.Text(f,height=18,bg=PANEL,fg=TEXT); self.script.pack(fill="both",expand=True,padx=10,pady=8)
        tk.Label(f,text="တစ်ကြောင်းချင်း ပြင်နိုင်သည် — အသံထုတ်ချိန် ဒီစာကိုပဲ သုံးမည်",bg=BG,fg=MUTED).pack()
        f=self.tabs[3]
        tk.Label(f,text="အသံ ရွေးပါ:",bg=BG,fg=TEXT).pack(pady=10)
        self.voice=tk.StringVar(value="my-MM-ThihaNeural")
        ttk.Combobox(f,textvariable=self.voice,values=["my-MM-ThihaNeural","my-MM-NilarNeural"],state="readonly",width=30).pack()
        self.btn(f,"🎙 အသံ ထုတ်မယ် (Edge TTS)",self.do_voice)
        f=self.tabs[4]
        tk.Label(f,text="Blur position % / height % (original subtitle နေရာ)",bg=BG,fg=TEXT).pack(pady=8)
        self.blur_y=tk.DoubleVar(value=68); tk.Scale(f,from_=40,to=90,orient="horizontal",variable=self.blur_y,bg=BG,fg=TEXT,length=400).pack()
        self.blur_h=tk.DoubleVar(value=8.6); tk.Scale(f,from_=4,to=20,resolution=0.2,orient="horizontal",variable=self.blur_h,bg=BG,fg=TEXT,length=400).pack()
        self.btn(f,"🎬 Render 9:16 (watermark Media Hub MM ဘယ်အပေါ်)",self.do_render)
    def pick(self):
        p=filedialog.askopenfilename(filetypes=[("Video","*.mp4 *.mkv *.mov *.webm")])
        if p: self.video=p; self.vlabel.config(text=p); self.status.set("စာတန်း ထုတ်ပါ →")
    def do_transcribe(self):
        if not self.video: raise RuntimeError("Video အရင် ရွေးပါ")
        self.log("စာတန်း ထုတ်နေသည်… (model download လိုနိုင်သည်)")
        self.segs=core.transcribe(self.video,self.work,lang=self.lang.get())
        txt="\n".join(f"[{s['start']:.1f}-{s['end']:.1f}] {s['text']}" for s in self.segs)
        self.after(0,lambda:(self.transcript.delete("1.0","end"),self.transcript.insert("end",txt),self.nb.select(2)))
        self.log(f"စာတန်း {len(self.segs)} ကြောင်း ရပြီ — မြန်မာ ပြန်ပါ")
    def do_translate(self):
        self.log("မြန်မာ ပြန်နေသည်…"); core.translate_segments(self.segs)
        txt="\n".join(s["my"] for s in self.segs)
        self.after(0,lambda:(self.script.delete("1.0","end"),self.script.insert("end",txt),self.nb.select(3)))
        self.log("Script စစ်ပြီး အသံ ထုတ်ပါ")
    def apply_script(self):
        lines=[l.strip() for l in self.script.get("1.0","end").splitlines() if l.strip()]
        for s,l in zip(self.segs,lines): s["my"]=l
    def do_voice(self):
        self.apply_script(); self.log("အသံ ထုတ်နေသည်…")
        self.lines=core.make_narration(self.segs,self.work,voice=self.voice.get(),log=self.log)
        self.after(0,lambda:self.nb.select(4)); self.log("အသံ ရပြီ — Render လုပ်ပါ")
    def do_render(self):
        out=self.work/"MediaHubMyanmar_Recap.mp4"; self.log("Render လုပ်နေသည်…")
        core.render(self.video,self.lines,self.work,out,blur_y=self.blur_y.get()/100,blur_h=self.blur_h.get()/100)
        self.log(f"ပြီးပြီ: {out}")
        self.after(0,lambda:messagebox.showinfo("ပြီးပြီ",str(out)))

if __name__=="__main__":
    App().mainloop()
