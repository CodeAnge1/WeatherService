from tkinter import ttk, messagebox

from PIL import Image, ImageDraw, ImageTk
from tkintermapview import TkinterMapView

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from app.db import Database
from app.models import WeatherStation, StationStatus


class HomeFrame(ttk.Frame):
    def __init__(self, parent, db: Database):
        super().__init__(parent)

        self.db = db

        self.map = TkinterMapView(
            self,
            corner_radius=0,
        )
        self.map.pack(fill="both", expand=True)

        self.map.set_position(50.5956, 36.5872)
        self.map.set_zoom(3)

        self.marker_icon = self.create_marker_icon()

        self.load_stations()

    def create_marker_icon(self):
        image = Image.new("RGBA", (8, 8))
        draw = ImageDraw.Draw(image)

        draw.ellipse(
            (0, 0, 7, 7),
            fill="green"
        )

        return ImageTk.PhotoImage(image)

    def load_stations(self):
        stmt = (
            select(
                WeatherStation.latitude,
                WeatherStation.longitude,
            )
            .join(WeatherStation.status)
            .where(StationStatus.name == "Работает")
        )
        try:
            with self.db.get_session() as sess:
                stations = sess.execute(stmt).all()

            for station in stations:
                self.map.set_marker(
                    station.latitude,
                    station.longitude,
                    icon=self.marker_icon,
                )
        except SQLAlchemyError:
            messagebox.showerror(
                "Ошибка",
                "Не удалось загрузить метеостанции",
            )
