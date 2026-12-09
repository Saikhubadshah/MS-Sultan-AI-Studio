
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
import json, urllib.request, threading, webbrowser, shutil, subprocess, time, re, base64, wave

APP=Path.home()/"MS_Sultan_AI_Studio"
PROJECTS=APP/"Projects"; LIB=APP/"Library"
for p in (APP,PROJECTS,LIB): p.mkdir(exist_ok=True)
CFG=APP/"settings.json"
def config():
    try: return json.loads(CFG.read_text(encoding="utf-8"))
    except: return {"key":"","model":"gemini-2.5-flash","flow":"https://labs.google/fx/tools/flow"}
def savecfg(c): CFG.write_text(json.dumps(c,indent=2),encoding="utf-8")
def gemini(key,model,prompt):
    u=f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
    data={"contents":[{"parts":[{"text":prompt}]}],"generationConfig":{"temperature":0.8}}
    req=urllib.request.Request(u,data=json.dumps(data).encode(),headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(req,timeout=180) as r: d=json.loads(r.read())
    return "".join(x.get("text","") for x in d["candidates"][0]["content"]["parts"] if "text" in x)
def tts(key,text,voice):
    u=f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent?key={key}"
    data={"contents":[{"parts":[{"text":"Read aloud naturally: "+text}]}],
          "generationConfig":{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":voice}}}}}
    req=urllib.request.Request(u,data=json.dumps(data).encode(),headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(req,timeout=180) as r: d=json.loads(r.read())
    part=next((p.get("inlineData") or p.get("inline_data") for p in d["candidates"][0]["content"]["parts"] if p.get("inlineData") or p.get("inline_data")),None)
    if not part: raise RuntimeError("Gemini TTS audio was not returned; check model access/quota.")
    raw=base64.b64decode(part["data"]); rate=int(re.search(r"rate=(\d+)",part.get("mimeType","rate=24000")).group(1))
    out=LIB/f"voice_{int(time.time())}.wav"
    with wave.open(str(out),"wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(raw)
    return out

class App(tk.Tk):
 def __init__(self):
    super().__init__(); self.title("MS Sultan AI Studio V2"); self.geometry("1160x750"); self.minsize(950,620)
    self.c=config(); self.queue=[]; self.project={"title":"Untitled","story":"","scenes":"","characters":[],"assets":[]}; self.path=None
    self.configure(bg="#0b1220"); self.style(); self.build()
 def style(self):
    s=ttk.Style(self); s.theme_use("clam")
    s.configure("TFrame",background="#0b1220"); s.configure("TLabel",background="#0b1220",foreground="#edf2ff",font=("Segoe UI",10))
    s.configure("Title.TLabel",font=("Segoe UI",19,"bold"),foreground="#f4b43c")
    s.configure("TButton",padding=8,background="#263956",foreground="white")
    s.map("TButton",background=[("active","#38557d")])
    s.configure("TNotebook",background="#0b1220"); s.configure("TNotebook.Tab",padding=(12,8),background="#20304a",foreground="white")
    s.map("TNotebook.Tab",background=[("selected","#f4b43c")],foreground=[("selected","#111")])
    s.configure("Treeview",background="#111c2e",fieldbackground="#111c2e",foreground="white",rowheight=26)
 def area(self,p,h=8):
    return tk.Text(p,height=h,wrap="word",bg="#111c2e",fg="#edf2ff",insertbackground="white",relief="flat",padx=8,pady=7)
 def label(self,p,t): ttk.Label(p,text=t).pack(anchor="w",pady=(8,3))
 def btns(self,p,items):
    f=ttk.Frame(p); f.pack(fill="x",pady=7)
    for t,c in items: ttk.Button(f,text=t,command=c).pack(side="left",padx=3)
 def build(self):
    h=ttk.Frame(self,padding=12); h.pack(fill="x")
    ttk.Label(h,text="MS SULTAN AI STUDIO",style="Title.TLabel").pack(side="left")
    self.stat=tk.StringVar(value="Ready"); ttk.Label(h,textvariable=self.stat).pack(side="right")
    self.btns(h,[("New",self.new),("Open",self.open_project),("Save",self.save),("Export",self.export),("Open Flow",self.flow)])
    self.nb=ttk.Notebook(self); self.nb.pack(fill="both",expand=True,padx=12,pady=8)
    self.pages={}
    names=[("dash","Dashboard"),("story","Story to Video"),("text","Text to Video"),("image","Image to Video"),("frames","First & Last Frame"),("ingredients","Ingredients to Video"),("chars","Character Consistency"),("scene","Scene Builder"),("batch","Batch Generation"),("voice","Voice / TTS"),("avatar","AI Avatar TTS"),("speech","Universal Speech"),("library","Library"),("accounts","Accounts"),("settings","Settings")]
    for k,n in names:
        f=ttk.Frame(self.nb,padding=12); self.nb.add(f,text=n); self.pages[k]=f
    self.dashboard(); self.story_page()
    self.prompt_page("text","Text-to-Video Prompt","Describe the scene to create.")
    self.prompt_page("image","Image-to-Video Prompt","Describe the image and the motion to animate.")
    self.frames_page(); self.ingredients_page(); self.characters_page(); self.scene_page(); self.batch_page()
    self.voice_page(); self.avatar_page(); self.speech_page(); self.library_page(); self.accounts_page(); self.settings_page()
 def askkey(self):
    k=self.c.get("key","")
    if not k: messagebox.showwarning("Gemini API key","Settings میں اپنی Gemini API key درج کریں۔"); self.nb.select(self.pages["settings"])
    return k
 def ai(self,prompt,done):
    key=self.askkey()
    if not key:return
    self.stat.set("Gemini is generating…")
    def work():
     try:
      result=gemini(key,self.c.get("model","gemini-2.5-flash"),prompt)
      self.after(0,lambda:done(result)); self.after(0,lambda:self.stat.set("Ready"))
     except Exception as e:
      self.after(0,lambda:messagebox.showerror("Gemini API error",str(e))); self.after(0,lambda:self.stat.set("Error"))
    threading.Thread(target=work,daemon=True).start()
 def dashboard(self):
    p=self.pages["dash"]; ttk.Label(p,text="Production Dashboard",style="Title.TLabel").pack(anchor="w")
    ttk.Label(p,text="Story • Scenes • Prompt workspaces • Character bible • Voice • Media library • Export").pack(anchor="w",pady=8)
    for k,t in [("story","Story to Video"),("text","Text to Video"),("chars","Character Consistency"),("voice","Voice / TTS"),("batch","Batch Generation"),("library","Media Library")]:
     ttk.Button(p,text="Open "+t,command=lambda x=k:self.nb.select(self.pages[x])).pack(anchor="w",pady=4)
    self.dashmsg=tk.StringVar(value="No project opened"); ttk.Label(p,textvariable=self.dashmsg).pack(anchor="w",pady=15)
 def story_page(self):
    p=self.pages["story"]; ttk.Label(p,text="Story-to-Video",style="Title.TLabel").pack(anchor="w")
    row=ttk.Frame(p); row.pack(fill="x")
    a=ttk.Frame(row); a.pack(side="left",fill="y",padx=(0,10))
    b=ttk.Frame(row); b.pack(side="left",fill="both",expand=True)
    self.label(a,"Story title"); self.title=tk.StringVar(); ttk.Entry(a,textvariable=self.title,width=34).pack()
    self.label(a,"Word count"); self.words=tk.StringVar(value="1500"); ttk.Entry(a,textvariable=self.words).pack()
    self.label(a,"Story language"); self.lang=tk.StringVar(value="Urdu"); ttk.Combobox(a,textvariable=self.lang,values=["Urdu","Hindi","English","Roman Urdu"],state="readonly").pack()
    self.label(a,"Voice-over language"); self.vlang=tk.StringVar(value="Hindi"); ttk.Combobox(a,textvariable=self.vlang,values=["Hindi","Urdu","English","Roman Urdu"],state="readonly").pack()
    self.btns(a,[("Generate Story",self.make_story),("Next 6 Scenes",self.make_scenes)])
    self.label(b,"Story"); self.story=self.area(b,17); self.story.pack(fill="both",expand=True)
    self.label(p,"Scene batches — English video prompt followed immediately by voice-over")
    self.scenes=self.area(p,13); self.scenes.pack(fill="both",expand=True)
    self.btns(p,[("Copy Batch",lambda:self.copy(self.scenes)),("Add to Queue",self.queue_scenes),("Save Project",self.save)])
 def make_story(self):
    t=self.title.get().strip()
    if not t: messagebox.showwarning("Title","Story title لکھیں۔"); return
    q=f"Write a cinematic original story titled {t}, in {self.lang.get()}, about {self.words.get()} words. Start with a gripping 0-30 second hook; build suspense, emotional stakes, rising conflict, twist/climax and memorable ending. Use vivid simple language and consistent characters. Output story only."
    self.ai(q,lambda r:(self.story.delete("1.0","end"),self.story.insert("1.0",r),self.project.update(title=t,story=r)))
 def make_scenes(self):
    st=self.story.get("1.0","end").strip()
    if not st: messagebox.showwarning("Story","پہلے کہانی بنائیں یا paste کریں۔"); return
    old=self.scenes.get("1.0","end").strip(); n=len(re.findall(r"(?im)^SCENE\s+\d+",old))+1
    q=f"""Create exactly SIX chronological scenes, numbered from {n}. Each is a 10-second clip.
For every scene: SCENE number/title; VIDEO PROMPT (ENGLISH) with detailed character look, action, environment, camera, lighting, style and continuity; then immediately next line VOICE-OVER ({self.vlang.get()}) with matching spoken narration. Preserve story, don't invent events. Stop after six scenes.
STORY: {st}
PREVIOUS SCENES: {old[-3500:]}"""
    self.ai(q,lambda r:self.scenes.insert("end","\\n\\n"+r))
 def prompt_page(self,key,title,hint):
    p=self.pages[key]; ttk.Label(p,text=title,style="Title.TLabel").pack(anchor="w"); ttk.Label(p,text=hint).pack(anchor="w")
    self.label(p,"Describe what you need"); inp=self.area(p,12); inp.pack(fill="both",expand=True)
    out=self.area(p,12); self.label(p,"Optimized prompt"); out.pack(fill="both",expand=True)
    self.btns(p,[("Optimize with Gemini",lambda:self.ai("Create a detailed production-ready cinematic video prompt based on this description. Include subject, action, camera, movement, setting, lighting, mood, continuity and negative constraints. Preserve intent:\\n"+inp.get("1.0","end"),lambda r:(out.delete("1.0","end"),out.insert("1.0",r)))),("Copy",lambda:self.copy(out)),("Queue",lambda:self.addq(out.get("1.0","end"),key))])
 def frames_page(self):
    p=self.pages["frames"]; ttk.Label(p,text="First & Last Frame",style="Title.TLabel").pack(anchor="w")
    self.first=tk.StringVar(); self.last=tk.StringVar()
    self.label(p,"First frame file or description"); ttk.Entry(p,textvariable=self.first).pack(fill="x"); ttk.Button(p,text="Choose first image",command=lambda:self.pick(self.first)).pack(anchor="w")
    self.label(p,"Last frame file or description"); ttk.Entry(p,textvariable=self.last).pack(fill="x"); ttk.Button(p,text="Choose last image",command=lambda:self.pick(self.last)).pack(anchor="w")
    self.label(p,"Transition / movement"); self.fmotion=self.area(p,6); self.fmotion.pack(fill="x")
    self.fout=self.area(p,8); self.label(p,"Prompt"); self.fout.pack(fill="both",expand=True)
    self.btns(p,[("Build Prompt",lambda:(self.fout.delete("1.0","end"),self.fout.insert("1.0",f"Opening frame: {self.first.get()}\\nEnding frame: {self.last.get()}\\nCreate a coherent transition preserving subject identity, objects, wardrobe, lighting and spatial continuity. Motion: {self.fmotion.get('1.0','end')}"))),("Copy",lambda:self.copy(self.fout)),("Queue",lambda:self.addq(self.fout.get("1.0","end"),"frames"))])
 def ingredients_page(self):
    p=self.pages["ingredients"]; ttk.Label(p,text="Ingredients to Video",style="Title.TLabel").pack(anchor="w")
    self.label(p,"Images / ingredients, one per line"); self.ing=self.area(p,8); self.ing.pack(fill="both",expand=True)
    self.label(p,"Scene/action"); self.iact=self.area(p,5); self.iact.pack(fill="x")
    self.iout=self.area(p,8); self.label(p,"Combined prompt"); self.iout.pack(fill="both",expand=True)
    self.btns(p,[("Build",lambda:(self.iout.delete("1.0","end"),self.iout.insert("1.0","Use these visual references consistently:\\n"+self.ing.get("1.0","end")+"\\nScene/action: "+self.iact.get("1.0","end")+"\\nPreserve subject identity, scale, lighting and perspective."))),("Copy",lambda:self.copy(self.iout)),("Queue",lambda:self.addq(self.iout.get("1.0","end"),"ingredients"))])
 def characters_page(self):
    p=self.pages["chars"]; ttk.Label(p,text="Character Consistency Bible",style="Title.TLabel").pack(anchor="w")
    self.label(p,"Character name"); self.cn=tk.StringVar(); ttk.Entry(p,textvariable=self.cn).pack(fill="x")
    self.label(p,"Fixed appearance, face, hair, clothing, colors, props"); self.cd=self.area(p,6); self.cd.pack(fill="x")
    self.ct=ttk.Treeview(p,columns=("name","desc"),show="headings",height=10); self.ct.heading("name",text="Character"); self.ct.heading("desc",text="Visual identity"); self.ct.pack(fill="both",expand=True,pady=8)
    self.btns(p,[("Add Character",self.addchar),("Delete",lambda:[self.ct.delete(i) for i in self.ct.selection()]),("Make Reference Sheet Prompt",self.charprompt)])
 def addchar(self):
    n=self.cn.get().strip(); d=self.cd.get("1.0","end").strip()
    if n and d:self.ct.insert("","end",values=(n,d)); self.project.setdefault("characters",[]).append({"name":n,"description":d})
 def charprompt(self):
    chars="\\n".join(str(self.ct.item(i,"values")) for i in self.ct.get_children())
    self.ai("Create a character turnaround reference sheet prompt (front, side, back, expressions), maintaining exact identity and costume. Characters:\\n"+chars,lambda r:messagebox.showinfo("Reference prompt",r[:5000]))
 def scene_page(self):
    p=self.pages["scene"]; ttk.Label(p,text="Scene Builder",style="Title.TLabel").pack(anchor="w")
    self.label(p,"Scene action / dialogue"); self.sa=self.area(p,7); self.sa.pack(fill="both",expand=True)
    self.label(p,"Location, time, lighting and mood"); self.ss=self.area(p,4); self.ss.pack(fill="x")
    self.label(p,"Camera style"); self.cam=tk.StringVar(value="Cinematic 16:9"); ttk.Entry(p,textvariable=self.cam).pack(fill="x")
    self.sout=self.area(p,8); self.label(p,"Built prompt"); self.sout.pack(fill="both",expand=True)
    self.btns(p,[("Build",lambda:(self.sout.delete("1.0","end"),self.sout.insert("1.0",f"Action/dialogue: {self.sa.get('1.0','end')}\\nSetting: {self.ss.get('1.0','end')}\\nCamera: {self.cam.get()}\\nMaintain character continuity; no unwanted text or watermark."))),("Enhance with Gemini",lambda:self.ai("Expand into detailed 10-second cinematic video prompt; preserve facts:\\n"+self.sout.get("1.0","end"),lambda r:(self.sout.delete("1.0","end"),self.sout.insert("1.0",r)))),("Queue",lambda:self.addq(self.sout.get("1.0","end"),"scene"))])
 def batch_page(self):
    p=self.pages["batch"]; ttk.Label(p,text="Batch Generation & Prompt Queue",style="Title.TLabel").pack(anchor="w")
    self.label(p,"Paste prompts separated by a line containing ---"); self.bin=self.area(p,8); self.bin.pack(fill="x")
    self.qt=ttk.Treeview(p,columns=("prompt","type","status"),show="headings",height=14)
    for c,t,w in [("prompt","Prompt preview",600),("type","Type",150),("status","Status",100)]:self.qt.heading(c,text=t);self.qt.column(c,width=w)
    self.qt.pack(fill="both",expand=True,pady=8)
    self.btns(p,[("Split & Add",self.splitq),("Mark Done",self.doneq),("Remove",lambda:[self.qt.delete(i) for i in self.qt.selection()]),("Export TXT",self.exportq)])
 def addq(self,text,kind):
    if text.strip():self.queue.append((text.strip(),kind));self.qt.insert("","end",values=(text.strip()[:90],kind,"Queued"))
 def splitq(self):
    for x in re.split(r"(?m)^\s*---\s*$",self.bin.get("1.0","end")):self.addq(x,"batch")
 def queue_scenes(self):
    for x in re.split(r"(?im)(?=^SCENE\s+\d+)",self.scenes.get("1.0","end")):self.addq(x,"story scene")
 def doneq(self):
    for i in self.qt.selection():
     v=list(self.qt.item(i,"values"));v[2]="Done";self.qt.item(i,values=v)
 def exportq(self):
    f=filedialog.asksaveasfilename(defaultextension=".txt")
    if f:Path(f).write_text("\\n\\n---\\n\\n".join(x[0] for x in self.queue),encoding="utf-8")
 def voice_page(self):
    p=self.pages["voice"]; ttk.Label(p,text="Gemini Voice / TTS",style="Title.TLabel").pack(anchor="w")
    self.label(p,"Text to speak"); self.vtext=self.area(p,13); self.vtext.pack(fill="both",expand=True)
    self.label(p,"Voice"); self.voice=tk.StringVar(value="Kore"); ttk.Combobox(p,textvariable=self.voice,values=["Kore","Puck","Charon","Fenrir","Aoede","Leda","Orus","Zephyr"],state="readonly").pack(anchor="w")
    self.btns(p,[("Generate WAV",self.make_voice),("Save Text",self.save_vtext)])
    self.vstatus=tk.StringVar(value="No audio yet"); ttk.Label(p,textvariable=self.vstatus).pack(anchor="w")
 def make_voice(self):
    key=self.askkey(); text=self.vtext.get("1.0","end").strip()
    if not key or not text:return
    self.stat.set("Generating speech…")
    def work():
     try:
      path=tts(key,text,self.voice.get()); self.after(0,lambda:self.vstatus.set(str(path))); self.after(0,lambda:messagebox.showinfo("Audio ready",str(path))); self.after(0,lambda:self.stat.set("Ready"))
     except Exception as e:self.after(0,lambda:messagebox.showerror("TTS",str(e))); self.after(0,lambda:self.stat.set("Error"))
    threading.Thread(target=work,daemon=True).start()
 def save_vtext(self):
    f=filedialog.asksaveasfilename(defaultextension=".txt")
    if f:Path(f).write_text(self.vtext.get("1.0","end"),encoding="utf-8")
 def avatar_page(self):
    p=self.pages["avatar"]; ttk.Label(p,text="AI Avatar TTS Workspace",style="Title.TLabel").pack(anchor="w")
    self.label(p,"Avatar appearance / reference"); self.avdesc=self.area(p,5); self.avdesc.pack(fill="x")
    self.label(p,"Spoken script"); self.avscript=self.area(p,8); self.avscript.pack(fill="both",expand=True)
    self.avout=self.area(p,6); self.label(p,"Avatar prompt"); self.avout.pack(fill="both",expand=True)
    self.btns(p,[("Build Avatar Prompt",lambda:(self.avout.delete("1.0","end"),self.avout.insert("1.0","Talking avatar identity: "+self.avdesc.get("1.0","end")+"\\nSpeak naturally with accurate lip-sync, expressive face and eye contact. Script:\\n"+self.avscript.get("1.0","end")))),("Send script to Voice",lambda:(self.vtext.delete("1.0","end"),self.vtext.insert("1.0",self.avscript.get("1.0","end")),self.nb.select(self.pages["voice"])))])
 def speech_page(self):
    p=self.pages["speech"]; ttk.Label(p,text="Universal Speech",style="Title.TLabel").pack(anchor="w")
    self.label(p,"Text"); self.sptext=self.area(p,12); self.sptext.pack(fill="both",expand=True)
    self.label(p,"Voice direction"); self.spdir=tk.StringVar(value="Warm, clear narration"); ttk.Entry(p,textvariable=self.spdir).pack(fill="x")
    self.btns(p,[("Prepare Speech Prompt",lambda:messagebox.showinfo("Speech",self.spdir.get()+"\\n"+self.sptext.get("1.0","end"))),("Send to TTS",lambda:(self.vtext.delete("1.0","end"),self.vtext.insert("1.0",self.sptext.get("1.0","end")),self.nb.select(self.pages["voice"])))])
 def library_page(self):
    p=self.pages["library"]; ttk.Label(p,text="Media Library",style="Title.TLabel").pack(anchor="w")
    self.lt=ttk.Treeview(p,columns=("name","path"),show="headings",height=18);self.lt.heading("name",text="File");self.lt.heading("path",text="Location");self.lt.pack(fill="both",expand=True,pady=8)
    self.btns(p,[("Import Media",self.import_media),("Open Selected",self.openmedia),("Refresh",self.refreshlib),("Merge Videos (FFmpeg)",self.merge)])
    self.refreshlib()
 def refreshlib(self):
    if not hasattr(self,"lt"):return
    for i in self.lt.get_children():self.lt.delete(i)
    for f in LIB.iterdir():
     if f.is_file():self.lt.insert("","end",values=(f.name,str(f)))
 def import_media(self):
    for x in filedialog.askopenfilenames():
     src=Path(x);dst=LIB/src.name
     if dst.exists():dst=LIB/f"{src.stem}_{int(time.time())}{src.suffix}"
     shutil.copy2(src,dst)
    self.refreshlib()
 def openmedia(self):
    for i in self.lt.selection():
     p=self.lt.item(i,"values")[1]
     try: __import__("os").startfile(p)
     except: webbrowser.open(Path(p).as_uri())
 def merge(self):
    ff=shutil.which("ffmpeg")
    if not ff:messagebox.showwarning("FFmpeg missing","Video merge کے لیے FFmpeg انسٹال کرکے PATH میں شامل کریں۔");return
    files=filedialog.askopenfilenames(filetypes=[("Video","*.mp4 *.mov *.mkv")])
    if len(files)<2:return
    lst=LIB/"concat.txt";lst.write_text("\\n".join("file '"+str(Path(x).resolve())+"'" for x in files),encoding="utf-8")
    out=filedialog.asksaveasfilename(defaultextension=".mp4")
    if out:
     try:subprocess.run([ff,"-f","concat","-safe","0","-i",str(lst),"-c","copy",out],check=True,capture_output=True);messagebox.showinfo("Done",out)
     except Exception as e:messagebox.showerror("Merge error",str(e))
 def accounts_page(self):
    p=self.pages["accounts"]; ttk.Label(p,text="Accounts & Platforms",style="Title.TLabel").pack(anchor="w")
    ttk.Label(p,text="Web platforms open in your browser. Sign in yourself; the app does not handle passwords or automate Flow.").pack(anchor="w",pady=8)
    for n,u in [("Google Flow","https://labs.google/fx/tools/flow"),("YouTube Studio","https://studio.youtube.com"),("Google AI Studio","https://aistudio.google.com/apikey"),("Gemini","https://gemini.google.com")]:
     ttk.Button(p,text="Open "+n,command=lambda x=u:webbrowser.open(x)).pack(anchor="w",pady=5)
 def settings_page(self):
    p=self.pages["settings"]; ttk.Label(p,text="Settings & API",style="Title.TLabel").pack(anchor="w")
    self.label(p,"Gemini API Key"); self.key=tk.StringVar(value=self.c.get("key","")); ttk.Entry(p,textvariable=self.key,show="*").pack(fill="x")
    self.label(p,"Gemini text model"); self.model=tk.StringVar(value=self.c.get("model","gemini-2.5-flash")); ttk.Entry(p,textvariable=self.model).pack(fill="x")
    self.label(p,"Google Flow URL"); self.flowurl=tk.StringVar(value=self.c.get("flow","https://labs.google/fx/tools/flow")); ttk.Entry(p,textvariable=self.flowurl).pack(fill="x")
    self.btns(p,[("Save Settings",self.savesettings),("Test Gemini",lambda:self.ai("Reply only: Connection successful.",lambda r:messagebox.showinfo("Test",r))),("Get API Key",lambda:webbrowser.open("https://aistudio.google.com/apikey"))])
    ttk.Label(p,text="API key is stored in your Windows user profile. Never share settings.json. API usage may incur charges.").pack(anchor="w",pady=12)
 def savesettings(self):
    self.c={"key":self.key.get().strip(),"model":self.model.get().strip(),"flow":self.flowurl.get().strip()};savecfg(self.c);messagebox.showinfo("Saved","Settings saved locally.")
 def flow(self):webbrowser.open(self.c.get("flow","https://labs.google/fx/tools/flow"))
 def pick(self,var):
    f=filedialog.askopenfilename()
    if f:var.set(f)
 def copy(self,w):self.clipboard_clear();self.clipboard_append(w.get("1.0","end").strip());self.stat.set("Copied")
 def new(self):
    if messagebox.askyesno("New","Discard current unsaved work?"):
     self.project={"title":"Untitled","story":"","scenes":"","characters":[],"assets":[]};self.story.delete("1.0","end");self.scenes.delete("1.0","end");self.title.set("");self.path=None
 def save(self):
    self.project.update(title=self.title.get() or "Untitled",story=self.story.get("1.0","end").strip(),scenes=self.scenes.get("1.0","end").strip())
    f=self.path or filedialog.asksaveasfilename(initialdir=PROJECTS,defaultextension=".json",filetypes=[("Project","*.json")])
    if f:self.path=f;Path(f).write_text(json.dumps(self.project,ensure_ascii=False,indent=2),encoding="utf-8");self.dashmsg.set("Saved: "+f);self.stat.set("Saved")
 def open_project(self):
    f=filedialog.askopenfilename(initialdir=PROJECTS,filetypes=[("Project","*.json")])
    if not f:return
    self.project=json.loads(Path(f).read_text(encoding="utf-8"));self.path=f;self.title.set(self.project.get("title",""));self.story.delete("1.0","end");self.story.insert("1.0",self.project.get("story",""));self.scenes.delete("1.0","end");self.scenes.insert("1.0",self.project.get("scenes",""));self.dashmsg.set("Opened: "+f)
 def export(self):
    self.save()
    if not self.path:return
    d=filedialog.askdirectory()
    if d:
     o=Path(d)/Path(self.path).stem;o.mkdir(exist_ok=True)
     (o/"project.json").write_text(json.dumps(self.project,ensure_ascii=False,indent=2),encoding="utf-8")
     (o/"story.txt").write_text(self.project.get("story",""),encoding="utf-8");(o/"scenes.txt").write_text(self.project.get("scenes",""),encoding="utf-8")
     (o/"queue.txt").write_text("\\n\\n---\\n\\n".join(x[0] for x in self.queue),encoding="utf-8");messagebox.showinfo("Exported",str(o))
if __name__=="__main__": App().mainloop()
