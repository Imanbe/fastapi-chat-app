from sqlalchemy import Column, DateTime, func
from sqlalchemy.orm import declared_attr


class TimeStampMixin:
    @declared_attr
    def created_at(self):
        return Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    @declared_attr
    def updated_at(self):
        return Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
