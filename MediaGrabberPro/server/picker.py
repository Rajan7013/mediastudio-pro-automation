import os
import sys

def pick(initial_dir=""):
    try:
        import tkinter as tk
        from tkinter import filedialog
        root = tk.Tk()
        # Keep window tiny and force topmost so it appears directly over Chrome
        root.geometry("1x1+100+100")
        root.attributes("-topmost", True)
        root.lift()
        root.focus_force()
        root.update()
        
        folder = filedialog.askdirectory(
            parent=root,
            initialdir=initial_dir if initial_dir and os.path.exists(initial_dir) else None,
            title="Select Custom Download Folder for MediaGrabber Pro"
        )
        root.destroy()
        if folder:
            print(os.path.normpath(folder.strip()))
            sys.exit(0)
    except Exception as e:
        sys.stderr.write(f"Picker error: {e}\n")
    sys.exit(1)

if __name__ == "__main__":
    init_dir = sys.argv[1] if len(sys.argv) > 1 else ""
    pick(init_dir)
