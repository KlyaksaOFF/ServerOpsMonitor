import logging

from sqlalchemy import select

from db.models import Admins

logger = logging.getLogger(__name__)


async def get_admin_by_user_id(user_id, session):
    logger.debug("Выполняется метод get_admin_by_user_id")
    try:
        process_filter_current_admin = await session.execute(
            select(Admins).filter_by(user_id=user_id))

        result_current_admin = process_filter_current_admin.scalar_one_or_none()
        logger.debug("Метод get_admin_by_user_id успешно выполнен")
        return result_current_admin
    except Exception:
        logger.exception("При выполнении метода get_admin_by_user_id возникла ошибка")