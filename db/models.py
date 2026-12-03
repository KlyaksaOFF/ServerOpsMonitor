from sqlalchemy import BigInteger, Boolean, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class ServerList(Base):
    __tablename__ = 'server_list'

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(45), default='root')
    ip: Mapped[str] = mapped_column(String(45))
    password: Mapped[str] = mapped_column(String())
    user_id: Mapped[int] = mapped_column(BigInteger)
    ping: Mapped[str] = mapped_column(String(20), nullable=True)
    uptime: Mapped[str] = mapped_column(String(100), nullable=True)
    msg: Mapped[str] = mapped_column(String(1000), nullable=True)
    autocheck: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )


class Admins(Base):
    __tablename__ = 'admins'

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(BigInteger, unique=True)


class TerminalConnect(Base):
    __tablename__ = 'terminal'

    id: Mapped[int] = mapped_column(primary_key=True)
    ip: Mapped[str] = mapped_column(String(45))
    password: Mapped[str] = mapped_column(String())
    user_id: Mapped[int] = mapped_column(BigInteger)