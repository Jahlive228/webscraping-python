"""Point d'entrée principal de l'application de web scraping."""

import tkinter as tk
from gui.main_window import MainWindow


def main():
    """Fonction principale lançant l'application."""
    root = tk.Tk()
    app = MainWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()

