from datetime import datetime, timedelta, UTC
from tkinter import ttk, messagebox, filedialog

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from app.db import Database
from app.models import Country, Region, WeatherStation, MeasurementParameter
from app.services.analytics import Analytics

from app.services.export import export_csv


LABELS = {
    "country": "Страна",
    "region": "Регион",
    "station": "Метеостанция",
    "parameter": "Параметр",
    "start": "Дата начала",
    "end": "Дата окончания",
    "start2": "Начало второго периода",
    "end2": "Конец второго периода",
    "param_level": "Пороговое значение",
    "count_min": "Минимум превышений",
}


class AnalyticsFrame(ttk.Frame):
    def __init__(self, parent, db: Database):
        super().__init__(parent)

        self.db = db

        analytics = Analytics()

        self.reports = {
            "Статистика по регионам": (
                analytics.get_region_statistics_stmt,
                ["country", "parameter", "start", "end"],
            ),
            "Превышение порога": (
                analytics.get_limit_situations_stmt,
                ["region", "parameter", "start", "end", "param_level", "count_min"],
            ),
            "Сравнение периодов": (
                analytics.compare_periods,
                ["region", "parameter", "start", "end", "start2", "end2"],
            ),
            "Экстремальные показатели": (
                analytics.get_extreme_values,
                ["country", "region", "start", "end"],
            ),
            "Динамика показателей по дням": (
                analytics.get_daily_statistics,
                ["station", "parameter", "start", "end"],
            ),
        }

        self.fields = {}
        self.options = {}

        self.create_widgets()
        self.load_options()
        self.change_report()

    def create_widgets(self):
        ttk.Label(
            self,
            text="Аналитические отчёты",
            font=("Segoe UI", 18, "bold"),
        ).pack(anchor="w", pady=(0, 15))

        toolbar = ttk.Frame(self)
        toolbar.pack(fill="x")

        ttk.Label(
            toolbar,
            text="Отчёт",
        ).pack(side="left")

        self.report_selector = ttk.Combobox(
            toolbar,
            values=list(self.reports),
            state="readonly",
            width=40,
        )
        self.report_selector.pack(side="left", padx=10)
        self.report_selector.current(0)

        self.report_selector.bind(
            "<<ComboboxSelected>>",
            self.change_report,
        )

        ttk.Button(
            toolbar,
            text="Сформировать",
            command=self.run_report,
        ).pack(side="left", padx=10)

        self.export_button = ttk.Button(
            toolbar,
            text="Экспорт CSV",
            command=self.export_report,
            state="disabled",
        )
        self.export_button.pack(side="left", padx=10)

        self.filters = ttk.LabelFrame(
            self,
            text="Параметры отчёта",
            padding=10,
        )
        self.filters.pack(fill="x", pady=15)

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

        self.result_label = ttk.Label(self)
        self.result_label.pack(anchor="w", pady=10)

    def load_options(self):
        self.options = {
            "country": {},
            "region": {},
            "station": {},
            "parameter": {},
        }

        try:
            with self.db.get_session() as sess:
                countries = sess.scalars(select(Country).order_by(Country.name)).all()
                regions = sess.scalars(select(Region).order_by(Region.name)).all()
                stations = sess.scalars(select(WeatherStation).order_by(WeatherStation.name)).all()
                parameters = sess.scalars(select(MeasurementParameter).order_by(MeasurementParameter.name)).all()

                self.options["country"] = {country.name: country.id for country in countries}
                self.options["region"] = {f"{region.name} (ID: {region.id})": region.id for region in regions}
                self.options["station"] = {f"{station.name} (ID: {station.id})": station.id for station in stations}
                self.options["parameter"] = {parameter.name: parameter.id for parameter in parameters}

                self.regions = regions

        except SQLAlchemyError:
            messagebox.showerror(
                "Ошибка",
                "Не удалось загрузить справочники",
            )
            self.regions = []

    def change_report(self, event=None):
        self.export_button.configure(state="disabled")
        for widget in self.filters.winfo_children():
            widget.destroy()

        self.fields.clear()

        self.table.delete(*self.table.get_children())
        self.table.configure(columns=())
        self.result_label.configure(text="")

        report = self.report_selector.get()

        self.query, fields = self.reports[report]

        defaults = {
            "start": "2026-01-01",
            "end": "2026-02-01",
            "start2": "2026-02-01",
            "end2": "2026-04-01",
            "param_level": "10",
            "count_min": "5",
        }

        if report == "Сравнение периодов":
            defaults["end"] = "2026-01-07"

        for i, name in enumerate(fields):
            row = i // 3
            column = i % 3

            container = ttk.Frame(self.filters)
            container.grid(
                row=row,
                column=column,
                padx=10,
                pady=5,
                sticky="w",
            )

            ttk.Label(
                container,
                text=LABELS[name],
            ).pack(anchor="w")

            if name in self.options:
                field = ttk.Combobox(
                    container,
                    values=list(self.options[name]),
                    state="readonly",
                    width=30,
                )

                if self.options[name]:
                    field.current(0)

            else:
                field = ttk.Entry(
                    container,
                    width=33,
                )
                field.insert(0, defaults[name])

            field.pack(anchor="w")

            self.fields[name] = field

        if "country" in self.fields and "region" in self.fields:
            self.fields["country"].bind(
                "<<ComboboxSelected>>",
                self.change_country,
            )
            self.change_country()

        ttk.Label(
            self.filters,
            text="Формат даты: ГГГГ-ММ-ДД. Время UTC.",
        ).grid(
            row=3,
            column=0,
            columnspan=3,
            sticky="w",
            padx=10,
            pady=5,
        )

    def change_country(self, event=None):
        country = self.fields["country"].get()
        country_id = self.options["country"].get(country)

        regions = ["Все"]

        for region in self.regions:
            if region.country_id == country_id:
                regions.append(
                    f"{region.name} (ID: {region.id})"
                )

        self.fields["region"].configure(values=regions)
        self.fields["region"].current(0)

    def read_params(self):
        args = {}

        for name, field in self.fields.items():
            value = field.get().strip()

            if not value:
                raise ValueError(
                    f"Заполните поле {LABELS[name]}"
                )

            if name == "region" and value == "Все":
                args[name] = None

            elif name in self.options:
                args[name] = self.options[name][value]

            elif name in ("start", "end", "start2", "end2"):
                try:
                    date = datetime.strptime(
                        value,
                        "%Y-%m-%d",
                    ).replace(tzinfo=UTC)

                except ValueError:
                    raise ValueError(
                        "Введите дату в формате ГГГГ-ММ-ДД"
                    )

                if name in ("end", "end2"):
                    date += timedelta(days=1)

                args[name] = date

            elif name == "param_level":
                try:
                    args[name] = float(value.replace(",", "."))
                except ValueError:
                    raise ValueError(
                        "Порог должен быть числом"
                    )

            elif name == "count_min":
                try:
                    args[name] = int(value)
                except ValueError:
                    raise ValueError(
                        "Количество превышений должно быть целым числом"
                    )

                if args[name] < 1:
                    raise ValueError(
                        "Количество превышений должно быть больше нуля"
                    )

        if args["start"] >= args["end"]:
            raise ValueError("Некорректный период")

        if "start2" in args:
            if args["start2"] >= args["end2"]:
                raise ValueError("Некорректный второй период")

        return args

    def run_report(self):
        try:
            args = self.read_params()

            stmt = self.query(**args)

            with self.db.get_session() as sess:
                result = sess.execute(stmt)

                columns = list(result.keys())
                rows = result.all()

            self.show_result(columns, rows)

        except ValueError as error:
            messagebox.showerror(
                "Ошибка",
                str(error),
            )

        except SQLAlchemyError:
            messagebox.showerror(
                "Ошибка",
                "Не удалось сформировать отчёт",
            )

    def show_result(self, columns, rows):
        self.table.delete(*self.table.get_children())
        self.table.configure(columns=columns)

        for column in columns:
            self.table.heading(
                column,
                text=column,
            )

            self.table.column(
                column,
                width=160,
                minwidth=80,
            )

        for row in rows:
            values = []

            for value in row:
                if value is None:
                    value = "—"
                elif isinstance(value, float):
                    value = round(value, 2)

                values.append(value)

            self.table.insert(
                "",
                "end",
                values=values,
            )
        if rows:
            self.export_button.configure(state="normal")
            self.result_label.configure(
                text=f"Количество записей: {len(rows)}"
            )
        else:
            self.export_button.configure(state="disabled")
            self.result_label.configure(
                text="По заданным параметрам данные не найдены"
            )

    def export_report(self):
        filepath = filedialog.asksaveasfilename(
            title="Сохранить отчёт",
            defaultextension=".csv",
            filetypes=[("CSV", "*.csv")],
            initialfile=self.report_selector.get(),
        )

        if filepath:
            columns = self.table["columns"]

            rows = []

            for item in self.table.get_children():
                values = self.table.item(item, "values")
                rows.append(values)

            try:
                export_csv(filepath, columns, rows)

                messagebox.showinfo(
                    "Успешно",
                    "Отчёт успешно сохранён",
                )

            except OSError as error:
                messagebox.showerror(
                    "Ошибка",
                    f"Не удалось сохранить файл: {error}",
                )