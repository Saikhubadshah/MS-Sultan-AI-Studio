import json
import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import webbrowser
from pathlib import Path

APP_NAME = "MS Sultan AI Studio"
FLOW_URL = "https://labs.google/fx/tools/flow"

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME)
        self.geometry("1000x680")
        self.minsize(820, 560)
        self.configure(bg="#10131b")
        self.project_path = None
        self.prompts = []
        self._style()
        self._build()

    def _style(self):
        s = ttk.Style(self)
        try:
            s.theme_use("clam")
        except tk.TclError:
            pass
        s.configure("TFrame", background="#10131b")
        s.configure("Panel.TFrame", background="#191f2b")
        s.configure("TLabel", background="#10131b", foreground="#e8edf7", font=("Segoe UI", 10))
        s.configure("Title.TLabel", font=("Segoe UI Semibold", 19), foreground="#ffffff")
        s.configure("Sub.TLabel", foreground="#9eabc1")
        s.configure("TButton", font=("Segoe UI Semibold", 10), padding=8)
        s.configure("Accent.TButton", background="#635bff", foreground="white")
        s.map("Accent.TButton", background=[("active", "#5149e8")])
        s.configure("Treeview", background="#191f2b", fieldbackground="#191f2b",
                    foreground="#e8edf7", rowheight=28, borderwidth=0)
        s.configure("Treeview.Heading", background="#252d3c", foreground="#dce5f5",
                    font=("Segoe UI Semibold", 9))

    def _build(self):
        header = ttk.Frame(self, padding=(20, 16))
        header.pack(fill="x")
        ttk.Label(header, text="MS Sultan AI Studio", style="Title.TLabel").pack(side="left")
        ttk.Label(header, text="Windows Flow Companion • Starter Edition", style="Sub.TLabel").pack(side="left", padx=16)
        ttk.Button(header, text="Open Google Flow", style="Accent.TButton",
                   command=lambda: webbrowser.open(FLOW_URL)).pack(side="right")

        body = ttk.Frame(self, padding=(16, 0, 16, 16))
        body.pack(fill="both", expand=True)

        left = ttk.Frame(body, style="Panel.TFrame", padding=14)
        left.pack(side="left", fill="y", padx=(0, 12))
        ttk.Label(left, text="PROJECT", background="#191f2b", foreground="#9eabc1").pack(anchor="w")
        ttk.Button(left, text="New Project", command=self.new_project).pack(fill="x", pady=(10, 5))
        ttk.Button(left, text="Open Project", command=self.open_project).pack(fill="x", pady=5)
        ttk.Button(left, text="Save Project", command=self.save_project).pack(fill="x", pady=5)
        ttk.Separator(left).pack(fill="x", pady=14)
        ttk.Label(left, text="PROMPT QUEUE", background="#191f2b", foreground="#9eabc1").pack(anchor="w")
        ttk.Button(left, text="Import prompts (.txt)", command=self.import_prompts).pack(fill="x", pady=(10, 5))
        ttk.Button(left, text="Export prompts (.txt)", command=self.export_prompts).pack(fill="x", pady=5)
        ttk.Button(left, text="Remove selected", command=self.remove_selected).pack(fill="x", pady=5)
        ttk.Separator(left).pack(fill="x", pady=14)
        ttk.Label(left, text="WORKFLOW", background="#191f2b", foreground="#9eabc1").pack(anchor="w")
        ttk.Label(left, text="1. Add scene prompts\n2. Select a prompt\n3. Copy it\n4. Generate in Flow\n5. Save downloaded clips", background="#191f2b",
                  foreground="#c5cede", justify="left", wraplength=185).pack(anchor="w", pady=10)
        ttk.Label(left, text="No API key required for this starter.", background="#191f2b",
                  foreground="#7fc9a2", wraplength=185).pack(anchor="w", pady=(8, 0))

        right = ttk.Frame(body)
        right.pack(side="left", fill="both", expand=True)

        editor = ttk.Frame(right, style="Panel.TFrame", padding=14)
        editor.pack(fill="x")
        ttk.Label(editor, text="SCENE PROMPT", background="#191f2b",
                  foreground="#9eabc1").pack(anchor="w")
        self.prompt_text = tk.Text(editor, height=7, wrap="word", bg="#0e121a",
                                   fg="#eef3fb", insertbackground="white",
                                   relief="flat", font=("Segoe UI", 10), padx=10, pady=10)
        self.prompt_text.pack(fill="x", pady=10)
        actions = ttk.Frame(editor, style="Panel.TFrame")
        actions.pack(fill="x")
        ttk.Button(actions, text="Add to Queue", style="Accent.TButton",
                   command=self.add_prompt).pack(side="left")
        ttk.Button(actions, text="Copy Prompt", command=self.copy_prompt).pack(side="left", padx=8)
        ttk.Button(actions, text="Clear Editor", command=lambda: self.prompt_text.delete("1.0", "end")).pack(side="left")

        queue_panel = ttk.Frame(right, style="Panel.TFrame", padding=14)
        queue_panel.pack(fill="both", expand=True, pady=(12, 0))
        ttk.Label(queue_panel, text="GENERATION QUEUE", background="#191f2b",
                  foreground="#9eabc1").pack(anchor="w", pady=(0, 8))
        cols = ("num", "prompt", "status")
        self.tree = ttk.Treeview(queue_panel, columns=cols, show="headings", selectmode="browse")
        self.tree.heading("num", text="#")
        self.tree.heading("prompt", text="Prompt preview")
        self.tree.heading("status", text="Status")
        self.tree.column("num", width=45, anchor="center")
        self.tree.column("prompt", width=600)
        self.tree.column("status", width=100, anchor="center")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        footer = ttk.Frame(queue_panel, style="Panel.TFrame")
        footer.pack(fill="x", pady=(10, 0))
        ttk.Button(footer, text="Mark selected as generated", command=self.mark_generated).pack(side="left")
        ttk.Label(footer, text="Flow generation happens in your signed-in browser.",
                  background="#191f2b", foreground="#9eabc1").pack(side="right")

        self.status = tk.StringVar(value="Ready • Create a project or add your first scene prompt.")
        ttk.Label(self, textvariable=self.status, anchor="w", padding=(18, 8),
                  background="#0b0e14", foreground="#9eabc1").pack(fill="x")

    def set_status(self, msg):
        self.status.set(msg)

    def refresh(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for i, p in enumerate(self.prompts, 1):
            preview = p["text"].replace("\n", " ")
            if len(preview) > 115:
                preview = preview[:112] + "..."
            self.tree.insert("", "end", iid=str(i-1), values=(i, preview, p.get("status", "Pending")))

    def add_prompt(self):
        value = self.prompt_text.get("1.0", "end").strip()
        if not value:
            messagebox.showinfo(APP_NAME, "پہلے Scene Prompt لکھیں یا پیسٹ کریں۔")
            return
        self.prompts.append({"text": value, "status": "Pending"})
        self.refresh()
        self.prompt_text.delete("1.0", "end")
        self.set_status(f"Added prompt {len(self.prompts)} to queue.")

    def on_select(self, _event=None):
        sel = self.tree.selection()
        if sel:
            p = self.prompts[int(sel[0])]
            self.prompt_text.delete("1.0", "end")
            self.prompt_text.insert("1.0", p["text"])

    def copy_prompt(self):
        value = self.prompt_text.get("1.0", "end").strip()
        if not value:
            sel = self.tree.selection()
            if sel:
                value = self.prompts[int(sel[0])]["text"]
        if not value:
            messagebox.showinfo(APP_NAME, "Copy کرنے کے لیے prompt منتخب کریں۔")
            return
        self.clipboard_clear()
        self.clipboard_append(value)
        self.set_status("Prompt copied. Open Flow and paste it into the prompt box.")

    def remove_selected(self):
        sel = self.tree.selection()
        if not sel:
            return
        del self.prompts[int(sel[0])]
        self.refresh()
        self.set_status("Selected prompt removed.")

    def mark_generated(self):
        sel = self.tree.selection()
        if not sel:
            return
        self.prompts[int(sel[0])]["status"] = "Generated"
        self.refresh()
        self.tree.selection_set(sel[0])
        self.set_status("Status updated. This only records your progress; it does not verify Flow output.")

    def new_project(self):
        if self.prompts and not messagebox.askyesno(APP_NAME, "Start a new project? Save current work first if needed."):
            return
        self.prompts = []
        self.project_path = None
        self.refresh()
        self.set_status("New project created.")

    def save_project(self):
        if not self.project_path:
            path = filedialog.asksaveasfilename(defaultextension=".json",
                filetypes=[("MS Sultan Project", "*.json")], initialfile="My_Project.json")
            if not path:
                return
            self.project_path = path
        data = {"app": APP_NAME, "version": "0.1", "prompts": self.prompts}
        try:
            Path(self.project_path).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            self.set_status(f"Project saved: {self.project_path}")
        except Exception as e:
            messagebox.showerror(APP_NAME, str(e))

    def open_project(self):
        path = filedialog.askopenfilename(filetypes=[("MS Sultan Project", "*.json"), ("All files", "*.*")])
        if not path:
            return
        try:
            data = json.loads(Path(path).read_text(encoding="utf-8"))
            self.prompts = data.get("prompts", [])
            self.project_path = path
            self.refresh()
            self.set_status(f"Project opened: {path}")
        except Exception as e:
            messagebox.showerror(APP_NAME, f"Could not open project:\n{e}")

    def import_prompts(self):
        path = filedialog.askopenfilename(filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if not path:
            return
        try:
            content = Path(path).read_text(encoding="utf-8-sig")
            chunks = [x.strip() for x in content.split("\n---\n") if x.strip()]
            if len(chunks) <= 1:
                chunks = [x.strip() for x in content.splitlines() if x.strip()]
            self.prompts.extend({"text": x, "status": "Pending"} for x in chunks)
            self.refresh()
            self.set_status(f"Imported {len(chunks)} prompts.")
        except Exception as e:
            messagebox.showerror(APP_NAME, str(e))

    def export_prompts(self):
        if not self.prompts:
            messagebox.showinfo(APP_NAME, "Queue is empty.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".txt",
            filetypes=[("Text files", "*.txt")], initialfile="Scene_Prompts.txt")
        if not path:
            return
        content = "\n---\n".join(p["text"] for p in self.prompts)
        Path(path).write_text(content, encoding="utf-8")
        self.set_status(f"Exported prompts: {path}")

if __name__ == "__main__":
    App().mainloop()
