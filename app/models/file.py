from sqlalchemy import Column, String, Integer, ForeignKey
from sqlalchemy.orm import relationship
from app.models.base import Base
from app.models.message import message_attachments
from app.models.mixins import TimeStampMixin


class File(TimeStampMixin, Base):
    __tablename__ = 'files'

    id = Column(Integer, primary_key=True)
    user_id = Column(ForeignKey('users.id'))

    filename = Column(String, nullable=False)
    file_path = Column(String, unique=True, nullable=False)
    content_type = Column(String)
    file_size_bytes = Column(Integer)

    user = relationship(
        'User',
        back_populates='files',
        foreign_keys=[user_id]
    )

    messages = relationship(
        'Message',
        secondary=message_attachments,
        back_populates='files',
    )
