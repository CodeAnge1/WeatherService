from datetime import datetime, time, UTC
from math import isfinite

from tkinter import ttk, messagebox, Toplevel

from sqlalchemy import select
from sqlalchemy.orm import joinedload
from sqlalchemy.exc import SQLAlchemyError, IntegrityError

from app.db import Database
from app.services import MeasurementCRUD
from app.models import (
    Measurement,
    MeasurementParameter,
    WeatherStation,
)

from .table import TableFrame


class MeasurementsFrame(TableFrame):
    def __init__(self, parent, db: Database):
        columns = {
            "id": "ID",
            "station_id": "Метеостанция",
            "parameter_id": "Параметр",
            "measured_at": "Дата и время (UTC)",
            "value": "Значение",
        }

        super().__init__(
            parent,
            db,
            MeasurementCRUD(),
            columns,
        )

        self.stations = {}
        self.parameters = {}

        self.create_toolbar()
        self.create_filters()
        self.load_directories()
        self.load_data()

    def get_values(self, measurement: Measurement):
        return (
            measurement.id,
            measurement.station.name,
            measurement.parameter.name,
            measurement.measured_at.astimezone(UTC).strftime(
                "%d.%m.%Y %H:%M:%S"
            ),
            f"{measurement.value} {measurement.parameter.unit.symbol}",
        )

    def create_toolbar(self):
        ttk.Label(
            self.toolbar,
            text="Измерения",
            font=("Segoe UI", 18, "bold"),
        ).pack(side="left")

        if self.db.role in ("admin", "meteorologist"):
            ttk.Button(
                self.toolbar,
                text="Добавить",
                command=self.create_measurement,
            ).pack(side="left", padx=5)

            ttk.Button(
                self.toolbar,
                text="Изменить",
                command=self.edit_measurement,
            ).pack(side="left", padx=5)

        if self.db.role == "admin":
            ttk.Button(
                self.toolbar,
                text="Удалить",
                command=self.delete_measurement,
            ).pack(side="left", padx=5)

    def create_filters(self):
        ttk.Label(
            self.filter_panel,
            text="Метеостанция",
        ).grid(row=0, column=0, sticky="w")

        self.station_filter = ttk.Combobox(
            self.filter_panel,
            width=28,
        )
        self.station_filter.grid(row=1, column=0, padx=(0, 10))

        ttk.Label(
            self.filter_panel,
            text="Параметр",
        ).grid(row=0, column=1, sticky="w")

        self.parameter_filter = ttk.Combobox(
            self.filter_panel,
            state="readonly",
            width=25,
        )
        self.parameter_filter.grid(row=1, column=1, padx=(0, 10))

        ttk.Label(
            self.filter_panel,
            text="Дата от (ДД.ММ.ГГГГ)",
        ).grid(row=0, column=2, sticky="w")

        self.date_from = ttk.Entry(
            self.filter_panel,
            width=18,
        )
        self.date_from.grid(row=1, column=2, padx=(0, 10))

        ttk.Label(
            self.filter_panel,
            text="Дата до (ДД.ММ.ГГГГ)",
        ).grid(row=0, column=3, sticky="w")

        self.date_to = ttk.Entry(
            self.filter_panel,
            width=18,
        )
        self.date_to.grid(row=1, column=3, padx=(0, 10))

        ttk.Label(
            self.filter_panel,
            text="Минимальное значение",
        ).grid(row=2, column=0, sticky="w", pady=(10, 0))

        self.min_value = ttk.Entry(
            self.filter_panel,
            width=30,
        )
        self.min_value.grid(row=3, column=0, padx=(0, 10))

        ttk.Label(
            self.filter_panel,
            text="Максимальное значение",
        ).grid(row=2, column=1, sticky="w", pady=(10, 0))

        self.max_value = ttk.Entry(
            self.filter_panel,
            width=27,
        )
        self.max_value.grid(row=3, column=1, padx=(0, 10))

        ttk.Button(
            self.filter_panel,
            text="Найти",
            command=self.search,
        ).grid(row=3, column=2, sticky="w")

        ttk.Button(
            self.filter_panel,
            text="Сбросить",
            command=self.clear_filters,
        ).grid(row=3, column=3, sticky="w")

        self.station_filter.bind(
            "<KeyRelease>",
            self.search_station,
        )

    def load_directories(self):
        try:
            with self.db.get_session() as sess:
                stations = sess.execute(
                    select(WeatherStation.id, WeatherStation.name)
                    .order_by(WeatherStation.name)
                ).all()

                parameters = sess.scalars(
                    select(MeasurementParameter)
                    .order_by(MeasurementParameter.name)
                ).all()

            self.stations = {
                f"{station.name} ({station.id})": station.id
                for station in stations
            }

            self.parameters = {
                parameter.name: parameter.id
                for parameter in parameters
            }

            self.station_filter["values"] = [
                "Все",
                *self.stations,
            ]

            self.parameter_filter["values"] = [
                "Все",
                *self.parameters,
            ]

            self.station_filter.current(0)
            self.parameter_filter.current(0)

        except SQLAlchemyError:
            messagebox.showerror(
                "Ошибка",
                "Не удалось загрузить справочники",
            )

    def search_station(self, event=None):
        name = self.station_filter.get().lower().strip()

        stations = [
            station
            for station in self.stations
            if name in station.lower()
        ]

        self.station_filter["values"] = [
            "Все",
            *stations,
        ]

    def search(self):
        try:
            station = self.station_filter.get().strip()

            if station and station != "Все" and station not in self.stations:
                raise ValueError("Выберите метеостанцию из списка")

            measured_from = None
            measured_to = None
            min_value = None
            max_value = None

            try:
                if self.date_from.get().strip():
                    measured_from = datetime.strptime(
                        self.date_from.get().strip(),
                        "%d.%m.%Y",
                    ).replace(tzinfo=UTC)

                if self.date_to.get().strip():
                    end_date = datetime.strptime(
                        self.date_to.get().strip(),
                        "%d.%m.%Y",
                    ).date()

                    measured_to = datetime.combine(
                        end_date,
                        time.max,
                        tzinfo=UTC,
                    )

            except ValueError:
                raise ValueError("Введите дату в формате ДД.ММ.ГГГГ")

            try:
                if self.min_value.get().strip():
                    min_value = float(
                        self.min_value.get().replace(",", ".")
                    )

                if self.max_value.get().strip():
                    max_value = float(
                        self.max_value.get().replace(",", ".")
                    )

            except ValueError:
                raise ValueError("Границы значений должны быть числами")

            if min_value is not None and not isfinite(min_value):
                raise ValueError("Некорректное минимальное значение")

            if max_value is not None and not isfinite(max_value):
                raise ValueError("Некорректное максимальное значение")

            if measured_from and measured_to:
                if measured_from > measured_to:
                    raise ValueError("Начальная дата позже конечной")

            if min_value is not None and max_value is not None:
                if min_value > max_value:
                    raise ValueError(
                        "Минимальное значение больше максимального"
                    )

            filters = {
                "station_id": self.stations.get(station),
                "parameter_id": self.parameters.get(
                    self.parameter_filter.get()
                ),
                "measured_from": measured_from,
                "measured_to": measured_to,
                "min_value": min_value,
                "max_value": max_value,
            }

            self.apply_filters(filters)

        except ValueError as error:
            messagebox.showerror("Ошибка", str(error))

    def clear_filters(self):
        self.station_filter["values"] = [
            "Все",
            *self.stations,
        ]

        self.station_filter.current(0)
        self.parameter_filter.current(0)

        self.date_from.delete(0, "end")
        self.date_to.delete(0, "end")
        self.min_value.delete(0, "end")
        self.max_value.delete(0, "end")

        self.reset_filters()

    def create_measurement(self):
        MeasurementDialog(
            self,
            self.db,
            self.crud,
            self.stations,
            self.load_data,
        )

    def edit_measurement(self):
        measurement_id = self.get_selected_id()

        if measurement_id is not None:
            MeasurementDialog(
                self,
                self.db,
                self.crud,
                self.stations,
                self.load_data,
                measurement_id,
            )

    def delete_measurement(self):
        measurement_id = self.get_selected_id()

        if measurement_id is not None:
            confirmed = messagebox.askyesno(
                "Подтверждение удаления",
                "Вы действительно хотите удалить измерение?",
            )

            if confirmed:
                try:
                    with self.db.get_session() as sess, sess.begin():
                        measurement = self.crud.get_by_id(
                            sess,
                            measurement_id,
                        )

                        if measurement is None:
                            raise ValueError("Измерение не найдено")

                        self.crud.delete(sess, measurement)

                    if len(self.table.get_children()) == 1 and self.page > 1:
                        self.page -= 1

                    self.load_data()

                except ValueError as error:
                    messagebox.showerror("Ошибка", str(error))

                except SQLAlchemyError:
                    messagebox.showerror(
                        "Ошибка",
                        "Не удалось удалить измерение",
                    )

