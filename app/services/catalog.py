from sqlalchemy import select

from app.extensions import db
from app.models.business import BusinessService


def get_active_business_services():
    return db.session.scalars(
        select(BusinessService)
        .where(BusinessService.is_active.is_(True))
        .order_by(
            BusinessService.display_order.asc(),
            BusinessService.name.asc(),
        )
    ).all()
