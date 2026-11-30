"""User repository for KYRO ID MARKET."""
from typing import List, Optional
from decimal import Decimal
from datetime import datetime

from sqlalchemy import select, func, update, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from database.repositories.base_repo import BaseRepository
from database.models import User, UserRole, UserStatus, SellerVerificationStatus


class UserRepository(BaseRepository[User]):
    """Repository for user operations."""

    def __init__(self, session: AsyncSession):
        super().__init__(User, session)

    async def get_by_telegram_id(self, telegram_id: int) -> Optional[User]:
        """Get user by Telegram ID."""
        stmt = select(User).where(User.telegram_id == telegram_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_username(self, username: str) -> Optional[User]:
        """Get user by username."""
        stmt = select(User).where(User.username == username)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_with_profiles(self, user_id: int) -> Optional[User]:
        """Get user with seller and buyer profiles loaded."""
        stmt = (
            select(User)
            .options(
                selectinload(User.seller_profile),
                selectinload(User.buyer_profile),
                selectinload(User.wallet),
            )
            .where(User.id == user_id)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_with_profiles_by_telegram(self, telegram_id: int) -> Optional[User]:
        """Get user with profiles by Telegram ID."""
        stmt = (
            select(User)
            .options(
                selectinload(User.seller_profile),
                selectinload(User.buyer_profile),
                selectinload(User.wallet),
            )
            .where(User.telegram_id == telegram_id)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def create_or_update_user(
        self,
        telegram_id: int,
        username: Optional[str],
        first_name: str,
        last_name: Optional[str],
        language_code: Optional[str],
        is_premium: bool,
    ) -> User:
        """Create or update user from Telegram data."""
        user = await self.get_by_telegram_id(telegram_id)

        if user:
            # Update existing user
            user.username = username
            user.first_name = first_name
            user.last_name = last_name
            user.language_code = language_code
            user.is_premium = is_premium
            user.last_active_at = datetime.utcnow()
            await self.session.flush()
            await self.session.refresh(user)
        else:
            # Create new user
            user = User(
                id=telegram_id,
                telegram_id=telegram_id,
                username=username,
                first_name=first_name,
                last_name=last_name,
                language_code=language_code,
                is_premium=is_premium,
                role=UserRole.BUYER,
                status=UserStatus.ACTIVE,
                notification_settings={
                    "order_updates": True,
                    "payment_updates": True,
                    "withdrawal_updates": True,
                    "review_updates": True,
                    "support_updates": True,
                    "marketing": False,
                },
            )
            self.session.add(user)
            await self.session.flush()
            await self.session.refresh(user)

        return user

    async def update_role(self, user_id: int, role: UserRole) -> Optional[User]:
        """Update user role."""
        return await self.update(user_id, role=role)

    async def update_status(self, user_id: int, status: UserStatus, reason: Optional[str] = None) -> Optional[User]:
        """Update user status."""
        kwargs = {"status": status}
        if status == UserStatus.BANNED:
            kwargs["banned_at"] = datetime.utcnow()
            kwargs["ban_reason"] = reason
        return await self.update(user_id, **kwargs)

    async def update_seller_verification(
        self,
        user_id: int,
        status: SellerVerificationStatus,
        notes: Optional[str] = None,
        verified_by: Optional[int] = None,
    ) -> Optional[User]:
        """Update seller verification status."""
        kwargs = {
            "seller_verification_status": status,
            "seller_verification_notes": notes,
        }
        if status == SellerVerificationStatus.VERIFIED:
            kwargs["is_seller_verified"] = True
            kwargs["verified_at"] = datetime.utcnow()
            kwargs["verified_by"] = verified_by
        elif status == SellerVerificationStatus.REJECTED:
            kwargs["is_seller_verified"] = False
        return await self.update(user_id, **kwargs)

    async def update_notification_settings(self, user_id: int, settings: dict) -> Optional[User]:
        """Update user notification settings."""
        user = await self.get_by_id(user_id)
        if user:
            user.notification_settings = {**user.notification_settings, **settings}
            await self.session.flush()
            await self.session.refresh(user)
        return user

    async def get_sellers(
        self,
        skip: int = 0,
        limit: int = 100,
        verified_only: bool = True,
        status: Optional[UserStatus] = None,
    ) -> List[User]:
        """Get sellers with pagination."""
        stmt = (
            select(User)
            .options(selectinload(User.seller_profile))
            .where(User.role.in_([UserRole.SELLER, UserRole.BOTH]))
        )

        if verified_only:
            stmt = stmt.where(User.is_seller_verified == True)

        if status:
            stmt = stmt.where(User.status == status)

        stmt = stmt.order_by(User.registered_at.desc()).offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_buyers(
        self,
        skip: int = 0,
        limit: int = 100,
        status: Optional[UserStatus] = None,
    ) -> List[User]:
        """Get buyers with pagination."""
        stmt = (
            select(User)
            .options(selectinload(User.buyer_profile))
            .where(User.role.in_([UserRole.BUYER, UserRole.BOTH]))
        )

        if status:
            stmt = stmt.where(User.status == status)

        stmt = stmt.order_by(User.registered_at.desc()).offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def count_sellers(self, verified_only: bool = True) -> int:
        """Count total sellers."""
        stmt = select(func.count()).select_from(User).where(
            User.role.in_([UserRole.SELLER, UserRole.BOTH])
        )
        if verified_only:
            stmt = stmt.where(User.is_seller_verified == True)
        result = await self.session.execute(stmt)
        return result.scalar_one()

    async def count_buyers(self) -> int:
        """Count total buyers."""
        stmt = select(func.count()).select_from(User).where(
            User.role.in_([UserRole.BUYER, UserRole.BOTH])
        )
        result = await self.session.execute(stmt)
        return result.scalar_one()

    async def search_users(
        self,
        query: str,
        skip: int = 0,
        limit: int = 100,
    ) -> List[User]:
        """Search users by username, first_name, or telegram_id."""
        stmt = select(User).where(
            or_(
                User.username.ilike(f"%{query}%"),
                User.first_name.ilike(f"%{query}%"),
                User.telegram_id == int(query) if query.isdigit() else False,
            )
        ).order_by(User.registered_at.desc()).offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_recent_users(self, days: int = 7, limit: int = 100) -> List[User]:
        """Get recently registered users."""
        from datetime import timedelta
        cutoff = datetime.utcnow() - timedelta(days=days)
        stmt = select(User).where(User.registered_at >= cutoff).order_by(User.registered_at.desc()).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def update_last_active(self, user_id: int) -> None:
        """Update user's last active timestamp."""
        await self.update(user_id, last_active_at=datetime.utcnow())