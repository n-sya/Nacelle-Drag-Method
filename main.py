"""Desktop entry point for Nacelle Drag Method."""

import tkinter as tk

from gui import NacelleDragApp


def main() -> None:
    """Create the main window and run the Tk event loop."""
    root = tk.Tk()
    root.title("Nacelle Drag Method")
    width = min(1280, root.winfo_screenwidth() - 80)
    height = min(850, root.winfo_screenheight() - 100)
    root.geometry(f"{width}x{height}")
    root.minsize(800, 480)
    NacelleDragApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

