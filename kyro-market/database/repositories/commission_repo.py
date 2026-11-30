"""Commission repository for KYRO ID MARKET."""
from typing import List, Optional
from decimal import Decimal
from datetime import datetime

from sqlalchemy import select, func, update, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession

from database.repositories.base_repo import BaseRepository
from database.models import Commission, Order, Payment


class CommissionRepository(BaseRepository[Commission]):
    """Repository for commission operations."""

    def __init__(self, session: AsyncSession):
        super().__init__(Commission, session)

    async def create_commission(
        self,
        order_id: int,
        payment_id: int,
        seller_id: int,
        amount: Decimal,
        percent: Decimal,
        commission_type: str = "platform",
    ) -> Commission:
        """Create a new commission record."""
        commission = Commission(
            order_id=order_id,
            payment_id=payment_id,
            seller_id=seller_id,
            amount=amount,
            percent=percent,
            type=commission_type,
            status="pending",
        )
        self.session.add(commission)
        await self.session.flush()
        await self.session.refresh(commission)
        return commission

    async def mark_collected(self, commission_id: int) -> Optional[Commission]:
        """Mark commission as collected."""
        return await self.update(commission_id, status="collected")

    async def reverse_commission(
        self,
        commission_id: int,
        reason: str,
    ) -> Optional[Commission]:
        """Reverse a commission (e.g., for refunds)."""
        return await self.update(
            commission_id,
            status="reversed",
            reversed_at=datetime.utcnow(),
            reversed_reason=reason,
        )

    async def get_order_commissions(self, order_id: int) -> List[Commission]:
        """Get all commissions for an order."""
        stmt = select(Commission).where(Commission.order_id == order_id)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_seller_commissions(
        self,
        seller_id: int,
        status: Optional[str] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Commission]:
        """Get seller's commissions."""
        stmt = select(Commission).where(Commission.seller_id == seller_id)
        if status:
            stmt = stmt.where(Commission.status == status)
        stmt = stmt.order_by(Commission.created_at.desc()).offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_pending_commissions(self, seller_id: int) -> List[Commission]:
        """Get pending commissions for a seller."""
        stmt = select(Commission).where(
            and_(Commission.seller_id == seller_id, Commission.status == "pending")
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_total_commission_for_seller(self, seller_id: int) -> Decimal:
        """Get total commission collected from a seller."""
        stmt = select(func.coalesce(func.sum(Commission.amount), Decimal("0.00"))).where(
            and_(Commission.seller_id == seller_id, Commission.status == "collected")
        )
        result = await self.session.execute(stmt)
        return result.scalar_one()

    async def get_total_pending_commission_for_seller(self, seller_id: int) -> Decimal:
        """Get total pending commission for a seller."""
        stmt = select(func.coalesce(func.sum(Commission.amount), Decimal("0.00"))).where(
            and_(Commission.seller_id == seller_id, Commission.status == "pending")
        )
        result = await self.session.execute(stmt)
        return result.scalar_one()

    async def get_commission_stats(self, date_from: Optional[datetime] = None, date_to: Optional[datetime] = None) -> dict:
        """Get commission statistics."""
        stmt = select(
            func.count(Commission.id).label("total_commissions"),
            func.coalesce(func.sum(Commission.amount), Decimal("0.00")).label("total_amount"),
            func.coalesce(func.sum(
                case((Commission.status == "collected", Commission.amount), else_=0)
            ), Decimal("0.00")).label("collected_amount"),
            func.coalesce(func.sum(
                case((Commission.status == "pending", Commission.amount), else_=0)
            ), Decimal("0.00")).label("pending_amount"),
            func.coalesce(func.sum(
                case((Commission.status == "reversed", Commission.amount), else_=0)
            ), Decimal("0.00")).label("reversed_amount"),
        ).select_from(Commission)

        if date_from:
            stmt = stmt.where(Commission.created_at >= date_from)
        if date_to:
            stmt = stmt.where(Commission.created_at <= date_to)

        from sqlalchemy import case
        result = await self.session.execute(stmt)
        row = result.one()

        return {
            "total_commissions": row.total_commissions or 0,
            "total_amount": row.total_amount,
            "collected_amount": row.collected_amount,
            "pending_amount": row.pending_amount,
            "reversed_amount": row.reversed_amount,
        }

    async def bulk_mark_collected(self, commission_ids: List[int]) -> int:
        """Bulk mark commissions as collected."""
        if not commission_ids:
            return 0
        stmt = (
            update(Commission)
            .where(Commission.id.in_(commission_ids))
            .values(status="collected")
        )
        result = await self.session.execute(stmt)
        return result.rowcount