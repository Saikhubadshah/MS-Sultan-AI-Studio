import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import json, os, urllib.request

APP_NAME = 'MS Sultan AI Studio'

class Studio(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME)
        self.geometry('1120x720')
        self.minsize(850, 560)
        self.configure(bg='#101522')
        self.api_key = ''
        self.model = 'gemini-2.0-flash'
        self.project = {'title':'Untitled Project','story':'','scenes':[]}
        self._style()
        self._layout()

    def _style(self):
        s=ttk.Style(self); s.theme_use('clam')
        s.configure('TFrame',background='#101522')
        s.configure('TLabel',background='#101522',foreground='#e8edf7',font=('Segoe UI',10))
        s.configure('Title.TLabel',font=('Segoe UI',22,'bold'),foreground='#ffffff')
        s.configure('TButton',font=('Segoe UI',10),padding=8)
        s.configure('TNotebook',background='#101522',borderwidth=0)
        s.configure('TNotebook.Tab',padding=(14,8),font=('Segoe UI',10))

    def _layout(self):
        top=ttk.Frame(self,padding=16); top.pack(fill='x')
        ttk.Label(top,text='MS SULTAN AI STUDIO',style='Title.TLabel').pack(side='left')
        ttk.Label(top,text='Story • Scenes • Prompts • Project Library').pack(side='right',pady=8)
        body=ttk.Frame(self,padding=(14,0,14,14)); body.pack(fill='both',expand=True)
        side=ttk.Frame(body,width=190); side.pack(side='left',fill='y',padx=(0,12)); side.pack_propagate(False)
        ttk.Label(side,text='WORKSPACE',font=('Segoe UI',10,'bold')).pack(anchor='w',pady=(8,12))
        for label,tab in [('Overview',0),('Story to Video',1),('Video Prompt Studio',2),('Prompt Queue',3),('Library / Export',4),('Settings',5)]:
            ttk.Button(side,text=label,command=lambda t=tab:self.tabs.select(t)).pack(fill='x',pady=4)
        self.tabs=ttk.Notebook(body); self.tabs.pack(side='left',fill='both',expand=True)
        self.pages=[]
        for name in ['Overview','Story to Video','Video Prompt Studio','Prompt Queue','Library / Export','Settings']:
            f=ttk.Frame(self.tabs,padding=16); self.tabs.add(f,text=name); self.pages.append(f)
        self._overview(); self._story(); self._prompts(); self._queue(); self._library(); self._settings()

    def _overview(self):
        f=self.pages[0]
        ttk.Label(f,text='Welcome to MS Sultan AI Studio',style='Title.TLabel').pack(anchor='w',pady=(10,8))
        ttk.Label(f,text='Create a story, turn it into scenes, prepare cinematic prompts, and export your production package.').pack(anchor='w',pady=4)
        cards=ttk.Frame(f); cards.pack(fill='x',pady=25)
        for title,desc in [('Story to Video','Generate scene-by-scene production plans'),('Video Prompt Studio','Prepare prompts for Google Flow and other tools'),('Project Library','Save and export your work')]:
            box=ttk.LabelFrame(cards,text=title,padding=16); box.pack(side='left',fill='both',expand=True,padx=6)
            ttk.Label(box,text=desc,wraplength=180).pack(anchor='w')
        ttk.Label(f,text='Note: This app prepares prompts and project files. It does not directly render videos inside Google Flow.').pack(anchor='w',pady=12)

    def _story(self):
        f=self.pages[1]
        ttk.Label(f,text='STORY TO VIDEO',style='Title.TLabel').pack(anchor='w',pady=(0,10))
        row=ttk.Frame(f); row.pack(fill='x')
        ttk.Label(row,text='Story title:').pack(side='left')
        self.title_var=tk.StringVar(value='My Story'); ttk.Entry(row,textvariable=self.title_var).pack(side='left',fill='x',expand=True,padx=8)
        ttk.Label(f,text='Paste your complete story:').pack(anchor='w',pady=(12,4))
        self.story_text=tk.Text(f,height=12,wrap='word',bg='#1b2435',fg='white',insertbackground='white',relief='flat',font=('Segoe UI',10)); self.story_text.pack(fill='both',expand=True)
        controls=ttk.Frame(f); controls.pack(fill='x',pady=10)
        ttk.Label(controls,text='Voiceover language:').pack(side='left')
        self.lang=tk.StringVar(value='Hindi'); ttk.Combobox(controls,textvariable=self.lang,values=['Hindi','Urdu','English'],state='readonly',width=12).pack(side='left',padx=6)
        ttk.Button(controls,text='Generate Scenes with Gemini',command=self.generate).pack(side='right')
        ttk.Button(controls,text='Split Story Locally',command=self.split_local).pack(side='right',padx=8)

    def _prompts(self):
        f=self.pages[2]
        ttk.Label(f,text='VIDEO PROMPT STUDIO',style='Title.TLabel').pack(anchor='w',pady=(0,10))
        self.prompt_type=tk.StringVar(value='Text-to-Video')
        ttk.Combobox(f,textvariable=self.prompt_type,values=['Text-to-Video','Image-to-Video','First & Last Frame','Ingredients to Video','Character Consistency','Scene Builder'],state='readonly').pack(anchor='w',pady=5)
        ttk.Label(f,text='Describe the shot, character, action, camera, lighting and style:').pack(anchor='w',pady=(10,4))
        self.prompt_text=tk.Text(f,height=13,wrap='word',bg='#1b2435',fg='white',insertbackground='white',relief='flat'); self.prompt_text.pack(fill='both',expand=True)
        ttk.Button(f,text='Add Prompt to Queue',command=self.add_prompt).pack(anchor='e',pady=10)

    def _queue(self):
        f=self.pages[3]
        ttk.Label(f,text='PROMPT QUEUE',style='Title.TLabel').pack(anchor='w',pady=(0,10))
        self.queue_list=tk.Listbox(f,bg='#1b2435',fg='white',selectbackground='#315b9b',relief='flat'); self.queue_list.pack(fill='both',expand=True)
        bar=ttk.Frame(f); bar.pack(fill='x',pady=8)
        ttk.Button(bar,text='Copy Selected',command=self.copy_selected).pack(side='left')
        ttk.Button(bar,text='Remove Selected',command=self.remove_selected).pack(side='left',padx=8)

    def _library(self):
        f=self.pages[4]
        ttk.Label(f,text='PROJECT LIBRARY & EXPORT',style='Title.TLabel').pack(anchor='w',pady=(0,10))
        ttk.Label(f,text='Save your current project as JSON or export scenes and prompts as a text file.').pack(anchor='w',pady=5)
        ttk.Button(f,text='Save Project (JSON)',command=self.save_json).pack(anchor='w',pady=8)
        ttk.Button(f,text='Export Production Package (TXT)',command=self.export_txt).pack(anchor='w',pady=8)
        ttk.Button(f,text='Import Project (JSON)',command=self.import_json).pack(anchor='w',pady=8)

    def _settings(self):
        f=self.pages[5]
        ttk.Label(f,text='SETTINGS',style='Title.TLabel').pack(anchor='w',pady=(0,10))
        ttk.Label(f,text='Google Gemini API key:').pack(anchor='w')
        self.key_var=tk.StringVar(); ttk.Entry(f,textvariable=self.key_var,show='*',width=65).pack(anchor='w',pady=5)
        ttk.Label(f,text='Gemini model:').pack(anchor='w',pady=(10,0))
        self.model_var=tk.StringVar(value='gemini-2.0-flash'); ttk.Entry(f,textvariable=self.model_var,width=40).pack(anchor='w',pady=5)
        ttk.Button(f,text='Save Settings',command=self.save_settings).pack(anchor='w',pady=8)
        ttk.Label(f,text='API key is kept in this running app session; do not share it or paste it into public GitHub code.').pack(anchor='w',pady=8)

    def save_settings(self):
        self.api_key=self.key_var.get().strip(); self.model=self.model_var.get().strip() or 'gemini-2.0-flash'
        messagebox.showinfo('Settings','Settings saved for this session.')

    def generate(self):
        story=self.story_text.get('1.0','end').strip()
        if not story: messagebox.showwarning('Missing story','Please paste a story first.'); return
        if not self.api_key:
            messagebox.showwarning('API key required','Open Settings and enter your Gemini API key, or use Split Story Locally.'); return
        self.save_project_data(story)
        prompt=f'''Convert this story into a video production plan. Return 6 scenes per batch. For every scene include: Scene number, concise visual description, detailed cinematic English video prompt, and a {self.lang.get()} voiceover directly below that scene. Preserve the story order, characters and meaning. Do not invent major plot events. Story title: {self.title_var.get()}\n\nSTORY:\n{story}'''
        try:
            url=f'https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}'
            data={'contents':[{'parts':[{'text':prompt}]}]}
            req=urllib.request.Request(url,data=json.dumps(data).encode(),headers={'Content-Type':'application/json'},method='POST')
            with urllib.request.urlopen(req,timeout=90) as r: result=json.loads(r.read().decode())
            output=result['candidates'][0]['content']['parts'][0]['text']
            self.queue_list.insert('end',output)
            messagebox.showinfo('Generated','Scene plan generated and added to Prompt Queue.')
            self.tabs.select(3)
        except Exception as e: messagebox.showerror('Gemini error',str(e))

    def split_local(self):
        story=self.story_text.get('1.0','end').strip()
        if not story: messagebox.showwarning('Missing story','Please paste a story first.'); return
        import re
        parts=[x.strip() for x in re.split(r'(?<=[.!?۔])\s+',story) if x.strip()]
        scenes=[]
        for i in range(0,len(parts),3):
            chunk=' '.join(parts[i:i+3]); n=len(scenes)+1
            scenes.append(f'SCENE {n}\nVisual: Show this story moment clearly and maintain character consistency.\nEnglish video prompt: Cinematic realistic shot of: {chunk}. Detailed environment, expressive characters, natural movement, dramatic lighting, smooth camera movement, high detail.\n{self.lang.get()} voiceover: {chunk}')
        self.queue_list.insert('end','\n\n'.join(scenes)); self.save_project_data(story)
        self.tabs.select(3); messagebox.showinfo('Done',f'{len(scenes)} scene prompts created locally. Add a Gemini key for richer generation.')

    def add_prompt(self):
        p=self.prompt_text.get('1.0','end').strip()
        if p: self.queue_list.insert('end',f'[{self.prompt_type.get()}]\n{p}')
        else: messagebox.showwarning('Empty prompt','Write a prompt first.')

    def copy_selected(self):
        sel=self.queue_list.curselection()
        if not sel: return
        self.clipboard_clear(); self.clipboard_append(self.queue_list.get(sel[0])); messagebox.showinfo('Copied','Selected item copied.')

    def remove_selected(self):
        sel=self.queue_list.curselection()
        if sel: self.queue_list.delete(sel[0])

    def save_project_data(self,story=None):
        self.project['title']=self.title_var.get()
        self.project['story']=story if story is not None else self.story_text.get('1.0','end').strip()
        self.project['scenes']=[self.queue_list.get(i) for i in range(self.queue_list.size())]

    def save_json(self):
        self.save_project_data(); path=filedialog.asksaveasfilename(defaultextension='.json',filetypes=[('JSON','*.json')])
        if path:
            with open(path,'w',encoding='utf-8') as f: json.dump(self.project,f,ensure_ascii=False,indent=2)
            messagebox.showinfo('Saved','Project saved successfully.')

    def export_txt(self):
        self.save_project_data(); path=filedialog.asksaveasfilename(defaultextension='.txt',filetypes=[('Text','*.txt')])
        if path:
            with open(path,'w',encoding='utf-8') as f:
                f.write(self.project['title']+'\n\n'+self.project['story']+'\n\n'+'\n\n'.join(self.project['scenes']))
            messagebox.showinfo('Exported','Production package exported.')

    def import_json(self):
        path=filedialog.askopenfilename(filetypes=[('JSON','*.json')])
        if path:
            try:
                with open(path,encoding='utf-8') as f: self.project=json.load(f)
                self.title_var.set(self.project.get('title','Untitled'))
                self.story_text.delete('1.0','end'); self.story_text.insert('1.0',self.project.get('story',''))
                self.queue_list.delete(0,'end')
                for x in self.project.get('scenes',[]): self.queue_list.insert('end',x)
                messagebox.showinfo('Imported','Project imported successfully.')
            except Exception as e: messagebox.showerror('Import error',str(e))

if __name__=='__main__':
    Studio().mainloop()
