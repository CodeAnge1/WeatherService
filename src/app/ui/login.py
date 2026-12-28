from tkinter import ttk, messagebox

from sqlalchemy.exc import OperationalError, SQLAlchemyError

from app.db import Database


class LoginFrame(ttk.Frame):
    def __init__(self, parent, db: Database, on_login):
        super().__init__(parent)

        self.db = db
        self.on_login = on_login

        self.create_widgets()

    def create_widgets(self):
        container = ttk.Frame(self)
        container.place(relx=0.5, rely=0.5, anchor="center")

        ttk.Label(
            container,
            text="Авторизация",
            font=("Segoe UI", 18, "bold"),
        ).pack(pady=(0, 20))

        ttk.Label(
            container,
            text="Логин",
        ).pack(anchor="w")

        self.username_entry = ttk.Entry(container, width=35)
        self.username_entry.pack(pady=(5, 10))

        ttk.Label(
            container,
            text="Пароль",
        ).pack(anchor="w")

        self.password_entry = ttk.Entry(
            container,
            width=35,
            show="*",
        )
        self.password_entry.pack(pady=(5, 20))

        ttk.Button(
            container,
            text="Войти",
            command=self.login,
        ).pack(fill="x")

        self.username_entry.focus_set()

        self.username_entry.bind(
            "<Return>",
            lambda event: self.password_entry.focus_set(),
        )

        self.password_entry.bind(
            "<Return>",
            lambda event: self.login(),
        )

    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        if not username or not password:
            messagebox.showwarning(
                "Авторизация",
                "Введите логин и пароль",
            )

        try:
            self.db.login(username, password)
            self.on_login()

        except OperationalError:
            self.db.logout()

            messagebox.showerror(
                "Ошибка авторизации",
                "Проверьте логин и пароль",
            )

        except PermissionError as error:
            self.db.logout()
            messagebox.showerror("Нет доступа", str(error))

        except SQLAlchemyError:
            self.db.logout()
            messagebox.showerror(
                "Ошибка",
                "Ошибка при работе с базой данных",
            )
