from functools import partial
from tkinter import ttk, messagebox

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from app.db import Database
from app.models import (
    Country,
    Region,
    StationStatus,
    StationInfo,
    Sensor,
    SensorType,
    MeasurementUnit,
    MeasurementParameter,
    ExternalId,
    ExternalIdType,
)


TABLES = {
    "Страны": Country,
    "Регионы": Region,
    "Статусы станций": StationStatus,
    "Информация о станциях": StationInfo,
    "Датчики": Sensor,
    "Типы датчиков": SensorType,
    "Единицы измерения": MeasurementUnit,
    "Параметры измерений": MeasurementParameter,
    "Внешние идентификаторы": ExternalId,
    "Типы внешних идентификаторов": ExternalIdType,
}


COLUMN_NAMES = {
    "id": "ID",
    "name": "Название",
    "international_code": "Международный код",
    "country_id": "ID страны",
    "station_id": "ID станции",
    "sensor_type_id": "ID типа датчика",
    "source_type_id": "ID источника",
    "unit_id": "ID единицы измерения",
    "number": "Серийный номер",
    "installed_at": "Дата установки",
    "removed_at": "Дата снятия",
    "status": "Статус",
    "symbol": "Символ",
    "description": "Описание",
    "address": "Адрес",
    "code": "Код",
}


class SimpleFrame(ttk.Frame):
    def __init__(self, parent, db: Database):
        super().__init__(parent)

        self.db = db

        self.page = 1
        self.limit = 50
        self.descending = False

        self.create_widgets()
        self.change_table()

    def create_widgets(self):
        toolbar = ttk.Frame(self)
        toolbar.pack(fill="x", pady=(0, 15))

        ttk.Label(
            toolbar,
            text="Просмотр таблиц",
            font=("Segoe UI", 18, "bold"),
        ).pack(side="left")

        self.table_selector = ttk.Combobox(
            toolbar,
            values=list(TABLES),
            state="readonly",
            width=35,
        )
        self.table_selector.pack(side="left", padx=20)
        self.table_selector.current(0)

        self.table_selector.bind(
            "<<ComboboxSelected>>",
            self.change_table,
        )

        container = ttk.Frame(self)
        container.pack(fill="both", expand=True)

        self.table = ttk.Treeview(
            container,
            show="headings",
            selectmode="browse",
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

        pagination = ttk.Frame(self, padding=10)
        pagination.pack(fill="x")

        self.prev_button = ttk.Button(
            pagination,
            text="Назад",
            command=self.prev_page,
        )
        self.prev_button.pack(side="left")

        self.page_label = ttk.Label(pagination)
        self.page_label.pack(side="left", padx=15)

        self.next_button = ttk.Button(
            pagination,
            text="Вперёд",
            command=self.next_page,
        )
        self.next_button.pack(side="left")

        ttk.Button(
            pagination,
            text="Обновить",
            command=self.load_data,
        ).pack(side="right")

    def change_table(self, event=None):
        self.model = TABLES[self.table_selector.get()]

        self.columns = [
            column.name
            for column in self.model.__table__.columns
        ]

        self.primary_key = self.model.__table__.primary_key.columns[0]

        self.page = 1
        self.sort_by = self.primary_key.name
        self.descending = False

        self.table.delete(*self.table.get_children())
        self.table.configure(columns=self.columns)

        for column in self.columns:
            self.table.heading(
                column,
                text=COLUMN_NAMES.get(column, column),
                command=partial(self.sort, column),
            )

            self.table.column(
                column,
                width=160,
                minwidth=80,
            )

        self.load_data()

    def load_data(self):
        offset = (self.page - 1) * self.limit

        column = self.model.__table__.columns[self.sort_by]

        stmt = select(self.model)

        if self.descending:
            stmt = stmt.order_by(column.desc())
        else:
            stmt = stmt.order_by(column.asc())

        if self.sort_by != self.primary_key.name:
            stmt = stmt.order_by(self.primary_key)

        stmt = stmt.limit(self.limit + 1).offset(offset)

        try:
            with self.db.get_session() as sess:
                records = sess.scalars(stmt).all()

            self.table.delete(*self.table.get_children())

            for record in records[:self.limit]:
                values = []

                for column_name in self.columns:
                    value = getattr(record, column_name)

                    if value is None:
                        value = ""

                    values.append(value)

                self.table.insert(
                    "",
                    "end",
                    values=values,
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
                "Не удалось загрузить таблицу",
            )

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
