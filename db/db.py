import logging
from os import getenv

from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from db.models import Base

logger = logging.getLogger(__name__)


load_dotenv()
admin_id = int(getenv("ADMIN_ID"))

engine = create_async_engine(getenv("DATABASE_URL"), echo=False)
async_session = async_sessionmaker(engine, expire_on_commit=False)


async def init_db():
    from repositories.admins import init_admin
    logger.info('начинаем выполнение функции init_db')
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.debug("ID администратора: %s (%s)", admin_id, type(admin_id))
    await init_admin(user_id=admin_id)
    logger.info('функция init_db выполнена')

