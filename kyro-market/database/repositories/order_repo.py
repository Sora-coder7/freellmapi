"""Order repository for KYRO ID MARKET."""
from typing import List, Optional, Tuple
from decimal import Decimal
from datetime import datetime, timedelta

from sqlalchemy import select, func, update, and_, or_, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from database.repositories.base_repo import BaseRepository
from database.models import (
    Order, OrderItem, OrderStatus, Listing, User, Payment, PaymentStatus
)


class OrderRepository(BaseRepository[Order]):
    """Repository for order operations."""

    def __init__(self, session: AsyncSession):
        super().__init__(Order, session)

    async def get_by_order_number(self, order_number: str) -> Optional[Order]:
        """Get order by order number."""
        stmt = select(Order).where(Order.order_number == order_number)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_with_details(self, order_id: int) -> Optional[Order]:
        """Get order with all relations loaded."""
        stmt = (
            select(Order)
            .options(
                selectinload(Order.buyer),
                selectinload(Order.seller),
                selectinload(Order.items).selectinload(OrderItem.listing).selectinload(Listing.category),
                selectinload(Order.items).selectinload(OrderItem.listing).selectinload(Listing.images),
                selectinload(Order.payments),
                selectinload(Order.commissions),
                selectinload(Order.refunds),
                selectinload(Order.disputes),
                selectinload(Order.reviews),
            )
            .where(Order.id == order_id)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def create_order(
        self,
        buyer_id: int,
        seller_id: int,
        items: List[dict],
        subtotal: Decimal,
        commission_amount: Decimal,
        platform_fee: Decimal,
        total_amount: Decimal,
        notes: Optional[str] = None,
        expires_in_hours: int = 24,
    ) -> Order:
        """Create a new order with items."""
        order_number = self.generate_id("ORD")
        expires_at = datetime.utcnow() + timedelta(hours=expires_in_hours)

        order = Order(
            order_number=order_number,
            buyer_id=buyer_id,
            seller_id=seller_id,
            status=OrderStatus.CREATED,
            subtotal=subtotal,
            commission_amount=commission_amount,
            platform_fee=platform_fee,
            total_amount=total_amount,
            notes=notes,
            expires_at=expires_at,
        )
        self.session.add(order)
        await self.session.flush()

        # Create order items
        for item_data in items:
            order_item = OrderItem(
                order_id=order.id,
                listing_id=item_data["listing_id"],
                quantity=item_data["quantity"],
                unit_price=item_data["unit_price"],
                total_price=item_data["total_price"],
                commission_percent=item_data["commission_percent"],
                commission_amount=item_data["commission_amount"],
                seller_earnings=item_data["seller_earnings"],
            )
            self.session.add(order_item)

        await self.session.flush()
        await self.session.refresh(order)
        return order

    async def update_status(self, order_id: int, status: OrderStatus) -> Optional[Order]:
        """Update order status."""
        kwargs = {"status": status}
        if status == OrderStatus.COMPLETED:
            kwargs["completed_at"] = datetime.utcnow()
        elif status == OrderStatus.CANCELLED:
            kwargs["cancelled_at"] = datetime.utcnow()
        return await self.update(order_id, **kwargs)

    async def cancel_order(self, order_id: int, cancelled_by: int, reason: str) -> Optional[Order]:
        """Cancel an order."""
        return await self.update(
            order_id,
            status=OrderStatus.CANCELLED,
            cancelled_at=datetime.utcnow(),
            cancelled_by=cancelled_by,
            cancelled_reason=reason,
        )

    async def mark_payment_verified(self, order_id: int) -> Optional[Order]:
        """Mark order as payment verified."""
        return await self.update_status(order_id, OrderStatus.PAYMENT_VERIFIED)

    async def mark_processing(self, order_id: int) -> Optional[Order]:
        """Mark order as processing."""
        return await self.update_status(order_id, OrderStatus.PROCESSING)

    async def complete_order(self, order_id: int) -> Optional[Order]:
        """Complete an order."""
        return await self.update_status(order_id, OrderStatus.COMPLETED)

    async def get_buyer_orders(
        self,
        buyer_id: int,
        status: Optional[OrderStatus] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Order]:
        """Get buyer's orders."""
        stmt = (
            select(Order)
            .options(
                selectinload(Order.seller).selectinload(User.seller_profile),
                selectinload(Order.items).selectinload(OrderItem.listing).selectinload(Listing.images),
            )
            .where(Order.buyer_id == buyer_id)
        )
        if status:
            stmt = stmt.where(Order.status == status)
        stmt = stmt.order_by(Order.created_at.desc()).offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_seller_orders(
        self,
        seller_id: int,
        status: Optional[OrderStatus] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Order]:
        """Get seller's orders."""
        stmt = (
            select(Order)
            .options(
                selectinload(Order.buyer),
                selectinload(Order.items).selectinload(OrderItem.listing).selectinload(Listing.images),
                selectinload(Order.payments),
            )
            .where(Order.seller_id == seller_id)
        )
        if status:
            stmt = stmt.where(Order.status == status)
        stmt = stmt.order_by(Order.created_at.desc()).offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def count_buyer_orders(self, buyer_id: int, status: Optional[OrderStatus] = None) -> int:
        """Count buyer's orders."""
        stmt = select(func.count()).select_from(Order).where(Order.buyer_id == buyer_id)
        if status:
            stmt = stmt.where(Order.status == status)
        result = await self.session.execute(stmt)
        return result.scalar_one()

    async def count_seller_orders(self, seller_id: int, status: Optional[OrderStatus] = None) -> int:
        """Count seller's orders."""
        stmt = select(func.count()).select_from(Order).where(Order.seller_id == seller_id)
        if status:
            stmt = stmt.where(Order.status == status)
        result = await self.session.execute(stmt)
        return result.scalar_one()

    async def get_orders_by_status(
        self,
        status: OrderStatus,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Order]:
        """Get orders by status."""
        stmt = (
            select(Order)
            .options(
                selectinload(Order.buyer),
                selectinload(Order.seller),
                selectinload(Order.items).selectinload(OrderItem.listing),
            )
            .where(Order.status == status)
            .order_by(Order.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def count_by_status(self, status: OrderStatus) -> int:
        """Count orders by status."""
        stmt = select(func.count()).select_from(Order).where(Order.status == status)
        result = await self.session.execute(stmt)
        return result.scalar_one()

    async def get_expired_pending_orders(self) -> List[Order]:
        """Get orders that are pending payment and expired."""
        stmt = select(Order).where(
            and_(
                Order.status == OrderStatus.AWAITING_PAYMENT,
                Order.expires_at < datetime.utcnow(),
            )
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_seller_earnings_summary(self, seller_id: int) -> dict:
        """Get seller earnings summary."""
        from sqlalchemy import case

        stmt = select(
            func.count(Order.id).label("total_orders"),
            func.coalesce(func.sum(
                case((Order.status == OrderStatus.COMPLETED, Order.seller_earnings), else_=0)
            ), Decimal("0.00")).label("total_earnings"),
            func.coalesce(func.sum(
                case((Order.status.in_([OrderStatus.PROCESSING, OrderStatus.PAYMENT_VERIFIED]), Order.seller_earnings), else_=0)
            ), Decimal("0.00")).label("pending_earnings"),
            func.coalesce(func.sum(
                case((Order.status == OrderStatus.REFUNDED, Order.seller_earnings), else_=0)
            ), Decimal("0.00")).label("refunded_amount"),
        ).where(Order.seller_id == seller_id)

        result = await self.session.execute(stmt)
        row = result.one()

        return {
            "total_orders": row.total_orders or 0,
            "total_earnings": row.total_earnings,
            "pending_earnings": row.pending_earnings,
            "refunded_amount": row.refunded_amount,
            "available_for_withdrawal": row.total_earnings - row.pending_earnings - row.refunded_amount,
        }

    async def get_recent_orders(self, limit: int = 10) -> List[Order]:
        """Get recent orders across all users."""
        stmt = (
            select(Order)
            .options(
                selectinload(Order.buyer),
                selectinload(Order.seller),
                selectinload(Order.items).selectinload(OrderItem.listing),
            )
            .order_by(Order.created_at.desc())
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def search_orders(
        self,
        query: Optional[str] = None,
        status: Optional[OrderStatus] = None,
        buyer_id: Optional[int] = None,
        seller_id: Optional[int] = None,
        date_from: Optional[datetime] = None,
        date_to: Optional[datetime] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> Tuple[List[Order], int]:
        """Search orders with filters."""
        stmt = (
            select(Order)
            .options(
                selectinload(Order.buyer),
                selectinload(Order.seller),
                selectinload(Order.items).selectinload(OrderItem.listing),
            )
        )

        if query:
            stmt = stmt.where(
                or_(
                    Order.order_number.ilike(f"%{query}%"),
                    Order.notes.ilike(f"%{query}%"),
                )
            )

        if status:
            stmt = stmt.where(Order.status == status)

        if buyer_id:
            stmt = stmt.where(Order.buyer_id == buyer_id)

        if seller_id:
            stmt = stmt.where(Order.seller_id == seller_id)

        if date_from:
            stmt = stmt.where(Order.created_at >= date_from)

        if date_to:
            stmt = stmt.where(Order.created_at <= date_to)

        # Count
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = await self.session.scalar(count_stmt) or 0

        stmt = stmt.order_by(Order.created_at.desc()).offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        orders = list(result.scalars().all())

        return orders, total