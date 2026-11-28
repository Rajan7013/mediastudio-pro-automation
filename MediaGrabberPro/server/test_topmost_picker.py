import os
import sys
import tkinter as tk
from tkinter import filedialog

def pick(initial_dir=""):
    root = tk.Tk()
    root.geometry("1x1+100+100")
    root.attributes("-topmost", True)
    root.lift()
    root.focus_force()
    root.update()
    
    folder = filedialog.askdirectory(
        parent=root,
        initialdir=initial_dir if initial_dir and os.path.exists(initial_dir) else None,
        title="Select MediaGrabber Pro Download Folder"
    )
    root.destroy()
    if folder:
        print(os.path.normpath(folder.strip()))
        return 0
    return 1

if __name__ == "__main__":
    init_dir = sys.argv[1] if len(sys.argv) > 1 else ""
    sys.exit(pick(init_dir))
