from sqlalchemy import select

from db.models import Admins


async def get_admin_by_user_id(user_id, session):
    print("Выполняется метод get_admin_by_user_id")
    try:
        process_filter_current_admin = await session.execute(
            select(Admins).filter_by(user_id=user_id))

        result_current_admin = process_filter_current_admin.scalar_one_or_none()
        print("Метод get_admin_by_user_id успешно выполнен")
        return result_current_admin
    except Exception as err:
        print(f"При выполнение метода get_admin_by_user_id, возникла ошибка: {err}")