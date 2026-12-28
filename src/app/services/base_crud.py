from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models import Base


class BaseCRUD:
    def __init__(self, model: type[Base]):
        self.model = model
        self.primary_key = model.__table__.primary_key.columns[0]

    def get_data(self, sess: Session, limit: int = 50, offset: int = 0):
        stmt = select(self.model).order_by(self.primary_key).limit(limit).offset(offset)
        return sess.scalars(stmt).all()

    def get_by_id(self, sess: Session, record_id: int):
        return sess.get(self.model, record_id)

    def get_count(self, sess: Session) -> int:
        stmt = select(func.count()).select_from(self.model)
        return sess.scalar(stmt)

    def create(self, sess: Session, data: dict):
        new_rec = self.model(**data)
        sess.add(new_rec)
        sess.flush()
        return new_rec

    def delete(self, sess: Session, rec: Base) -> None:
        sess.delete(rec)

    def update(self, sess: Session, rec: Base, data: dict) -> None:
        for attr, value in data.items():
            setattr(rec, attr, value)
        sess.flush()
