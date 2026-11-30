"""Wallet repository for KYRO ID MARKET."""
from typing import List, Optional
from decimal import Decimal
from datetime import datetime

from sqlalchemy import select, func, update, and_, or_, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from database.repositories.base_repo import BaseRepository
from database.models import (
    Wallet, WalletTransaction, WalletTransactionType, WalletTransactionStatus, User
)


class WalletRepository(BaseRepository[Wallet]):
    """Repository for wallet operations."""

    def __init__(self, session: AsyncSession):
        super().__init__(Wallet, session)

    async def get_by_user_id(self, user_id: int) -> Optional[Wallet]:
        """Get wallet by user ID."""
        stmt = select(Wallet).where(Wallet.user_id == user_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_with_user(self, wallet_id: int) -> Optional[Wallet]:
        """Get wallet with user loaded."""
        stmt = (
            select(Wallet)
            .options(selectinload(Wallet.user))
            .where(Wallet.id == wallet_id)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def create_wallet(self, user_id: int) -> Wallet:
        """Create a new wallet for user."""
        wallet = Wallet(
            user_id=user_id,
            available_balance=Decimal("0.00"),
            pending_balance=Decimal("0.00"),
            total_earnings=Decimal("0.00"),
            total_withdrawals=Decimal("0.00"),
            total_deposits=Decimal("0.00"),
            currency="INR",
        )
        self.session.add(wallet)
        await self.session.flush()
        await self.session.refresh(wallet)
        return wallet

    async def get_or_create_wallet(self, user_id: int) -> Wallet:
        """Get existing wallet or create new one."""
        wallet = await self.get_by_user_id(user_id)
        if not wallet:
            wallet = await self.create_wallet(user_id)
        return wallet

    async def credit_available(
        self,
        user_id: int,
        amount: Decimal,
        reference_type: str,
        reference_id: int,
        description: str,
        metadata: Optional[dict] = None,
    ) -> WalletTransaction:
        """Credit available balance."""
        wallet = await self.get_or_create_wallet(user_id)

        balance_before = wallet.available_balance
        wallet.available_balance += amount
        wallet.total_earnings += amount
        wallet.last_transaction_at = datetime.utcnow()

        transaction = WalletTransaction(
            transaction_id=self.generate_id("WTX"),
            wallet_id=wallet.id,
            type=WalletTransactionType.CREDIT,
            status=WalletTransactionStatus.COMPLETED,
            amount=amount,
            balance_before=balance_before,
            balance_after=wallet.available_balance,
            reference_type=reference_type,
            reference_id=reference_id,
            description=description,
            metadata=metadata or {},
            processed_at=datetime.utcnow(),
        )
        self.session.add(transaction)
        await self.session.flush()
        await self.session.refresh(transaction)
        return transaction

    async def debit_available(
        self,
        user_id: int,
        amount: Decimal,
        reference_type: str,
        reference_id: int,
        description: str,
        metadata: Optional[dict] = None,
    ) -> WalletTransaction:
        """Debit available balance."""
        wallet = await self.get_or_create_wallet(user_id)

        if wallet.available_balance < amount:
            raise ValueError("Insufficient available balance")

        balance_before = wallet.available_balance
        wallet.available_balance -= amount
        wallet.last_transaction_at = datetime.utcnow()

        transaction = WalletTransaction(
            transaction_id=self.generate_id("WTX"),
            wallet_id=wallet.id,
            type=WalletTransactionType.DEBIT,
            status=WalletTransactionStatus.COMPLETED,
            amount=-amount,
            balance_before=balance_before,
            balance_after=wallet.available_balance,
            reference_type=reference_type,
            reference_id=reference_id,
            description=description,
            metadata=metadata or {},
            processed_at=datetime.utcnow(),
        )
        self.session.add(transaction)
        await self.session.flush()
        await self.session.refresh(transaction)
        return transaction

    async def hold_amount(
        self,
        user_id: int,
        amount: Decimal,
        reference_type: str,
        reference_id: int,
        description: str,
        metadata: Optional[dict] = None,
    ) -> WalletTransaction:
        """Move amount from available to pending (hold)."""
        wallet = await self.get_or_create_wallet(user_id)

        if wallet.available_balance < amount:
            raise ValueError("Insufficient available balance")

        balance_before = wallet.available_balance
        wallet.available_balance -= amount
        wallet.pending_balance += amount
        wallet.last_transaction_at = datetime.utcnow()

        transaction = WalletTransaction(
            transaction_id=self.generate_id("WTX"),
            wallet_id=wallet.id,
            type=WalletTransactionType.HOLD,
            status=WalletTransactionStatus.COMPLETED,
            amount=-amount,
            balance_before=balance_before,
            balance_after=wallet.available_balance,
            reference_type=reference_type,
            reference_id=reference_id,
            description=description,
            metadata=metadata or {},
            processed_at=datetime.utcnow(),
        )
        self.session.add(transaction)
        await self.session.flush()
        await self.session.refresh(transaction)
        return transaction

    async def release_hold(
        self,
        user_id: int,
        amount: Decimal,
        reference_type: str,
        reference_id: int,
        description: str,
        metadata: Optional[dict] = None,
    ) -> WalletTransaction:
        """Release held amount back to available."""
        wallet = await self.get_or_create_wallet(user_id)

        if wallet.pending_balance < amount:
            raise ValueError("Insufficient pending balance")

        wallet.pending_balance -= amount
        wallet.available_balance += amount
        wallet.last_transaction_at = datetime.utcnow()

        balance_before = wallet.available_balance - amount

        transaction = WalletTransaction(
            transaction_id=self.generate_id("WTX"),
            wallet_id=wallet.id,
            type=WalletTransactionType.RELEASE,
            status=WalletTransactionStatus.COMPLETED,
            amount=amount,
            balance_before=balance_before,
            balance_after=wallet.available_balance,
            reference_type=reference_type,
            reference_id=reference_id,
            description=description,
            metadata=metadata or {},
            processed_at=datetime.utcnow(),
        )
        self.session.add(transaction)
        await self.session.flush()
        await self.session.refresh(transaction)
        return transaction

    async def add_pending_earnings(
        self,
        user_id: int,
        amount: Decimal,
        reference_type: str,
        reference_id: int,
        description: str,
        metadata: Optional[dict] = None,
    ) -> WalletTransaction:
        """Add pending earnings (e.g., from completed order awaiting settlement)."""
        wallet = await self.get_or_create_wallet(user_id)

        wallet.pending_balance += amount
        wallet.total_earnings += amount
        wallet.last_transaction_at = datetime.utcnow()

        transaction = WalletTransaction(
            transaction_id=self.generate_id("WTX"),
            wallet_id=wallet.id,
            type=WalletTransactionType.CREDIT,
            status=WalletTransactionStatus.PENDING,
            amount=amount,
            balance_before=wallet.pending_balance - amount,
            balance_after=wallet.pending_balance,
            reference_type=reference_type,
            reference_id=reference_id,
            description=description,
            metadata=metadata or {},
        )
        self.session.add(transaction)
        await self.session.flush()
        await self.session.refresh(transaction)
        return transaction

    async def settle_pending_earnings(
        self,
        user_id: int,
        amount: Decimal,
        reference_type: str,
        reference_id: int,
        description: str,
        metadata: Optional[dict] = None,
    ) -> WalletTransaction:
        """Settle pending earnings to available balance."""
        wallet = await self.get_or_create_wallet(user_id)

        if wallet.pending_balance < amount:
            raise ValueError("Insufficient pending balance")

        wallet.pending_balance -= amount
        wallet.available_balance += amount
        wallet.last_transaction_at = datetime.utcnow()

        transaction = WalletTransaction(
            transaction_id=self.generate_id("WTX"),
            wallet_id=wallet.id,
            type=WalletTransactionType.RELEASE,
            status=WalletTransactionStatus.COMPLETED,
            amount=amount,
            balance_before=wallet.available_balance - amount,
            balance_after=wallet.available_balance,
            reference_type=reference_type,
            reference_id=reference_id,
            description=description,
            metadata=metadata or {},
            processed_at=datetime.utcnow(),
        )
        self.session.add(transaction)
        await self.session.flush()
        await self.session.refresh(transaction)
        return transaction

    async def process_withdrawal(
        self,
        user_id: int,
        amount: Decimal,
        fee: Decimal,
        withdrawal_id: str,
    ) -> WalletTransaction:
        """Process withdrawal - debit from available balance."""
        wallet = await self.get_or_create_wallet(user_id)

        total_amount = amount + fee
        if wallet.available_balance < total_amount:
            raise ValueError("Insufficient available balance for withdrawal")

        balance_before = wallet.available_balance
        wallet.available_balance -= total_amount
        wallet.total_withdrawals += amount
        wallet.last_transaction_at = datetime.utcnow()

        transaction = WalletTransaction(
            transaction_id=self.generate_id("WTX"),
            wallet_id=wallet.id,
            type=WalletTransactionType.WITHDRAWAL,
            status=WalletTransactionStatus.COMPLETED,
            amount=-total_amount,
            balance_before=balance_before,
            balance_after=wallet.available_balance,
            reference_type="withdrawal",
            reference_id=None,
            description=f"Withdrawal {withdrawal_id}: ₹{amount} (fee: ₹{fee})",
            metadata={"withdrawal_id": withdrawal_id, "amount": str(amount), "fee": str(fee)},
            processed_at=datetime.utcnow(),
        )
        self.session.add(transaction)
        await self.session.flush()
        await self.session.refresh(transaction)
        return transaction

    async def refund_to_wallet(
        self,
        user_id: int,
        amount: Decimal,
        reference_type: str,
        reference_id: int,
        description: str,
        metadata: Optional[dict] = None,
    ) -> WalletTransaction:
        """Refund amount to wallet (available balance)."""
        wallet = await self.get_or_create_wallet(user_id)

        balance_before = wallet.available_balance
        wallet.available_balance += amount
        wallet.last_transaction_at = datetime.utcnow()

        transaction = WalletTransaction(
            transaction_id=self.generate_id("WTX"),
            wallet_id=wallet.id,
            type=WalletTransactionType.REFUND,
            status=WalletTransactionStatus.COMPLETED,
            amount=amount,
            balance_before=balance_before,
            balance_after=wallet.available_balance,
            reference_type=reference_type,
            reference_id=reference_id,
            description=description,
            metadata=metadata or {},
            processed_at=datetime.utcnow(),
        )
        self.session.add(transaction)
        await self.session.flush()
        await self.session.refresh(transaction)
        return transaction

    async def record_commission(
        self,
        user_id: int,
        amount: Decimal,
        reference_type: str,
        reference_id: int,
        description: str,
        metadata: Optional[dict] = None,
    ) -> WalletTransaction:
        """Record commission deduction from seller earnings."""
        wallet = await self.get_or_create_wallet(user_id)

        # Commission reduces total_earnings but doesn't affect balances directly
        # (it's already accounted for in order settlement)
        transaction = WalletTransaction(
            transaction_id=self.generate_id("WTX"),
            wallet_id=wallet.id,
            type=WalletTransactionType.COMMISSION,
            status=WalletTransactionStatus.COMPLETED,
            amount=-amount,
            balance_before=wallet.available_balance,
            balance_after=wallet.available_balance,
            reference_type=reference_type,
            reference_id=reference_id,
            description=description,
            metadata=metadata or {},
            processed_at=datetime.utcnow(),
        )
        self.session.add(transaction)
        await self.session.flush()
        await self.session.refresh(transaction)
        return transaction

    async def get_transactions(
        self,
        wallet_id: int,
        transaction_type: Optional[WalletTransactionType] = None,
        status: Optional[WalletTransactionStatus] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[WalletTransaction]:
        """Get wallet transactions."""
        stmt = select(WalletTransaction).where(WalletTransaction.wallet_id == wallet_id)

        if transaction_type:
            stmt = stmt.where(WalletTransaction.type == transaction_type)

        if status:
            stmt = stmt.where(WalletTransaction.status == status)

        stmt = stmt.order_by(WalletTransaction.created_at.desc()).offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_wallet_summary(self, user_id: int) -> dict:
        """Get wallet summary for user."""
        wallet = await self.get_by_user_id(user_id)
        if not wallet:
            return {
                "available_balance": Decimal("0.00"),
                "pending_balance": Decimal("0.00"),
                "total_earnings": Decimal("0.00"),
                "total_withdrawals": Decimal("0.00"),
                "total_deposits": Decimal("0.00"),
            }

        return {
            "available_balance": wallet.available_balance,
            "pending_balance": wallet.pending_balance,
            "total_earnings": wallet.total_earnings,
            "total_withdrawals": wallet.total_withdrawals,
            "total_deposits": wallet.total_deposits,
        }

    async def lock_wallet(self, user_id: int, reason: str) -> Optional[Wallet]:
        """Lock wallet."""
        return await self.update_by_field("user_id", user_id, is_locked=True, locked_reason=reason)

    async def unlock_wallet(self, user_id: int) -> Optional[Wallet]:
        """Unlock wallet."""
        return await self.update_by_field("user_id", user_id, is_locked=False, locked_reason=None)

    async def get_top_wallets(self, limit: int = 10) -> List[Wallet]:
        """Get wallets with highest available balance."""
        stmt = (
            select(Wallet)
            .options(selectinload(Wallet.user))
            .where(Wallet.is_locked == False)
            .order_by(Wallet.available_balance.desc())
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())