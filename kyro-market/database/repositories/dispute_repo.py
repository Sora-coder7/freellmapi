"""Dispute repository for KYRO ID MARKET."""
from typing import List, Optional
from decimal import Decimal
from datetime import datetime

from sqlalchemy import select, func, update, and_, or_, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from database.repositories.base_repo import BaseRepository
from database.models import Dispute, DisputeStatus, Order, User


class DisputeRepository(BaseRepository[Dispute]):
    """Repository for dispute operations."""

    def __init__(self, session: AsyncSession):
        super().__init__(Dispute, session)

    async def get_by_dispute_id(self, dispute_id: str) -> Optional[Dispute]:
        """Get dispute by dispute ID."""
        stmt = select(Dispute).where(Dispute.dispute_id == dispute_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_with_details(self, dispute_id: int) -> Optional[Dispute]:
        """Get dispute with order and users loaded."""
        stmt = (
            select(Dispute)
            .options(
                selectinload(Dispute.order).selectinload(Order.buyer),
                selectinload(Dispute.order).selectinload(Order.seller),
            )
            .where(Dispute.id == dispute_id)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def create_dispute(
        self,
        order_id: int,
        initiator_id: int,
        respondent_id: int,
        reason: str,
        evidence: Optional[dict] = None,
    ) -> Dispute:
        """Create a new dispute."""
        dispute = Dispute(
            dispute_id=self.generate_id("DSP"),
            order_id=order_id,
            initiator_id=initiator_id,
            respondent_id=respondent_id,
            reason=reason,
            evidence=evidence,
            status=DisputeStatus.OPEN,
        )
        self.session.add(dispute)
        await self.session.flush()
        await self.session.refresh(dispute)
        return dispute

    async def update_status(
        self,
        dispute_id: int,
        status: DisputeStatus,
        resolution: Optional[str] = None,
        resolved_by: Optional[int] = None,
        refund_amount: Optional[Decimal] = None,
    ) -> Optional[Dispute]:
        """Update dispute status."""
        kwargs = {"status": status}

        if status in [
            DisputeStatus.RESOLVED_BUYER,
            DisputeStatus.RESOLVED_SELLER,
            DisputeStatus.RESOLVED_PARTIAL,
            DisputeStatus.CLOSED,
        ]:
            kwargs["resolved_at"] = datetime.utcnow()
            kwargs["resolved_by"] = resolved_by
            kwargs["resolution"] = resolution
            if refund_amount:
                kwargs["refund_amount"] = refund_amount

        return await self.update(dispute_id, **kwargs)

    async def get_order_disputes(self, order_id: int) -> List[Dispute]:
        """Get all disputes for an order."""
        stmt = select(Dispute).where(Dispute.order_id == order_id).order_by(Dispute.created_at.desc())
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_user_disputes(
        self,
        user_id: int,
        status: Optional[DisputeStatus] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Dispute]:
        """Get user's disputes (as initiator or respondent)."""
        stmt = (
            select(Dispute)
            .options(selectinload(Dispute.order).selectinload(Order.seller))
            .where(or_(Dispute.initiator_id == user_id, Dispute.respondent_id == user_id))
        )
        if status:
            stmt = stmt.where(Dispute.status == status)
        stmt = stmt.order_by(Dispute.created_at.desc()).offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_open_disputes(
        self,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Dispute]:
        """Get open disputes for admin review."""
        stmt = (
            select(Dispute)
            .options(
                selectinload(Dispute.order).selectinload(Order.buyer),
                selectinload(Dispute.order).selectinload(Order.seller),
            )
            .where(Dispute.status.in_([DisputeStatus.OPEN, DisputeStatus.UNDER_REVIEW]))
            .order_by(Dispute.created_at.asc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def count_open_disputes(self) -> int:
        """Count open disputes."""
        stmt = select(func.count()).select_from(Dispute).where(
            Dispute.status.in_([DisputeStatus.OPEN, DisputeStatus.UNDER_REVIEW])
        )
        result = await self.session.execute(stmt)
        return result.scalar_one()

    async def get_dispute_stats(self, date_from: Optional[datetime] = None, date_to: Optional[datetime] = None) -> dict:
        """Get dispute statistics."""
        from sqlalchemy import case

        stmt = select(
            func.count(Dispute.id).label("total_disputes"),
            func.coalesce(func.sum(
                case((Dispute.status.in_([DisputeStatus.RESOLVED_BUYER, DisputeStatus.RESOLVED_PARTIAL]), 1), else_=0)
            ), 0).label("resolved_buyer_favor"),
            func.coalesce(func.sum(
                case((Dispute.status == DisputeStatus.RESOLVED_SELLER, 1), else_=0)
            ), 0).label("resolved_seller_favor"),
            func.coalesce(func.sum(
                case((Dispute.status.in_([DisputeStatus.OPEN, DisputeStatus.UNDER_REVIEW]), 1), else_=0)
            ), 0).label("open_disputes"),
            func.coalesce(func.sum(
                case((Dispute.status == DisputeStatus.CLOSED, 1), else_=0)
            ), 0).label("closed_disputes"),
            func.coalesce(func.sum(Dispute.refund_amount), Decimal("0.00")).label("total_refund_amount"),
        ).select_from(Dispute)

        if date_from:
            stmt = stmt.where(Dispute.created_at >= date_from)
        if date_to:
            stmt = stmt.where(Dispute.created_at <= date_to)

        result = await self.session.execute(stmt)
        row = result.one()

        return {
            "total_disputes": row.total_disputes or 0,
            "resolved_buyer_favor": row.resolved_buyer_favor or 0,
            "resolved_seller_favor": row.resolved_seller_favor or 0,
            "open_disputes": row.open_disputes or 0,
            "closed_disputes": row.closed_disputes or 0,
            "total_refund_amount": row.total_refund_amount,
        }