from tkinter import ttk, messagebox, Toplevel

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError, IntegrityError

from app.db import Database
from app.services import WeatherStationCRUD
from app.models import WeatherStation, Country, Region, StationStatus

from .table import TableFrame


class StationsFrame(TableFrame):
    def __init__(self, parent, db: Database):
        columns = {
            "id": "ID",
            "name": "Название",
            "region_id": "Регион",
            "latitude": "Широта",
            "longitude": "Долгота",
            "altitude": "Высота, м",
            "status_id": "Статус",
        }

        super().__init__(
            parent,
            db,
            WeatherStationCRUD(),
            columns,
        )

        self.create_toolbar()
        self.create_filters()
        self.load_directories()
        self.load_data()

    def get_values(self, station: WeatherStation):
        return (
            station.id,
            station.name,
            station.region.name,
            station.latitude,
            station.longitude,
            station.altitude,
            station.status.name,
        )

    def create_toolbar(self):
        ttk.Label(
            self.toolbar,
            text="Метеостанции",
            font=("Segoe UI", 18, "bold"),
        ).pack(side="left")

        if self.db.role == "admin":
            ttk.Button(
                self.toolbar,
                text="Добавить",
                command=self.create_station,
            ).pack(side="left", padx=5)

            ttk.Button(
                self.toolbar,
                text="Изменить",
                command=self.edit_station,
            ).pack(side="left", padx=5)

            ttk.Button(
                self.toolbar,
                text="Удалить",
                command=self.delete_station,
            ).pack(side="left", padx=5)

    def create_filters(self):
        ttk.Label(
            self.filter_panel,
            text="Название",
        ).grid(row=0, column=0, sticky="w")

        self.name_filter = ttk.Entry(
            self.filter_panel,
            width=22,
        )
        self.name_filter.grid(row=1, column=0, padx=(0, 10))

        ttk.Label(
            self.filter_panel,
            text="Страна",
        ).grid(row=0, column=1, sticky="w")

        self.country_filter = ttk.Combobox(
            self.filter_panel,
            state="readonly",
            width=18,
        )
        self.country_filter.grid(row=1, column=1, padx=(0, 10))

        ttk.Label(
            self.filter_panel,
            text="Регион",
        ).grid(row=0, column=2, sticky="w")

        self.region_filter = ttk.Combobox(
            self.filter_panel,
            state="readonly",
            width=27,
        )
        self.region_filter.grid(row=1, column=2, padx=(0, 10))

        ttk.Label(
            self.filter_panel,
            text="Статус",
        ).grid(row=0, column=3, sticky="w")

        self.status_filter = ttk.Combobox(
            self.filter_panel,
            state="readonly",
            width=18,
        )
        self.status_filter.grid(row=1, column=3, padx=(0, 10))

        ttk.Button(
            self.filter_panel,
            text="Найти",
            command=self.search,
        ).grid(row=1, column=4, padx=5)

        ttk.Button(
            self.filter_panel,
            text="Сбросить",
            command=self.clear_filters,
        ).grid(row=1, column=5, padx=5)

        self.country_filter.bind(
            "<<ComboboxSelected>>",
            self.update_regions,
        )

        self.name_filter.bind(
            "<Return>",
            lambda event: self.search(),
        )

    def load_directories(self):
        try:
            with self.db.get_session() as sess:
                countries = sess.scalars(
                    select(Country).order_by(Country.name)
                ).all()

                statuses = sess.scalars(
                    select(StationStatus).order_by(StationStatus.name)
                ).all()

            self.countries = {
                country.name: country.id
                for country in countries
            }

            self.statuses = {
                status.name: status.id
                for status in statuses
            }

            self.country_filter["values"] = [
                "Все",
                *self.countries,
            ]

            self.status_filter["values"] = [
                "Все",
                *self.statuses,
            ]

            self.country_filter.current(0)
            self.status_filter.current(0)

            self.update_regions()

        except SQLAlchemyError:
            messagebox.showerror(
                "Ошибка",
                "Не удалось загрузить справочники",
            )

    def update_regions(self, event=None):
        country_id = self.countries.get(
            self.country_filter.get()
        )

        stmt = select(Region).order_by(Region.name)

        if country_id is not None:
            stmt = stmt.where(
                Region.country_id == country_id
            )

        try:
            with self.db.get_session() as sess:
                regions = sess.scalars(stmt).all()

            self.regions = {
                f"{region.name} ({region.id})": region.id
                for region in regions
            }

            self.region_filter["values"] = [
                "Все",
                *self.regions,
            ]

            self.region_filter.current(0)

        except SQLAlchemyError:
            messagebox.showerror(
                "Ошибка",
                "Не удалось загрузить регионы",
            )

    def search(self):
        filters = {
            "name": self.name_filter.get().strip(),
            "country_id": self.countries.get(
                self.country_filter.get()
            ),
            "region_id": self.regions.get(
                self.region_filter.get()
            ),
            "status_id": self.statuses.get(
                self.status_filter.get()
            ),
        }

        self.apply_filters(filters)

    def clear_filters(self):
        self.name_filter.delete(0, "end")

        self.country_filter.current(0)
        self.status_filter.current(0)

        self.update_regions()
        self.reset_filters()

    def create_station(self):
        StationDialog(
            self,
            self.db,
            self.crud,
            self.load_data,
        )

    def edit_station(self):
        station_id = self.get_selected_id()

        if station_id is not None:
            StationDialog(
                self,
                self.db,
                self.crud,
                self.load_data,
                station_id,
            )

    def delete_station(self):
        station_id = self.get_selected_id()

        if station_id is not None:
            confirmed = messagebox.askyesno(
                "Подтверждение удаления",
                "Вы действительно хотите удалить метеостанцию?",
            )

            if confirmed:
                try:
                    with self.db.get_session() as sess, sess.begin():
                        station = self.crud.get_by_id(
                            sess,
                            station_id,
                        )

                        if station is None:
                            raise ValueError("Станция не найдена")

                        self.crud.delete(sess, station)

                    if len(self.table.get_children()) == 1 and self.page > 1:
                        self.page -= 1

                    self.load_data()

                except ValueError as error:
                    messagebox.showerror("Ошибка", str(error))

                except IntegrityError:
                    messagebox.showerror(
                        "Ошибка",
                        "Невозможно удалить станцию, "
                        "поскольку существуют связанные записи",
                    )

                except SQLAlchemyError:
                    messagebox.showerror(
                        "Ошибка",
                        "Не удалось удалить станцию",
                    )