class MeasurementDialog(Toplevel):
    def __init__(self,
                 parent,
                 db: Database,
                 crud: MeasurementCRUD,
                 stations: dict,
                 on_success,
                 measurement_id: int | None = None):
        super().__init__(parent)

        self.db = db
        self.crud = crud
        self.stations = stations
        self.on_success = on_success
        self.measurement_id = measurement_id

        self.resizable(False, False)
        self.transient(parent.winfo_toplevel())

        if self.measurement_id is None:
            self.title("Добавление измерения")
        else:
            self.title("Редактирование измерения")

        self.create_widgets()

        try:
            self.load_directories()

            if self.measurement_id is not None:
                self.load_measurement()
            else:
                self.date_entry.insert(
                    0,
                    datetime.now(UTC).strftime("%d.%m.%Y %H:%M:%S"),
                )

            self.grab_set()

        except (SQLAlchemyError, ValueError):
            messagebox.showerror(
                "Ошибка",
                "Не удалось загрузить данные измерения",
                parent=self,
            )
            self.destroy()

    def create_widgets(self):
        container = ttk.Frame(self, padding=20)
        container.pack()

        ttk.Label(
            container,
            text="Метеостанция",
        ).pack(anchor="w")

        self.station_entry = ttk.Combobox(
            container,
            width=40,
        )
        self.station_entry.pack(pady=(5, 10))

        ttk.Label(
            container,
            text="Параметр измерения",
        ).pack(anchor="w")

        self.parameter_entry = ttk.Combobox(
            container,
            width=40,
            state="readonly",
        )
        self.parameter_entry.pack(pady=(5, 10))

        ttk.Label(
            container,
            text="Дата и время (UTC)",
        ).pack(anchor="w")

        self.date_entry = ttk.Entry(
            container,
            width=43,
        )
        self.date_entry.pack(pady=(5, 10))

        ttk.Label(
            container,
            text="Значение",
        ).pack(anchor="w")

        self.value_entry = ttk.Entry(
            container,
            width=43,
        )
        self.value_entry.pack(pady=(5, 15))

        ttk.Button(
            container,
            text="Сохранить",
            command=self.save,
        ).pack(fill="x")

        self.station_entry.bind(
            "<KeyRelease>",
            self.search_station,
        )

    def load_directories(self):
        with self.db.get_session() as sess:
            parameters = sess.scalars(
                select(MeasurementParameter)
                .options(joinedload(MeasurementParameter.unit))
                .order_by(MeasurementParameter.name)
            ).all()

        self.parameters = {
            f"{parameter.name} ({parameter.unit.symbol})": parameter.id
            for parameter in parameters
        }

        self.station_entry["values"] = list(self.stations)
        self.parameter_entry["values"] = list(self.parameters)

    def search_station(self, event=None):
        name = self.station_entry.get().lower().strip()

        self.station_entry["values"] = [
            station
            for station in self.stations
            if name in station.lower()
        ]

    def load_measurement(self):
        with self.db.get_session() as sess:
            measurement = self.crud.get_by_id(
                sess,
                self.measurement_id,
            )

        if measurement is None:
            raise ValueError("Измерение не найдено")

        self.station_entry.set(
            f"{measurement.station.name} ({measurement.station_id})"
        )

        self.parameter_entry.set(
            f"{measurement.parameter.name} "
            f"({measurement.parameter.unit.symbol})"
        )

        self.date_entry.insert(
            0,
            measurement.measured_at.astimezone(UTC).strftime(
                "%d.%m.%Y %H:%M:%S"
            ),
        )

        self.value_entry.insert(0, str(measurement.value))

    def save(self):
        try:
            station_id = self.stations.get(
                self.station_entry.get()
            )

            parameter_id = self.parameters.get(
                self.parameter_entry.get()
            )

            if station_id is None:
                raise ValueError("Выберите метеостанцию из списка")

            if parameter_id is None:
                raise ValueError("Выберите параметр измерения")

            try:
                measured_at = datetime.strptime(
                    self.date_entry.get().strip(),
                    "%d.%m.%Y %H:%M:%S",
                ).replace(tzinfo=UTC)

            except ValueError:
                raise ValueError(
                    "Введите дату в формате ДД.ММ.ГГГГ ЧЧ:ММ:СС"
                )

            try:
                value = float(
                    self.value_entry.get().replace(",", ".")
                )

            except ValueError:
                raise ValueError("Значение должно быть числом")

            with self.db.get_session() as sess, sess.begin():
                if self.measurement_id is None:
                    self.crud.create(
                        sess,
                        station_id,
                        parameter_id,
                        measured_at,
                        value,
                    )
                else:
                    measurement = self.crud.get_by_id(
                        sess,
                        self.measurement_id,
                    )

                    if measurement is None:
                        raise ValueError("Измерение не найдено")

                    self.crud.update(
                        sess,
                        measurement,
                        station_id,
                        parameter_id,
                        measured_at,
                        value,
                    )

            self.destroy()
            self.on_success()

        except ValueError as error:
            messagebox.showerror(
                "Ошибка",
                str(error),
                parent=self,
            )

        except IntegrityError:
            messagebox.showerror(
                "Ошибка",
                "Проверьте выбранную станцию и параметр. "
                "Возможно, измерение на указанное время уже существует.",
                parent=self,
            )

        except SQLAlchemyError:
            messagebox.showerror(
                "Ошибка",
                "Не удалось сохранить измерение",
                parent=self,
            )
