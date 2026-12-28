from tkinter import ttk, messagebox, filedialog, simpledialog

from app.db import Database
from app.services.backup import create_backup, restore_backup


class BackupFrame(ttk.Frame):
    def __init__(self, parent, db: Database, on_logout):
        super().__init__(parent)

        self.db = db
        self.on_logout = on_logout

        ttk.Label(
            self,
            text="Резервное копирование",
            font=("Segoe UI", 18, "bold"),
        ).pack(anchor="w", pady=15)

        self.backup_button = ttk.Button(
            self,
            text="Создать резервную копию",
            command=self.backup,
        )
        self.backup_button.pack(anchor="w", pady=5)

        self.restore_button = ttk.Button(
            self,
            text="Восстановить из резервной копии",
            command=self.restore,
        )
        self.restore_button.pack(anchor="w", pady=5)

        self.status = ttk.Label(self)
        self.status.pack(anchor="w", pady=10)

    def backup(self):
        filepath = filedialog.asksaveasfilename(
            defaultextension=".backup",
            filetypes=[("PostgreSQL Backup", "*.backup")],
            initialfile="weather_db.backup",
        )

        if filepath:
            self.run_operation(create_backup, filepath)

    def restore(self):
        filepath = filedialog.askopenfilename(
            filetypes=[("PostgreSQL Backup", "*.backup")],
        )

        if filepath:
            confirmed = messagebox.askyesno(
                "Подтверждение",
                "Текущие данные будут заменены. Продолжить?",
            )

            if confirmed:
                self.run_operation(restore_backup, filepath)

    def run_operation(self, operation, filepath):
        password = simpledialog.askstring(
            "Авторизация",
            "Введите пароль владельца БД",
            show="*",
        )

        if password:
            try:
                process = operation(filepath, password)

                self.backup_button.configure(state="disabled")
                self.restore_button.configure(state="disabled")
                self.status.configure(text="Выполнение операции...")

                self.check_process(process, operation)

            except OSError as error:
                messagebox.showerror("Ошибка", str(error))

    def check_process(self, process, operation):
        code = process.poll()

        if code is None:
            self.after(500, self.check_process, process, operation)
        else:
            self.backup_button.configure(state="normal")
            self.restore_button.configure(state="normal")
            self.status.configure(text="")

            if code == 0:
                messagebox.showinfo(
                    "Успешно",
                    "Операция успешно завершена",
                )

                if operation is restore_backup:
                    self.on_logout()
            else:
                messagebox.showerror(
                    "Ошибка",
                    "Не удалось выполнить операцию",
                )
