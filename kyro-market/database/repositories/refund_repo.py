"""Refund repository for KYRO ID MARKET."""
from typing import List, Optional
from decimal import Decimal
from datetime import datetime

from sqlalchemy import select, func, update, and_, or_, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from database.repositories.base_repo import BaseRepository
from database.models import Refund, RefundStatus, Order, Payment, User


class RefundRepository(BaseRepository[Refund]):
    """Repository for refund operations."""

    def __init__(self, session: AsyncSession):
        super().__init__(Refund, session)

    async def get_by_refund_id(self, refund_id: str) -> Optional[Refund]:
        """Get refund by refund ID."""
        stmt = select(Refund).where(Refund.refund_id == refund_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_with_details(self, refund_id: int) -> Optional[Refund]:
        """Get refund with order, payment, and user loaded."""
        stmt = (
            select(Refund)
            .options(
                selectinload(Refund.order).selectinload(Order.buyer),
                selectinload(Refund.order).selectinload(Order.seller),
                selectinload(Refund.payment).selectinload(Payment.user),
            )
            .where(Refund.id == refund_id)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def create_refund(
        self,
        order_id: int,
        payment_id: int,
        user_id: int,
        amount: Decimal,
        reason: str,
    ) -> Refund:
        """Create a new refund request."""
        refund = Refund(
            refund_id=self.generate_id("RFD"),
            order_id=order_id,
            payment_id=payment_id,
            user_id=user_id,
            amount=amount,
            reason=reason,
            status=RefundStatus.REQUESTED,
        )
        self.session.add(refund)
        await self.session.flush()
        await self.session.refresh(refund)
        return refund

    async def update_status(
        self,
        refund_id: int,
        status: RefundStatus,
        approved_by: Optional[int] = None,
        rejected_by: Optional[int] = None,
        rejection_reason: Optional[str] = None,
        gateway_refund_id: Optional[str] = None,
        gateway_response: Optional[dict] = None,
    ) -> Optional[Refund]:
        """Update refund status."""
        kwargs = {"status": status}

        if status == RefundStatus.UNDER_REVIEW:
            pass
        elif status == RefundStatus.APPROVED:
            kwargs["approved_by"] = approved_by
            kwargs["approved_at"] = datetime.utcnow()
        elif status == RefundStatus.REJECTED:
            kwargs["rejected_by"] = rejected_by
            kwargs["rejected_at"] = datetime.utcnow()
            kwargs["rejection_reason"] = rejection_reason
        elif status == RefundStatus.PROCESSING:
            kwargs["gateway_refund_id"] = gateway_refund_id
            kwargs["gateway_response"] = gateway_response
        elif status == RefundStatus.COMPLETED:
            kwargs["processed_at"] = datetime.utcnow()
            kwargs["completed_at"] = datetime.utcnow()
            kwargs["gateway_refund_id"] = gateway_refund_id
            kwargs["gateway_response"] = gateway_response
        elif status == RefundStatus.FAILED:
            kwargs["gateway_response"] = gateway_response

        return await self.update(refund_id, **kwargs)

    async def get_order_refunds(self, order_id: int) -> List[Refund]:
        """Get all refunds for an order."""
        stmt = select(Refund).where(Refund.order_id == order_id).order_by(Refund.created_at.desc())
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_user_refunds(
        self,
        user_id: int,
        status: Optional[RefundStatus] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Refund]:
        """Get user's refunds."""
        stmt = (
            select(Refund)
            .options(
                selectinload(Refund.order).selectinload(Order.seller),
                selectinload(Refund.payment),
            )
            .where(Refund.user_id == user_id)
        )
        if status:
            stmt = stmt.where(Refund.status == status)
        stmt = stmt.order_by(Refund.created_at.desc()).offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_pending_refunds(
        self,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Refund]:
        """Get pending refunds for admin review."""
        stmt = (
            select(Refund)
            .options(
                selectinload(Refund.order).selectinload(Order.buyer),
                selectinload(Refund.order).selectinload(Order.seller),
                selectinload(Refund.payment),
            )
            .where(Refund.status.in_([RefundStatus.REQUESTED, RefundStatus.UNDER_REVIEW]))
            .order_by(Refund.created_at.asc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def count_pending_refunds(self) -> int:
        """Count pending refunds."""
        stmt = select(func.count()).select_from(Refund).where(
            Refund.status.in_([RefundStatus.REQUESTED, RefundStatus.UNDER_REVIEW])
        )
        result = await self.session.execute(stmt)
        return result.scalar_one()

    async def get_refund_stats(self, date_from: Optional[datetime] = None, date_to: Optional[datetime] = None) -> dict:
        """Get refund statistics."""
        from sqlalchemy import case

        stmt = select(
            func.count(Refund.id).label("total_refunds"),
            func.coalesce(func.sum(Refund.amount), Decimal("0.00")).label("total_amount"),
            func.coalesce(func.sum(
                case((Refund.status == RefundStatus.COMPLETED, Refund.amount), else_=0)
            ), Decimal("0.00")).label("completed_amount"),
            func.coalesce(func.sum(
                case((Refund.status.in_([RefundStatus.REQUESTED, RefundStatus.UNDER_REVIEW]), Refund.amount), else_=0)
            ), Decimal("0.00")).label("pending_amount"),
            func.coalesce(func.sum(
                case((Refund.status == RefundStatus.REJECTED, Refund.amount), else_=0)
            ), Decimal("0.00")).label("rejected_amount"),
        ).select_from(Refund)

        if date_from:
            stmt = stmt.where(Refund.created_at >= date_from)
        if date_to:
            stmt = stmt.where(Refund.created_at <= date_to)

        result = await self.session.execute(stmt)
        row = result.one()

        return {
            "total_refunds": row.total_refunds or 0,
            "total_amount": row.total_amount,
            "completed_amount": row.completed_amount,
            "pending_amount": row.pending_amount,
            "rejected_amount": row.rejected_amount,
        }

    async def get_total_refunded_for_order(self, order_id: int) -> Decimal:
        """Get total refunded amount for an order."""
        stmt = select(func.coalesce(func.sum(Refund.amount), Decimal("0.00"))).where(
            and_(
                Refund.order_id == order_id,
                Refund.status == RefundStatus.COMPLETED,
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one()