from functools import partial

from tkinter import ttk

from app.db import Database

from .users import UsersFrame
from .password import PasswordFrame

from .stations import StationsFrame
from .measurements import MeasurementsFrame
from .simple import SimpleFrame
from .home import HomeFrame
from .analytics import AnalyticsFrame
from .backup import BackupFrame


ROLE_NAMES = {
    "admin": "Администратор",
    "meteorologist": "Метеоролог",
    "analyst": "Аналитик",
}


class MainFrame(ttk.Frame):
    def __init__(self, parent, db: Database, on_logout):
        super().__init__(parent)

        self.db = db
        self.on_logout = on_logout

        self.content = ttk.Frame(self, padding=20)

        self.sections = self.get_sections()

        self.create_header()
        self.create_sidebar()
        
        self.content.pack(side="left", fill="both", expand=True)
        self.show_section("Главная")

    def get_sections(self):
        sections = {
            "Главная": partial(HomeFrame, self.content, self.db),
            "Метеостанции": partial(StationsFrame, self.content, self.db),
            "Измерения": partial(MeasurementsFrame, self.content, self.db),
            "Справочники": partial(SimpleFrame, self.content, self.db),
            "Аналитика": partial(AnalyticsFrame, self.content, self.db)
        }

        if self.db.role == "admin":
            sections["Пользователи"] = partial(UsersFrame, self.content, self.db)
            sections["Резервное копирование"] = partial(BackupFrame, self.content, self.db, self.on_logout)

        sections["Смена пароля"] = partial(PasswordFrame, self.content, self.db, self.on_logout)

        return sections

    def create_header(self):
        header = ttk.Frame(self, padding=10)
        header.pack(fill="x")

        ttk.Label(
            header,
            text="Weather Service",
            font=("Segoe UI", 16, "bold"),
        ).pack(side="left")

        ttk.Button(
            header,
            text="Выйти",
            command=self.on_logout,
        ).pack(side="right")

        role = ROLE_NAMES[self.db.role]

        ttk.Label(
            header,
            text=f"{self.db.username} ({role})",
        ).pack(side="right", padx=20)

        ttk.Separator(self).pack(fill="x")

    def create_sidebar(self):
        sidebar = ttk.Frame(self, padding=10)
        sidebar.pack(side="left", fill="y")

        for section in self.sections.keys():
            ttk.Button(
                sidebar,
                text=section,
                width=25,
                command=partial(self.show_section, name=section),
            ).pack(fill="x", pady=4, ipady=5)

        ttk.Separator(
            self,
            orient="vertical",
        ).pack(side="left", fill="y")

    def show_section(self, name: str):
        for widget in self.content.winfo_children():
            widget.destroy()

        section = self.sections.get(name)
        if section:
            frame = section()
            frame.pack(fill="both", expand=True)
        else:
            ttk.Label(
                self.content,
                text=name,
                font=("Segoe UI", 18, "bold"),
            ).pack(anchor="w")
