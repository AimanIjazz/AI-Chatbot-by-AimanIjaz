import tkinter as tk
import json
import time
import threading
from datetime import datetime
from tkinter import filedialog
from textblob import TextBlob
from fuzzywuzzy import process

CHATBOT_NAME = "AI Chatbot by Aiman Ijaz"
USE_TIMESTAMPS = True
DARK_MODE = False
chat_history = []

# Sample FAQ dictionary
faq_data = {
    "what services do you offer": "We offer web development, mobile app development, and UI/UX design services.",
    "how much does it cost": "Our pricing depends on your project scope. Contact us for a custom quote!",
    "how long will my project take": "Typical projects take 2-6 weeks, depending on complexity.",
    "do you offer support": "Yes, we offer 24/7 post-launch support packages.",
    "what technologies do you use": "We use Python, React, Flutter, Node.js, and more."
}

SUGGESTIONS = "\ud83d\udca1 You can ask me things like:\n• What services do you offer?\n• How much does it cost?\n• Do you offer support?\n• What technologies do you use?"

# === HELPER FUNCTIONS ===
def get_timestamp():
    return datetime.now().strftime("%I:%M %p") if USE_TIMESTAMPS else ""

def correct_spelling(text):
    blob = TextBlob(text)
    return str(blob.correct())

def match_question(user_input):
    user_input = user_input.lower().strip()
    user_input = correct_spelling(user_input)
    best_match, score = process.extractOne(user_input, faq_data.keys())
    return faq_data[best_match] if score >= 60 else "I'm not sure how to answer that yet. Could you rephrase?"

def send_message():
    if entry.get() == entry_placeholder:
        return
    user_input = entry.get()
    if not user_input:
        return
    add_message(f"You: {user_input}", tag="user")
    entry.delete(0, tk.END)
    entry.insert(0, entry_placeholder)
    entry.config(fg="grey")

    def respond():
        add_message("Typing...", tag="typing")
        time.sleep(0.5)
        chat_log.delete("typing.start", "typing.end")
        response = match_question(user_input)
        add_message(f"🤖 {response}", tag="bot")
        add_message(SUGGESTIONS, tag="hint")

    threading.Thread(target=respond).start()

def add_message(text, tag="bot"):
    timestamp = f"  ({get_timestamp()})" if USE_TIMESTAMPS else ""
    full_text = f"{text}{timestamp}\n\n"
    chat_log.configure(state="normal")
    chat_log.insert(tk.END, full_text, tag)
    chat_log.configure(state="disabled")
    chat_log.yview(tk.END)
    chat_history.append(full_text.strip())

def clear_chat():
    chat_log.configure(state="normal")
    chat_log.delete(1.0, tk.END)
    chat_log.configure(state="disabled")
    chat_history.clear()
    add_message(f"🤖 Hello! I am your {CHATBOT_NAME}. Ask me anything!", tag="bot")
    add_message(SUGGESTIONS, tag="hint")

def toggle_theme():
    global DARK_MODE
    DARK_MODE = not DARK_MODE
    if DARK_MODE:
        root.configure(bg="#1e1e1e")
        chat_log.configure(bg="#252526", fg="#d4d4d4", insertbackground="white")
        entry.configure(bg="#2d2d30", fg="white", insertbackground="white")
    else:
        root.configure(bg="#f0f4f8")
        chat_log.configure(bg="white", fg="#333333", insertbackground="black")
        entry.configure(bg="white", fg="black", insertbackground="black")

def export_chat():
    if not chat_history:
        return
    file_path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt")])
    if file_path:
        with open(file_path, "w", encoding="utf-8") as f:
            f.write("\n".join(chat_history))

# === GUI SETUP ===
root = tk.Tk()
root.title(CHATBOT_NAME)
root.geometry("620x550")
root.configure(bg="#f0f4f8")

frame = tk.Frame(root)
frame.pack(padx=10, pady=10, expand=True, fill="both")

scrollbar = tk.Scrollbar(frame)
scrollbar.pack(side="right", fill="y")

chat_log = tk.Text(frame, wrap=tk.WORD, font=("Segoe UI", 12), yscrollcommand=scrollbar.set,
                   state="disabled", bg="white", fg="#333333")
chat_log.pack(expand=True, fill="both")
scrollbar.config(command=chat_log.yview)

chat_log.tag_configure("user", foreground="#007acc", font=("Segoe UI", 12, "bold"))
chat_log.tag_configure("bot", foreground="#444444", font=("Segoe UI", 12))
chat_log.tag_configure("typing", foreground="#999999", font=("Segoe UI", 12, "italic"))
chat_log.tag_configure("hint", foreground="#228b22", font=("Segoe UI", 11, "italic"))

entry_placeholder = "Ask about pricing, technologies, support..."
entry = tk.Entry(root, font=("Segoe UI", 12), fg="grey")
entry.insert(0, entry_placeholder)
entry.pack(padx=10, pady=(0, 5), fill="x")

# Simulate placeholder behavior
def on_entry_click(event):
    if entry.get() == entry_placeholder:
        entry.delete(0, tk.END)
        entry.config(fg="black")

def on_focusout(event):
    if not entry.get():
        entry.insert(0, entry_placeholder)
        entry.config(fg="grey")

entry.bind('<FocusIn>', on_entry_click)
entry.bind('<FocusOut>', on_focusout)
entry.bind("<Return>", lambda e: send_message())

btn_frame = tk.Frame(root, bg="#f0f4f8")
btn_frame.pack(pady=5)

tk.Button(btn_frame, text="Send", font=("Segoe UI", 11), command=send_message).pack(side="left", padx=5)
tk.Button(btn_frame, text="Clear Chat", font=("Segoe UI", 11), command=clear_chat).pack(side="left", padx=5)
tk.Button(btn_frame, text="Toggle Dark Mode", font=("Segoe UI", 11), command=toggle_theme).pack(side="left", padx=5)
tk.Button(btn_frame, text="Export Chat", font=("Segoe UI", 11), command=export_chat).pack(side="left", padx=5)

clear_chat()
root.mainloop()
