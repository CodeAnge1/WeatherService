import tkinter as tk

from app.db import Database
from app.ui.login import LoginFrame
from app.ui.main_window import MainFrame


class App(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Weather Service")
        self.db = Database()

        self.protocol("WM_DELETE_WINDOW", self.close)

        self.show_login()

    def clear_window(self):
        for widget in self.winfo_children():
            widget.destroy()

    def show_login(self):
        self.clear_window()

        self.geometry("400x300")
        self.resizable(False, False)

        frame = LoginFrame(self, self.db, self.show_main)
        frame.pack(fill="both", expand=True)

    def show_main(self):
        self.clear_window()

        self.resizable(True, True)
        self.geometry("1200x750")

        frame = MainFrame(self, self.db, self.logout)
        frame.pack(fill="both", expand=True)

    def logout(self):
        self.db.logout()
        self.show_login()

    def close(self):
        self.db.logout()
        self.destroy()


def main():
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
