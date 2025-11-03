import os
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from app.models.base import Base
from app.models.mixins import TimeStampMixin


class User(TimeStampMixin, Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)

    username = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)
    avatar_id = Column(ForeignKey('files.id', use_alter=True), nullable=True)
    birthday = Column(DateTime(timezone=True), nullable=True)
    first_name = Column(String, nullable=True)
    last_name = Column(String, nullable=True)

    messages = relationship(
        'Message',
        back_populates='user'
    )

    files = relationship(
        'File',
        back_populates='user',
        cascade='all, delete-orphan',
        foreign_keys='[File.user_id]'
    )

    avatar = relationship(
        'File',
        foreign_keys=[avatar_id],
        uselist=False
    )

    @property
    def avatar_url(self):
        if self.avatar and self.avatar.file_path:
            unique_filename = os.path.basename(self.avatar.file_path)
            return f'/media/{unique_filename}'
        return None
