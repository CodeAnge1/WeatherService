from tkinter import ttk, messagebox

from psycopg import Error
from sqlalchemy.exc import SQLAlchemyError

from app.db import Database
from app.services import change_password


class PasswordFrame(ttk.Frame):
    def __init__(self, parent, db: Database, on_logout):
        super().__init__(parent)

        self.db = db
        self.on_logout = on_logout

        self.create_widgets()

    def create_widgets(self):
        ttk.Label(
            self,
            text="Смена пароля",
            font=("Segoe UI", 18, "bold"),
        ).pack(anchor="w", pady=(0, 20))

        ttk.Label(
            self,
            text="Новый пароль",
        ).pack(anchor="w")

        self.password_entry = ttk.Entry(
            self,
            width=35,
            show="*",
        )
        self.password_entry.pack(anchor="w", pady=(5, 10))

        ttk.Label(
            self,
            text="Повторите пароль",
        ).pack(anchor="w")

        self.confirm_entry = ttk.Entry(
            self,
            width=35,
            show="*",
        )
        self.confirm_entry.pack(anchor="w", pady=(5, 20))

        ttk.Button(
            self,
            text="Сохранить",
            command=self.save,
        ).pack(anchor="w")

    def save(self):
        password = self.password_entry.get()
        confirm = self.confirm_entry.get()

        if not password:
            messagebox.showwarning("Внимание", "Введите пароль")

        elif password != confirm:
            messagebox.showwarning("Внимание", "Пароли не совпадают")
        else:
            try:
                with self.db.get_session() as session, session.begin():
                    change_password(session, password)
                messagebox.showinfo(
                    "Успешно",
                    "Пароль изменён. Войдите в систему повторно.",
                )
                self.on_logout()

            except ValueError as error:
                messagebox.showerror("Ошибка", str(error))

            except (Error, SQLAlchemyError):
                messagebox.showerror("Ошибка", "Не удалось изменить пароль")
