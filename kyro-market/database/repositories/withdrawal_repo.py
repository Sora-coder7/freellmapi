"""Withdrawal repository for KYRO ID MARKET."""
from typing import List, Optional
from decimal import Decimal
from datetime import datetime

from sqlalchemy import select, func, update, and_, or_, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from database.repositories.base_repo import BaseRepository
from database.models import Withdrawal, WithdrawalStatus, User


class WithdrawalRepository(BaseRepository[Withdrawal]):
    """Repository for withdrawal operations."""

    def __init__(self, session: AsyncSession):
        super().__init__(Withdrawal, session)

    async def get_by_withdrawal_id(self, withdrawal_id: str) -> Optional[Withdrawal]:
        """Get withdrawal by withdrawal ID."""
        stmt = select(Withdrawal).where(Withdrawal.withdrawal_id == withdrawal_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_with_user(self, withdrawal_id: int) -> Optional[Withdrawal]:
        """Get withdrawal with user loaded."""
        stmt = (
            select(Withdrawal)
            .options(selectinload(Withdrawal.user))
            .where(Withdrawal.id == withdrawal_id)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def create_withdrawal(
        self,
        user_id: int,
        amount: Decimal,
        fee: Decimal,
        net_amount: Decimal,
        bank_account_name: str,
        bank_account_number: str,
        bank_ifsc: str,
        bank_name: str,
    ) -> Withdrawal:
        """Create a new withdrawal request."""
        withdrawal = Withdrawal(
            withdrawal_id=self.generate_id("WD"),
            user_id=user_id,
            amount=amount,
            fee=fee,
            net_amount=net_amount,
            status=WithdrawalStatus.PENDING,
            bank_account_name=bank_account_name,
            bank_account_number=bank_account_number,
            bank_ifsc=bank_ifsc,
            bank_name=bank_name,
        )
        self.session.add(withdrawal)
        await self.session.flush()
        await self.session.refresh(withdrawal)
        return withdrawal

    async def update_status(
        self,
        withdrawal_id: int,
        status: WithdrawalStatus,
        reviewed_by: Optional[int] = None,
        payout_reference_id: Optional[str] = None,
        payout_response: Optional[dict] = None,
        failure_reason: Optional[str] = None,
    ) -> Optional[Withdrawal]:
        """Update withdrawal status."""
        kwargs = {"status": status}

        if status == WithdrawalStatus.UNDER_REVIEW:
            kwargs["reviewed_at"] = datetime.utcnow()
            kwargs["reviewed_by"] = reviewed_by
        elif status == WithdrawalStatus.APPROVED:
            kwargs["reviewed_at"] = datetime.utcnow()
            kwargs["reviewed_by"] = reviewed_by
        elif status == WithdrawalStatus.REJECTED:
            kwargs["reviewed_at"] = datetime.utcnow()
            kwargs["reviewed_by"] = reviewed_by
            kwargs["failure_reason"] = failure_reason
        elif status == WithdrawalStatus.PROCESSING:
            kwargs["payout_reference_id"] = payout_reference_id
            kwargs["payout_response"] = payout_response
        elif status == WithdrawalStatus.COMPLETED:
            kwargs["processed_at"] = datetime.utcnow()
            kwargs["completed_at"] = datetime.utcnow()
            kwargs["payout_reference_id"] = payout_reference_id
            kwargs["payout_response"] = payout_response
        elif status == WithdrawalStatus.FAILED:
            kwargs["failure_reason"] = failure_reason
            kwargs["payout_response"] = payout_response

        return await self.update(withdrawal_id, **kwargs)

    async def get_user_withdrawals(
        self,
        user_id: int,
        status: Optional[WithdrawalStatus] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Withdrawal]:
        """Get user's withdrawals."""
        stmt = select(Withdrawal).where(Withdrawal.user_id == user_id)
        if status:
            stmt = stmt.where(Withdrawal.status == status)
        stmt = stmt.order_by(Withdrawal.created_at.desc()).offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_pending_withdrawals(
        self,
        skip: int = 0,
        limit: int = 100,
        min_amount: Optional[Decimal] = None,
    ) -> List[Withdrawal]:
        """Get pending withdrawals for admin review."""
        stmt = (
            select(Withdrawal)
            .options(selectinload(Withdrawal.user).selectinload(User.seller_profile))
            .where(Withdrawal.status.in_([WithdrawalStatus.PENDING, WithdrawalStatus.UNDER_REVIEW]))
        )
        if min_amount:
            stmt = stmt.where(Withdrawal.amount >= min_amount)
        stmt = stmt.order_by(Withdrawal.created_at.asc()).offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def count_pending_withdrawals(self) -> int:
        """Count pending withdrawals."""
        stmt = select(func.count()).select_from(Withdrawal).where(
            Withdrawal.status.in_([WithdrawalStatus.PENDING, WithdrawalStatus.UNDER_REVIEW])
        )
        result = await self.session.execute(stmt)
        return result.scalar_one()

    async def get_withdrawal_stats(self, date_from: Optional[datetime] = None, date_to: Optional[datetime] = None) -> dict:
        """Get withdrawal statistics."""
        from sqlalchemy import case

        stmt = select(
            func.count(Withdrawal.id).label("total_withdrawals"),
            func.coalesce(func.sum(Withdrawal.amount), Decimal("0.00")).label("total_amount"),
            func.coalesce(func.sum(Withdrawal.fee), Decimal("0.00")).label("total_fees"),
            func.coalesce(func.sum(
                case((Withdrawal.status == WithdrawalStatus.COMPLETED, Withdrawal.amount), else_=0)
            ), Decimal("0.00")).label("completed_amount"),
            func.coalesce(func.sum(
                case((Withdrawal.status.in_([WithdrawalStatus.PENDING, WithdrawalStatus.UNDER_REVIEW]), Withdrawal.amount), else_=0)
            ), Decimal("0.00")).label("pending_amount"),
            func.coalesce(func.sum(
                case((Withdrawal.status == WithdrawalStatus.REJECTED, Withdrawal.amount), else_=0)
            ), Decimal("0.00")).label("rejected_amount"),
        ).select_from(Withdrawal)

        if date_from:
            stmt = stmt.where(Withdrawal.created_at >= date_from)
        if date_to:
            stmt = stmt.where(Withdrawal.created_at <= date_to)

        result = await self.session.execute(stmt)
        row = result.one()

        return {
            "total_withdrawals": row.total_withdrawals or 0,
            "total_amount": row.total_amount,
            "total_fees": row.total_fees,
            "completed_amount": row.completed_amount,
            "pending_amount": row.pending_amount,
            "rejected_amount": row.rejected_amount,
        }

    async def get_auto_approve_withdrawals(self, max_amount: Decimal) -> List[Withdrawal]:
        """Get withdrawals eligible for auto-approval."""
        stmt = (
            select(Withdrawal)
            .options(selectinload(Withdrawal.user))
            .where(
                and_(
                    Withdrawal.status == WithdrawalStatus.PENDING,
                    Withdrawal.amount <= max_amount,
                )
            )
            .order_by(Withdrawal.created_at.asc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())