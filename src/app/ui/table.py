from functools import partial
from tkinter import ttk, messagebox

from sqlalchemy.exc import SQLAlchemyError

from app.db import Database


class TableFrame(ttk.Frame):
    def __init__(self, parent, db: Database, crud, columns: dict):
        super().__init__(parent)

        self.db = db
        self.crud = crud
        self.columns = columns

        self.page = 1
        self.limit = 50

        self.sort_by = "id"
        self.descending = False

        self.filters = {}

        self.toolbar = ttk.Frame(self)
        self.toolbar.pack(fill="x", pady=(0, 10))

        self.filter_panel = ttk.Frame(self)
        self.filter_panel.pack(fill="x", pady=(0, 10))

        self.create_table()
        self.create_pagination()

    def create_table(self):
        container = ttk.Frame(self)
        container.pack(fill="both", expand=True)

        self.table = ttk.Treeview(
            container,
            columns=list(self.columns),
            show="headings",
            selectmode="browse",
        )

        for name, title in self.columns.items():
            self.table.heading(
                name,
                text=title,
                command=partial(self.sort, name),
            )

            self.table.column(
                name,
                width=150,
                minwidth=80,
            )

        vertical_scroll = ttk.Scrollbar(
            container,
            orient="vertical",
            command=self.table.yview,
        )

        horizontal_scroll = ttk.Scrollbar(
            container,
            orient="horizontal",
            command=self.table.xview,
        )

        self.table.configure(
            yscrollcommand=vertical_scroll.set,
            xscrollcommand=horizontal_scroll.set,
        )

        vertical_scroll.pack(side="right", fill="y")
        horizontal_scroll.pack(side="bottom", fill="x")

        self.table.pack(fill="both", expand=True)

    def create_pagination(self):
        container = ttk.Frame(self, padding=10)
        container.pack(fill="x")

        self.prev_button = ttk.Button(
            container,
            text="<--",
            command=self.prev_page,
        )
        self.prev_button.pack(side="left")

        self.page_label = ttk.Label(container)
        self.page_label.pack(side="left", padx=15)

        self.next_button = ttk.Button(
            container,
            text="-->",
            command=self.next_page,
        )
        self.next_button.pack(side="left")

        ttk.Button(
            container,
            text="Обновить",
            command=self.load_data,
        ).pack(side="right")

    def load_data(self):
        offset = (self.page - 1) * self.limit

        try:
            with self.db.get_session() as sess:
                records = self.crud.get_data(
                    sess,
                    **self.filters,
                    sort_by=self.sort_by,
                    descending=self.descending,
                    limit=self.limit + 1,
                    offset=offset,
                )

            self.table.delete(*self.table.get_children())

            for record in records[:self.limit]:
                self.table.insert(
                    "",
                    "end",
                    iid=str(record.id),
                    values=self.get_values(record),
                )

            self.page_label.configure(
                text=f"Страница {self.page}"
            )

            if self.page == 1:
                self.prev_button.configure(state="disabled")
            else:
                self.prev_button.configure(state="normal")

            if len(records) > self.limit:
                self.next_button.configure(state="normal")
            else:
                self.next_button.configure(state="disabled")

        except SQLAlchemyError:
            messagebox.showerror(
                "Ошибка",
                "Не удалось загрузить данные",
            )

    def get_values(self, record):
        return tuple(
            getattr(record, name)
            for name in self.columns
        )

    def get_selected_id(self) -> int | None:
        selected = self.table.selection()
        record_id = None

        if selected:
            record_id = int(selected[0])
        else:
            messagebox.showwarning(
                "Внимание",
                "Выберите запись",
            )

        return record_id

    def sort(self, column: str):
        if self.sort_by == column:
            self.descending = not self.descending
        else:
            self.sort_by = column
            self.descending = False

        self.page = 1
        self.load_data()

    def next_page(self):
        self.page += 1
        self.load_data()

    def prev_page(self):
        if self.page > 1:
            self.page -= 1
            self.load_data()

    def apply_filters(self, filters: dict):
        self.filters = filters
        self.page = 1
        self.load_data()

    def reset_filters(self):
        self.filters = {}
        self.page = 1
        self.load_data()
