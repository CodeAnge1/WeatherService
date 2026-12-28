from functools import partial
from tkinter import ttk, messagebox, Toplevel

from psycopg import Error
from sqlalchemy.exc import SQLAlchemyError

from app.db import Database
from app.services import get_users, create_user, delete_user, block_user, unblock_user


class UsersFrame(ttk.Frame):
    def __init__(self, parent, db: Database):
        super().__init__(parent)

        self.db = db

        self.create_widgets()
        self.load_users()

    def create_widgets(self):
        ttk.Label(
            self,
            text="Пользователи",
            font=("Segoe UI", 18, "bold"),
        ).pack(anchor="w", pady=(0, 15))

        buttons = ttk.Frame(self)
        buttons.pack(fill="x", pady=(0, 10))

        ttk.Button(
            buttons,
            text="Создать",
            command=self.open_create_dialog,
        ).pack(side="left", padx=5)

        ttk.Button(
            buttons,
            text="Заблокировать",
            command=partial(self.change_access, False),
        ).pack(side="left", padx=5)

        ttk.Button(
            buttons,
            text="Разблокировать",
            command=partial(self.change_access, True),
        ).pack(side="left", padx=5)

        ttk.Button(
            buttons,
            text="Удалить",
            command=self.delete_user,
        ).pack(side="left", padx=5)

        ttk.Button(
            buttons,
            text="Обновить",
            command=self.load_users,
        ).pack(side="right")

        self.table = ttk.Treeview(
            self,
            columns=("username", "role", "status"),
            show="headings",
            selectmode="browse",
        )

        self.table.heading("username", text="Логин")
        self.table.heading("role", text="Роль")
        self.table.heading("status", text="Статус")

        self.table.pack(fill="both", expand=True)

    def load_users(self):
        try:
            with self.db.get_session() as session:
                users = get_users(session)

            self.table.delete(*self.table.get_children())
            for user in users:
                self.table.insert(
                    "",
                    "end",
                    values=(
                        user.username,
                        user.role,
                        "Активен" if user.can_login else "Заблокирован",
                    ),
                )
        except SQLAlchemyError:
            messagebox.showerror("Ошибка", "Не удалось загрузить пользователей")

    def get_selected_user(self):
        selected = self.table.selection()
        user = None

        if selected:
            user = self.table.item(selected[0], "values")
        else:
            messagebox.showwarning("Внимание", "Выберите пользователя")

        return user

    def change_access(self, can_login: bool):
        user = self.get_selected_user()
        if user:
            username = user[0]
            role = user[1]

            if role == "admin":
                messagebox.showwarning(
                    "Внимание",
                    "Нельзя изменить доступ администратора",
                )
            else:
                try:
                    with self.db.get_session() as session, session.begin():
                        if can_login:
                            unblock_user(session, username)
                        else:
                            block_user(session, username)
                    self.load_users()

                except ValueError as error:
                    messagebox.showerror("Ошибка", str(error))

                except (Error, SQLAlchemyError):
                    messagebox.showerror("Ошибка", "Не удалось изменить доступ")
    

    def delete_user(self):
        user = self.get_selected_user()
        if user:
            username = user[0]
            role = user[1]

            if role == "admin":
                messagebox.showwarning(
                    "Внимание",
                    "Нельзя удалить администратора",
                )
            elif messagebox.askyesno(
                "Подтверждение удаления",
                f"Вы действительно хотите удалить пользователя {username}?",
            ):
                try:
                    with self.db.get_session() as session, session.begin():
                        delete_user(session, username)
                    self.load_users()

                except ValueError as error:
                    messagebox.showerror("Ошибка", str(error))

                except (Error, SQLAlchemyError):
                    messagebox.showerror(
                        "Ошибка",
                        "Не удалось удалить пользователя",
                    )


    def open_create_dialog(self):
        CreateUserDialog(self, self.db, self.load_users)


class CreateUserDialog(Toplevel):
    def __init__(self, parent, db: Database, on_success):
        super().__init__(parent)

        self.db = db
        self.on_success = on_success

        self.title("Создание пользователя")
        self.resizable(False, False)
        self.transient(parent.winfo_toplevel())
        self.grab_set()

        self.create_widgets()

    def create_widgets(self):
        container = ttk.Frame(self, padding=20)
        container.pack()

        ttk.Label(container, text="Логин").pack(anchor="w")

        self.username_entry = ttk.Entry(container, width=35)
        self.username_entry.pack(pady=(5, 10))

        ttk.Label(container, text="Пароль").pack(anchor="w")

        self.password_entry = ttk.Entry(
            container,
            width=35,
            show="*",
        )
        self.password_entry.pack(pady=(5, 10))

        ttk.Label(container, text="Роль").pack(anchor="w")

        self.role_entry = ttk.Combobox(
            container,
            values=("meteorologist", "analyst"),
            state="readonly",
            width=32,
        )
        self.role_entry.current(0)
        self.role_entry.pack(pady=(5, 15))

        ttk.Button(
            container,
            text="Создать",
            command=self.save,
        ).pack(fill="x")

    def save(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        role = self.role_entry.get()

        if not username or not password:
            messagebox.showwarning(
                "Внимание",
                "Заполните все поля",
                parent=self,
            )
        else:
            try:
                with self.db.get_session() as session, session.begin():
                    create_user(session, username, password, role)
                self.destroy()
                self.on_success()

            except ValueError as error:
                messagebox.showerror("Ошибка", str(error), parent=self)

            except (Error, SQLAlchemyError):
                messagebox.showerror(
                    "Ошибка",
                    "Не удалось создать пользователя. Проверьте логин и права.",
                    parent=self,
                )