class StationDialog(Toplevel):
    def __init__(self,
                 parent,
                 db: Database,
                 crud: WeatherStationCRUD,
                 on_success,
                 station_id: int | None = None):
        super().__init__(parent)

        self.db = db
        self.crud = crud
        self.on_success = on_success
        self.station_id = station_id

        self.resizable(False, False)
        self.transient(parent.winfo_toplevel())

        if self.station_id is None:
            self.title("Добавление метеостанции")
        else:
            self.title("Редактирование метеостанции")

        self.create_widgets()

        try:
            self.load_directories()

            if self.station_id is not None:
                self.load_station()

            self.grab_set()

        except (SQLAlchemyError, ValueError):
            messagebox.showerror(
                "Ошибка",
                "Не удалось загрузить данные станции",
                parent=self,
            )
            self.destroy()

    def create_widgets(self):
        container = ttk.Frame(self, padding=20)
        container.pack()

        ttk.Label(container, text="Название").pack(anchor="w")

        self.name_entry = ttk.Entry(container, width=40)
        self.name_entry.pack(pady=(5, 10))

        ttk.Label(container, text="Регион").pack(anchor="w")

        self.region_entry = ttk.Combobox(
            container,
            width=37,
            state="readonly",
        )
        self.region_entry.pack(pady=(5, 10))

        ttk.Label(container, text="Широта").pack(anchor="w")

        self.latitude_entry = ttk.Entry(container, width=40)
        self.latitude_entry.pack(pady=(5, 10))

        ttk.Label(container, text="Долгота").pack(anchor="w")

        self.longitude_entry = ttk.Entry(container, width=40)
        self.longitude_entry.pack(pady=(5, 10))

        ttk.Label(container, text="Высота, м").pack(anchor="w")

        self.altitude_entry = ttk.Entry(container, width=40)
        self.altitude_entry.pack(pady=(5, 10))

        ttk.Label(container, text="Статус").pack(anchor="w")

        self.status_entry = ttk.Combobox(
            container,
            width=37,
            state="readonly",
        )
        self.status_entry.pack(pady=(5, 15))

        ttk.Button(
            container,
            text="Сохранить",
            command=self.save,
        ).pack(fill="x")

    def load_directories(self):
        with self.db.get_session() as sess:
            regions = sess.scalars(
                select(Region).order_by(Region.name)
            ).all()

            statuses = sess.scalars(
                select(StationStatus).order_by(StationStatus.name)
            ).all()

        self.regions = {
            f"{region.name} ({region.id})": region.id
            for region in regions
        }

        self.statuses = {
            status.name: status.id
            for status in statuses
        }

        self.region_entry["values"] = list(self.regions)
        self.status_entry["values"] = list(self.statuses)

    def load_station(self):
        with self.db.get_session() as sess:
            station = self.crud.get_by_id(sess, self.station_id)

        if station is None:
            raise ValueError("Станция не найдена")

        self.name_entry.insert(0, station.name)

        self.region_entry.set(
            f"{station.region.name} ({station.region_id})"
        )

        self.latitude_entry.insert(0, str(station.latitude))
        self.longitude_entry.insert(0, str(station.longitude))
        self.altitude_entry.insert(0, str(station.altitude))

        self.status_entry.set(station.status.name)

    def save(self):
        try:
            name = self.name_entry.get().strip()

            region_id = self.regions.get(
                self.region_entry.get()
            )

            status_id = self.statuses.get(
                self.status_entry.get()
            )

            if region_id is None:
                raise ValueError("Выберите регион")

            if status_id is None:
                raise ValueError("Выберите статус")

            try:
                latitude = float(self.latitude_entry.get().replace(",", "."))
                longitude = float(self.longitude_entry.get().replace(",", "."))
                altitude = float(self.altitude_entry.get().replace(",", "."))

            except ValueError:
                raise ValueError(
                    "Широта, долгота и высота должны быть числами"
                )

            with self.db.get_session() as sess, sess.begin():
                if self.station_id is None:
                    self.crud.create(
                        sess,
                        name,
                        region_id,
                        latitude,
                        longitude,
                        altitude,
                        status_id,
                    )
                else:
                    station = self.crud.get_by_id(
                        sess,
                        self.station_id,
                    )

                    if station is None:
                        raise ValueError("Станция не найдена")

                    self.crud.update(
                        sess,
                        station,
                        name,
                        region_id,
                        latitude,
                        longitude,
                        altitude,
                        status_id,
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
                "Нарушение ограничений целостности данных",
                parent=self,
            )

        except SQLAlchemyError:
            messagebox.showerror(
                "Ошибка",
                "Не удалось сохранить метеостанцию",
                parent=self,
            )