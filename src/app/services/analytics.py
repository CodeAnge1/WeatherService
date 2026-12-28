from sqlalchemy import select, func, or_, and_

from app.models import (
    Measurement as M,
    WeatherStation as S,
    MeasurementParameter as P,
    MeasurementUnit as U,
    Region,
)


class Analytics:
    def __init__(self):
        pass

    def get_region_statistics_stmt(self, country, parameter, start, end):
        stmt = (
            select(
                Region.name.label("Регион"),
                func.count().label("Кол-во замеров"),
                func.min(M.value).label("Минимум"),
                func.avg(M.value).label("Среднее"),
                func.max(M.value).label("Максимум"),
            )
            .select_from(M)
            .join(M.station)
            .join(S.region)
            .where(
                Region.country_id == country,
                M.parameter_id == parameter,
                M.measured_at >= start,
                M.measured_at < end,
            )
            .group_by(Region.id, Region.name)
            .order_by(Region.name)
        )
        return stmt

    def get_limit_situations_stmt(self, region, parameter, start, end, param_level, count_min):
        count = func.count()

        stmt = (
            select(
                S.name.label("Станция"),
                S.id.label("ID"),
                count.label("Превышений"),
                func.max(M.value).label("Максимум"),
            )
            .select_from(M)
            .join(M.station)
            .where(
                S.region_id == region,
                M.parameter_id == parameter,
                M.measured_at >= start,
                M.measured_at < end,
                M.value > param_level,
            )
            .group_by(S.id, S.name)
            .having(count >= count_min)
            .order_by(count.desc(), S.id)
        )
        return stmt

    def compare_periods(self, region, parameter, start, end, start2, end2):
        first = and_(
            (M.measured_at >= start),
            (M.measured_at < end)
        )

        second = and_(
            (M.measured_at >= start2),
            (M.measured_at < end2)
        )

        avg_first = func.avg(M.value).filter(first)
        avg_second = func.avg(M.value).filter(second)

        stmt = (
            select(
                S.name.label("Станция"),
                S.id.label("ID"),
                avg_first.label("Среднее 1"),
                avg_second.label("Среднее 2"),
                (avg_second - avg_first).label("Разница"),
            )
            .select_from(M)
            .join(M.station)
            .where(
                S.region_id == region,
                M.parameter_id == parameter,
                or_(first, second),
            )
            .group_by(S.id, S.name)
            .order_by(S.name, S.id)
        )
        return stmt

    def get_extreme_values(self, country, region, start, end):
        minimum = func.min(M.value)
        average = func.avg(M.value)
        maximum = func.max(M.value)

        stmt = (
            select(
                P.name.label("Параметр"),
                U.symbol.label("Единица"),
                minimum.label("Минимум"),
                average.label("Среднее"),
                maximum.label("Максимум"),
            )
            .select_from(M)
            .join(M.station)
            .join(S.region)
            .join(M.parameter)
            .join(P.unit)
            .where(
                Region.country_id == country,
                M.measured_at >= start,
                M.measured_at < end,
            )
            .group_by(P.id, P.name, U.symbol)
            .order_by(P.name)
        )

        if region is not None:
            stmt = stmt.where(S.region_id == region)
        return stmt

    def get_daily_statistics(self, station, parameter, start, end):
        day = func.date(func.timezone("UTC", M.measured_at))

        stmt = (
            select(
                day.label("Дата"),
                func.min(M.value).label("Минимум"),
                func.avg(M.value).label("Среднее"),
                func.max(M.value).label("Максимум"),
            )
            .where(
                M.station_id == station,
                M.parameter_id == parameter,
                M.measured_at >= start,
                M.measured_at < end,
            )
            .group_by(day)
            .order_by(day)
        )
        return stmt
