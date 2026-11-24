from decimal import Decimal

from relational_store.database import create_schema, make_session_factory
from relational_store.services import StoreService

engine = create_schema("sqlite:///./store.db")
SessionFactory = make_session_factory(engine)

with SessionFactory() as session:
    service = StoreService(session)
    order = service.place_order(
        customer_id=1,
        items=[(1, 2)],  # (book_id, quantity)
    )
    print(order.id, order.total)