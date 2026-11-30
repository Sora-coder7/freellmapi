"""Payment repository for KYRO ID MARKET."""
from typing import List, Optional
from decimal import Decimal
from datetime import datetime

from sqlalchemy import select, func, update, and_, or_, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from database.repositories.base_repo import BaseRepository
from database.models import Payment, PaymentStatus, PaymentProvider, Order, User


class PaymentRepository(BaseRepository[Payment]):
    """Repository for payment operations."""

    def __init__(self, session: AsyncSession):
        super().__init__(Payment, session)

    async def get_by_payment_id(self, payment_id: str) -> Optional[Payment]:
        """Get payment by payment ID."""
        stmt = select(Payment).where(Payment.payment_id == payment_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_provider_payment_id(self, provider_payment_id: str) -> Optional[Payment]:
        """Get payment by provider payment ID."""
        stmt = select(Payment).where(Payment.provider_payment_id == provider_payment_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_with_details(self, payment_id: int) -> Optional[Payment]:
        """Get payment with order and user loaded."""
        stmt = (
            select(Payment)
            .options(
                selectinload(Payment.order).selectinload(Order.buyer),
                selectinload(Payment.order).selectinload(Order.seller),
                selectinload(Payment.user),
                selectinload(Payment.commissions),
                selectinload(Payment.refunds),
            )
            .where(Payment.id == payment_id)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def create_payment(
        self,
        order_id: int,
        user_id: int,
        provider: PaymentProvider,
        amount: Decimal,
        provider_order_id: Optional[str] = None,
        payment_method: Optional[str] = None,
        gateway_response: Optional[dict] = None,
    ) -> Payment:
        """Create a new payment record."""
        payment = Payment(
            payment_id=self.generate_id("PAY"),
            order_id=order_id,
            user_id=user_id,
            provider=provider,
            provider_order_id=provider_order_id,
            amount=amount,
            currency="INR",
            status=PaymentStatus.PENDING,
            payment_method=payment_method,
            gateway_response=gateway_response or {},
        )
        self.session.add(payment)
        await self.session.flush()
        await self.session.refresh(payment)
        return payment

    async def update_provider_payment_id(
        self,
        payment_id: int,
        provider_payment_id: str,
    ) -> Optional[Payment]:
        """Update provider payment ID after gateway response."""
        return await self.update(payment_id, provider_payment_id=provider_payment_id)

    async def mark_processing(self, payment_id: int) -> Optional[Payment]:
        """Mark payment as processing."""
        return await self.update(payment_id, status=PaymentStatus.PROCESSING)

    async def mark_completed(
        self,
        payment_id: int,
        provider_payment_id: Optional[str] = None,
        gateway_response: Optional[dict] = None,
    ) -> Optional[Payment]:
        """Mark payment as completed."""
        kwargs = {
            "status": PaymentStatus.COMPLETED,
            "processed_at": datetime.utcnow(),
        }
        if provider_payment_id:
            kwargs["provider_payment_id"] = provider_payment_id
        if gateway_response:
            kwargs["gateway_response"] = gateway_response
        return await self.update(payment_id, **kwargs)

    async def mark_failed(
        self,
        payment_id: int,
        failure_reason: str,
        gateway_response: Optional[dict] = None,
    ) -> Optional[Payment]:
        """Mark payment as failed."""
        kwargs = {
            "status": PaymentStatus.FAILED,
            "failure_reason": failure_reason,
        }
        if gateway_response:
            kwargs["gateway_response"] = gateway_response
        return await self.update(payment_id, **kwargs)

    async def add_webhook_data(self, payment_id: int, webhook_data: dict) -> Optional[Payment]:
        """Add webhook data to payment."""
        payment = await self.get_by_id(payment_id)
        if payment:
            payment.webhook_data = webhook_data
            await self.session.flush()
            await self.session.refresh(payment)
        return payment

    async def add_refund(
        self,
        payment_id: int,
        refunded_amount: Decimal,
        refund_reason: str,
    ) -> Optional[Payment]:
        """Record a refund on payment."""
        payment = await self.get_by_id(payment_id)
        if not payment:
            return None

        new_refunded = payment.refunded_amount + refunded_amount
        status = PaymentStatus.PARTIALLY_REFUNDED if new_refunded < payment.amount else PaymentStatus.REFUNDED

        return await self.update(
            payment_id,
            refunded_amount=new_refunded,
            refund_reason=refund_reason,
            status=status,
        )

    async def get_order_payments(self, order_id: int) -> List[Payment]:
        """Get all payments for an order."""
        stmt = (
            select(Payment)
            .where(Payment.order_id == order_id)
            .order_by(Payment.created_at.desc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_user_payments(
        self,
        user_id: int,
        status: Optional[PaymentStatus] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Payment]:
        """Get user's payments."""
        stmt = (
            select(Payment)
            .options(selectinload(Payment.order))
            .where(Payment.user_id == user_id)
        )
        if status:
            stmt = stmt.where(Payment.status == status)
        stmt = stmt.order_by(Payment.created_at.desc()).offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_completed_payments_for_order(self, order_id: int) -> List[Payment]:
        """Get completed payments for an order."""
        stmt = select(Payment).where(
            and_(
                Payment.order_id == order_id,
                Payment.status == PaymentStatus.COMPLETED,
            )
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_total_paid_for_order(self, order_id: int) -> Decimal:
        """Get total paid amount for an order."""
        stmt = select(func.coalesce(func.sum(Payment.amount), Decimal("0.00"))).where(
            and_(
                Payment.order_id == order_id,
                Payment.status == PaymentStatus.COMPLETED,
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one()

    async def get_pending_payments(self, skip: int = 0, limit: int = 100) -> List[Payment]:
        """Get pending payments."""
        stmt = (
            select(Payment)
            .options(
                selectinload(Payment.order).selectinload(Order.buyer),
                selectinload(Payment.user),
            )
            .where(Payment.status.in_([PaymentStatus.PENDING, PaymentStatus.PROCESSING]))
            .order_by(Payment.created_at.asc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_failed_payments_recent(self, hours: int = 24, limit: int = 100) -> List[Payment]:
        """Get recently failed payments."""
        from datetime import timedelta
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        stmt = (
            select(Payment)
            .options(selectinload(Payment.order), selectinload(Payment.user))
            .where(and_(Payment.status == PaymentStatus.FAILED, Payment.created_at >= cutoff))
            .order_by(Payment.created_at.desc())
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_payment_stats(self, date_from: Optional[datetime] = None, date_to: Optional[datetime] = None) -> dict:
        """Get payment statistics."""
        from sqlalchemy import case

        stmt = select(
            func.count(Payment.id).label("total_payments"),
            func.coalesce(func.sum(
                case((Payment.status == PaymentStatus.COMPLETED, Payment.amount), else_=0)
            ), Decimal("0.00")).label("total_volume"),
            func.coalesce(func.sum(
                case((Payment.status == PaymentStatus.COMPLETED, 1), else_=0)
            ), 0).label("successful_payments"),
            func.coalesce(func.sum(
                case((Payment.status == PaymentStatus.FAILED, 1), else_=0)
            ), 0).label("failed_payments"),
            func.coalesce(func.sum(
                case((Payment.status.in_([PaymentStatus.PENDING, PaymentStatus.PROCESSING]), 1), else_=0)
            ), 0).label("pending_payments"),
            func.coalesce(func.sum(Payment.refunded_amount), Decimal("0.00")).label("total_refunded"),
        )

        if date_from:
            stmt = stmt.where(Payment.created_at >= date_from)
        if date_to:
            stmt = stmt.where(Payment.created_at <= date_to)

        result = await self.session.execute(stmt)
        row = result.one()

        success_rate = 0
        if row.total_payments > 0:
            success_rate = (row.successful_payments / row.total_payments) * 100

        return {
            "total_payments": row.total_payments,
            "total_volume": row.total_volume,
            "successful_payments": row.successful_payments,
            "failed_payments": row.failed_payments,
            "pending_payments": row.pending_payments,
            "total_refunded": row.total_refunded,
            "success_rate": round(success_rate, 2),
        }