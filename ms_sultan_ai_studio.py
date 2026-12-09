import json
import os
import threading
import urllib.request
import urllib.error
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

APP_NAME = "MS Sultan AI Studio"
GEMINI_MODEL = "gemini-2.5-flash"
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"
FLOW_URL = "https://labs.google/fx/tools/flow"

MASTER_RULES = """
Preserve the supplied story faithfully. Do not invent events, characters, dialogue, or facts.
Maintain continuity of character appearance, clothing, age, props, locations, lighting, and visual style.
Use cinematic, production-ready language. Every video scene is exactly 10 seconds.
For each scene, write the English VIDEO PROMPT first, immediately followed by the matching Hindi VOICE-OVER in Devanagari.
Generate exactly 6 scenes per batch, except the final batch may contain fewer. Keep scene numbering continuous.
"""

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"{APP_NAME} v0.2")
        self.geometry("1050x780")
        self.minsize(760, 600)
        self.configure(bg="#101827")
        self.story = ""
        self.output_text = ""
        self.batch_number = 1
        self._build_ui()

    def _build_ui(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure("TFrame", background="#101827")
        style.configure("TLabel", background="#101827", foreground="#edf2f7")
        style.configure("TButton", padding=7)
        style.configure("TLabelframe", background="#101827", foreground="#f4c95d")
        style.configure("TLabelframe.Label", background="#101827", foreground="#f4c95d")

        header = tk.Frame(self, bg="#17243a", padx=16, pady=12)
        header.pack(fill="x")
        tk.Label(header, text="MS SULTAN AI STUDIO", bg="#17243a", fg="#f4c95d",
                 font=("Segoe UI", 18, "bold")).pack(anchor="w")
        tk.Label(header, text="Story → 10-second scenes → English Flow prompts + Hindi voice-over",
                 bg="#17243a", fg="#d8e1ee", font=("Segoe UI", 10)).pack(anchor="w")

        main = tk.Frame(self, bg="#101827", padx=12, pady=10)
        main.pack(fill="both", expand=True)

        settings = ttk.LabelFrame(main, text="1. AI setup")
        settings.pack(fill="x", pady=(0, 8))
        row = tk.Frame(settings, bg="#101827")
        row.pack(fill="x", padx=8, pady=8)
        tk.Label(row, text="Gemini API key:", bg="#101827", fg="#edf2f7").pack(side="left")
        self.key_var = tk.StringVar()
        self.key_entry = ttk.Entry(row, textvariable=self.key_var, show="*", width=42)
        self.key_entry.pack(side="left", padx=8)
        tk.Button(row, text="Save key locally", command=self.save_key,
                  bg="#263852", fg="white").pack(side="left", padx=4)
        tk.Button(row, text="Clear key", command=self.clear_key,
                  bg="#263852", fg="white").pack(side="left", padx=4)
        tk.Label(settings, text="Gemini creates the story, scene prompts and voice-over. Google Flow is used separately for video generation.",
                 bg="#101827", fg="#aab8ca", wraplength=900, justify="left").pack(anchor="w", padx=10, pady=(0, 8))
        self.load_key()

        story_box = ttk.LabelFrame(main, text="2. Story input")
        story_box.pack(fill="both", expand=True, pady=(0, 8))
        opts = tk.Frame(story_box, bg="#101827")
        opts.pack(fill="x", padx=8, pady=6)
        tk.Label(opts, text="Title/topic:", bg="#101827", fg="#edf2f7").pack(side="left")
        self.title_var = tk.StringVar()
        ttk.Entry(opts, textvariable=self.title_var, width=34).pack(side="left", padx=6)
        tk.Label(opts, text="Word count:", bg="#101827", fg="#edf2f7").pack(side="left", padx=(12, 0))
        self.words_var = tk.StringVar(value="1500")
        ttk.Entry(opts, textvariable=self.words_var, width=8).pack(side="left", padx=6)
        tk.Label(opts, text="Story language:", bg="#101827", fg="#edf2f7").pack(side="left", padx=(12, 0))
        self.lang_var = tk.StringVar(value="Urdu")
        ttk.Combobox(opts, textvariable=self.lang_var, values=["Urdu", "Hindi", "English", "Roman Urdu"],
                     width=12, state="readonly").pack(side="left", padx=6)

        self.story_box = tk.Text(story_box, height=10, wrap="word", bg="#0b1220", fg="#edf2f7",
                                 insertbackground="white", font=("Segoe UI", 10))
        self.story_box.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        actions = tk.Frame(main, bg="#101827")
        actions.pack(fill="x", pady=(0, 8))
        tk.Button(actions, text="Generate complete story", command=lambda: self.run_ai("story"),
                  bg="#f4c95d", fg="#101010", font=("Segoe UI", 9, "bold")).pack(side="left", padx=3)
        tk.Button(actions, text="Generate next 6 scenes + voice-over", command=lambda: self.run_ai("scenes"),
                  bg="#f4c95d", fg="#101010", font=("Segoe UI", 9, "bold")).pack(side="left", padx=3)
        tk.Button(actions, text="Open Google Flow", command=self.open_flow,
                  bg="#263852", fg="white").pack(side="left", padx=3)
        tk.Button(actions, text="Save project", command=self.save_project,
                  bg="#263852", fg="white").pack(side="left", padx=3)
        tk.Button(actions, text="Export output TXT", command=self.export_output,
                  bg="#263852", fg="white").pack(side="left", padx=3)

        result_box = ttk.LabelFrame(main, text="3. Generated scenes / output")
        result_box.pack(fill="both", expand=True)
        self.result_box = tk.Text(result_box, height=12, wrap="word", bg="#0b1220", fg="#e8eef7",
                                  insertbackground="white", font=("Segoe UI", 10))
        self.result_box.pack(fill="both", expand=True, padx=8, pady=8)

        self.status = tk.StringVar(value="Ready. Add a Gemini API key to generate story and scenes.")
        tk.Label(main, textvariable=self.status, bg="#101827", fg="#f4c95d",
                 anchor="w").pack(fill="x", pady=(6, 0))

    def load_key(self):
        try:
            p = os.path.join(os.path.expanduser("~"), ".ms_sultan_ai_studio_key")
            if os.path.exists(p):
                with open(p, "r", encoding="utf-8") as f:
                    self.key_var.set(f.read().strip())
        except Exception:
            pass

    def save_key(self):
        key = self.key_var.get().strip()
        if not key:
            messagebox.showwarning(APP_NAME, "پہلے Gemini API key درج کریں۔")
            return
        try:
            p = os.path.join(os.path.expanduser("~"), ".ms_sultan_ai_studio_key")
            with open(p, "w", encoding="utf-8") as f:
                f.write(key)
            messagebox.showinfo(APP_NAME, "API key آپ کے Windows user folder میں محفوظ ہوگئی۔")
        except Exception as e:
            messagebox.showerror(APP_NAME, str(e))

    def clear_key(self):
        self.key_var.set("")
        p = os.path.join(os.path.expanduser("~"), ".ms_sultan_ai_studio_key")
        try:
            if os.path.exists(p):
                os.remove(p)
        except Exception:
            pass
        self.status.set("Saved API key cleared.")

    def prompt_for(self, stage):
        story = self.story_box.get("1.0", "end").strip()
        if stage == "story":
            title = self.title_var.get().strip()
            words = self.words_var.get().strip()
            if not title or not words.isdigit():
                raise ValueError("عنوان اور درست word count درج کریں۔")
            return (f"Write an original, engaging story titled '{title}' in {self.lang_var.get()}, "
                    f"approximately {words} words. Start with a powerful 0–30 second hook, build suspense, "
                    f"emotion, rising conflict, a climax/twist and a memorable ending. Return the story only. "
                    + MASTER_RULES)
        if not story:
            raise ValueError("پہلے Story والے خانے میں مکمل کہانی درج کریں۔")
        return (f"Create batch {self.batch_number}: exactly 6 chronological video scenes from the story below "
                f"(the final batch may contain fewer only if the story has ended). Each scene is exactly 10 seconds. "
                f"For EVERY scene, provide: SCENE number and duration; detailed cinematic VIDEO PROMPT in English; "
                f"then immediately provide the matching VOICE-OVER in Hindi (Devanagari). Voice-over should fit "
                f"the 10-second scene. Include camera movement, subject action, setting, lighting, atmosphere, "
                f"sound effects/music cues where useful, and continuity details. Do not summarize multiple scenes "
                f"into one. After the six scenes, ask whether to continue with the next six. "
                f"{MASTER_RULES}\n\nSTORY:\n{story}")

    def run_ai(self, stage):
        key = self.key_var.get().strip()
        if not key:
            messagebox.showwarning(APP_NAME, "پہلے Google Gemini API key درج کریں۔")
            return
        try:
            prompt = self.prompt_for(stage)
        except Exception as e:
            messagebox.showwarning(APP_NAME, str(e))
            return
        self.status.set("Gemini is generating. Please wait...")
        threading.Thread(target=self._api_worker, args=(key, prompt, stage), daemon=True).start()

    def _api_worker(self, key, prompt, stage):
        try:
            payload = {"contents": [{"parts": [{"text": prompt}]}],
                       "generationConfig": {"temperature": 0.7}}
            req = urllib.request.Request(
                GEMINI_URL + "?key=" + key,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST")
            with urllib.request.urlopen(req, timeout=180) as response:
                data = json.loads(response.read().decode("utf-8"))
            answer = "\n".join(
                part.get("text", "") for part in data["candidates"][0]["content"]["parts"]
                if part.get("text")
            ).strip()
            if not answer:
                raise RuntimeError("Gemini نے خالی جواب دیا۔")
            self.after(0, self._show_result, answer, stage)
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", errors="replace")
            self.after(0, self._show_error, f"API HTTP {e.code}: {detail[:1200]}")
        except Exception as e:
            self.after(0, self._show_error, str(e))

    def _show_result(self, answer, stage):
        self.output_text = answer
        self.result_box.delete("1.0", "end")
        self.result_box.insert("1.0", answer)
        if stage == "story":
            self.story_box.delete("1.0", "end")
            self.story_box.insert("1.0", answer)
            self.batch_number = 1
        else:
            self.batch_number += 1
        self.status.set("Generation completed. Copy/export prompts, then open Google Flow and use them manually.")

    def _show_error(self, error):
        self.status.set("Generation failed.")
        messagebox.showerror(APP_NAME, error)

    def open_flow(self):
        import webbrowser
        webbrowser.open(FLOW_URL)

    def save_project(self):
        path = filedialog.asksaveasfilename(defaultextension=".json",
                    filetypes=[("MS Sultan project", "*.json")], initialfile="MS_Sultan_Project.json")
        if not path:
            return
        data = {"title": self.title_var.get(), "word_count": self.words_var.get(),
                "language": self.lang_var.get(), "story": self.story_box.get("1.0", "end").strip(),
                "output": self.result_box.get("1.0", "end").strip(), "batch_number": self.batch_number}
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        self.status.set("Project saved.")

    def export_output(self):
        content = self.result_box.get("1.0", "end").strip()
        if not content:
            messagebox.showinfo(APP_NAME, "Export کرنے کے لیے ابھی کوئی output موجود نہیں۔")
            return
        path = filedialog.asksaveasfilename(defaultextension=".txt",
                    filetypes=[("Text file", "*.txt")], initialfile="MS_Sultan_Scenes.txt")
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            self.status.set("Output exported.")

if __name__ == "__main__":
    App().mainloop()
