import tkinter as tk
from tkinter import ttk
from urllib.parse import urlencode
from urllib.request import Request, urlopen
import json
import threading

API = "https://api.mymemory.translated.net/get"

class App:
    def __init__(self, root):
        self.root = root
        root.title("MineTranslator")
        root.geometry("370x420")
        root.minsize(320, 380)
        root.configure(bg="#171923")
        root.attributes("-topmost", True)

        tk.Label(root, text="MineTranslator  |  PT → EN",
                 bg="#171923", fg="#f4f5f8",
                 font=("Segoe UI", 15, "bold")).pack(padx=14, pady=(12, 8), anchor="w")

        self.top = tk.BooleanVar(value=True)
        ttk.Checkbutton(root, text="Manter janela sempre visível",
                        variable=self.top,
                        command=lambda: root.attributes("-topmost", self.top.get())).pack(anchor="w", padx=14, pady=(0, 8))

        tk.Label(root, text="DIGITE EM PORTUGUÊS", bg="#171923", fg="#aab0c0").pack(anchor="w", padx=14)
        self.source = tk.Text(root, height=5, wrap="word", font=("Segoe UI", 11),
                              bg="#242938", fg="white", insertbackground="white",
                              relief="flat", padx=9, pady=8)
        self.source.pack(fill="x", padx=14, pady=5)
        self.source.bind("<Control-Return>", lambda e: self.translate())

        self.btn = ttk.Button(root, text="Traduzir", command=self.translate)
        self.btn.pack(fill="x", padx=14, pady=7)

        tk.Label(root, text="TRADUÇÃO EM INGLÊS", bg="#171923", fg="#aab0c0").pack(anchor="w", padx=14)
        self.result = tk.Text(root, height=5, wrap="word", font=("Segoe UI", 11),
                              bg="#202b2b", fg="#d8fff4", relief="flat", padx=9, pady=8)
        self.result.pack(fill="both", expand=True, padx=14, pady=5)

        bar = tk.Frame(root, bg="#171923")
        bar.pack(fill="x", padx=14, pady=8)
        ttk.Button(bar, text="Copiar tradução", command=self.copy).pack(side="left", fill="x", expand=True)
        ttk.Button(bar, text="Limpar", command=self.clear).pack(side="left", padx=(7, 0))
        self.status = tk.Label(root, text="Ctrl + Enter também traduz.",
                               bg="#171923", fg="#9aa1b2", font=("Segoe UI", 8))
        self.status.pack(anchor="w", padx=14, pady=(0, 8))

    def translate(self):
        text = self.source.get("1.0", "end").strip()
        if not text:
            self.status.config(text="Digite uma mensagem primeiro.")
            return
        self.btn.config(state="disabled")
        self.status.config(text="Traduzindo...")
        threading.Thread(target=self.worker, args=(text,), daemon=True).start()

    def worker(self, text):
        try:
            url = API + "?" + urlencode({"q": text, "langpair": "pt|en"})
            req = Request(url, headers={"User-Agent": "MineTranslator/1.0"})
            with urlopen(req, timeout=20) as response:
                data = json.loads(response.read().decode("utf-8"))
            translated = data.get("responseData", {}).get("translatedText", "")
            if not translated:
                raise ValueError("Sem tradução")
            self.root.after(0, self.show, translated)
        except Exception:
            self.root.after(0, self.error)

    def show(self, text):
        self.result.delete("1.0", "end")
        self.result.insert("1.0", text)
        self.btn.config(state="normal")
        self.status.config(text="Pronto! Copie e cole no Minecraft.")

    def error(self):
        self.btn.config(state="normal")
        self.status.config(text="Falha na tradução. Verifique a internet e tente novamente.")

    def copy(self):
        text = self.result.get("1.0", "end").strip()
        if text:
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
            self.root.update()
            self.status.config(text="Copiado! Cole no chat com Ctrl + V.")
        else:
            self.status.config(text="Ainda não há tradução para copiar.")

    def clear(self):
        self.source.delete("1.0", "end")
        self.result.delete("1.0", "end")
        self.status.config(text="Campos limpos.")

if __name__ == "__main__":
    window = tk.Tk()
    App(window)
    window.mainloop()
