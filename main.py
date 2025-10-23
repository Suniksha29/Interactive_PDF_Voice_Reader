import tkinter as tk
from tkinter import filedialog, messagebox
import pyttsx3
import PyPDF2
import threading
import os

class PDFVoiceReader:
    def __init__(self, root):
        self.root = root
        self.root.title("Interactive PDF Voice Reader")
        self.root.geometry("600x400")
        self.root.configure(bg="#e3f2fd")

        self.engine = pyttsx3.init()
        self.is_reading = False
        self.thread = None

        # UI Elements
        tk.Label(root, text="PDF Voice Reader", font=("Arial", 18, "bold"), bg="#e3f2fd", fg="#1565c0").pack(pady=10)
        tk.Button(root, text="📂 Select PDF File", command=self.load_pdf, bg="#42a5f5", fg="white", font=("Arial", 12)).pack(pady=5)
        tk.Label(root, text="Enter keyword to start from (optional):", bg="#e3f2fd", font=("Arial", 10)).pack(pady=5)

        self.keyword_entry = tk.Entry(root, width=40, font=("Arial", 11))
        self.keyword_entry.pack(pady=5)

        self.status_label = tk.Label(root, text="", bg="#e3f2fd", fg="#0d47a1", font=("Arial", 10, "italic"))
        self.status_label.pack(pady=10)

        # Control Buttons
        btn_frame = tk.Frame(root, bg="#e3f2fd")
        btn_frame.pack(pady=10)
        tk.Button(btn_frame, text="▶ Start Reading", command=self.start_reading, bg="#43a047", fg="white", font=("Arial", 11)).grid(row=0, column=0, padx=10)
        tk.Button(btn_frame, text="⏸ Stop", command=self.stop_reading, bg="#e53935", fg="white", font=("Arial", 11)).grid(row=0, column=1, padx=10)
        tk.Button(btn_frame, text="❌ Exit", command=root.quit, bg="#6d4c41", fg="white", font=("Arial", 11)).grid(row=0, column=2, padx=10)

        self.file_path = None

    def load_pdf(self):
        self.file_path = filedialog.askopenfilename(title="Select PDF File", filetypes=[("PDF Files", "*.pdf")])
        if self.file_path:
            self.status_label.config(text=f"Loaded: {os.path.basename(self.file_path)} ✅")

    def read_pdf(self, keyword=None):
        try:
            if not self.file_path:
                messagebox.showwarning("Warning", "Please select a PDF file first!")
                return

            with open(self.file_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                start_page = 0

                if keyword:
                    for i, page in enumerate(reader.pages):
                        text = page.extract_text() or ""
                        if keyword.lower() in text.lower():
                            start_page = i
                            break

                self.is_reading = True
                for page_num in range(start_page, len(reader.pages)):
                    if not self.is_reading:
                        break
                    text = reader.pages[page_num].extract_text()
                    if text:
                        self.status_label.config(text=f"Reading page {page_num + 1}...")
                        self.engine.say(text)
                        self.engine.runAndWait()

                self.status_label.config(text="✅ Finished reading.")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {e}")

    def start_reading(self):
        keyword = self.keyword_entry.get().strip()
        self.thread = threading.Thread(target=self.read_pdf, args=(keyword,))
        self.thread.start()

    def stop_reading(self):
        self.is_reading = False
        self.engine.stop()
        self.status_label.config(text="⏹ Reading stopped.")

# Run the app
if __name__ == "__main__":
    root = tk.Tk()
    app = PDFVoiceReader(root)
    root.mainloop()
