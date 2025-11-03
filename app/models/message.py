from sqlalchemy import Column, Integer, ForeignKey, String, Table
from sqlalchemy.orm import relationship

from app.models.base import Base
from app.models.mixins import TimeStampMixin


message_attachments = Table(
    'message_attachments',
    Base.metadata,
    Column('message_id', ForeignKey('messages.id'), primary_key=True),
    Column('file_id', ForeignKey('files.id'), primary_key=True),
    extend_existing=True
)


class Message(TimeStampMixin, Base):
    __tablename__ = 'messages'

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(ForeignKey('users.id'), nullable=False)

    text = Column(String, nullable=True)

    user = relationship('User', back_populates='messages', lazy='selectin')
    files = relationship(
        'File',
        secondary=message_attachments,
        back_populates='messages',
    )
