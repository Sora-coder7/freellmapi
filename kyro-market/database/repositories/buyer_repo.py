"""Buyer profile repository for KYRO ID MARKET."""
from typing import List, Optional
from decimal import Decimal
from datetime import datetime

from sqlalchemy import select, func, update, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from database.repositories.base_repo import BaseRepository
from database.models import BuyerProfile, User


class BuyerRepository(BaseRepository[BuyerProfile]):
    """Repository for buyer profile operations."""

    def __init__(self, session: AsyncSession):
        super().__init__(BuyerProfile, session)

    async def get_by_user_id(self, user_id: int) -> Optional[BuyerProfile]:
        """Get buyer profile by user ID."""
        stmt = select(BuyerProfile).where(BuyerProfile.user_id == user_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_with_user(self, buyer_id: int) -> Optional[BuyerProfile]:
        """Get buyer profile with user data loaded."""
        stmt = (
            select(BuyerProfile)
            .options(selectinload(BuyerProfile.user))
            .where(BuyerProfile.id == buyer_id)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def create_profile(
        self,
        user_id: int,
        shipping_address: Optional[str] = None,
        phone: Optional[str] = None,
        email: Optional[str] = None,
    ) -> BuyerProfile:
        """Create a new buyer profile."""
        profile = BuyerProfile(
            user_id=user_id,
            shipping_address=shipping_address,
            phone=phone,
            email=email,
            preferred_categories=[],
        )
        self.session.add(profile)
        await self.session.flush()
        await self.session.refresh(profile)
        return profile

    async def update_profile(
        self,
        user_id: int,
        shipping_address: Optional[str] = None,
        phone: Optional[str] = None,
        email: Optional[str] = None,
        preferred_categories: Optional[List[str]] = None,
    ) -> Optional[BuyerProfile]:
        """Update buyer profile."""
        profile = await self.get_by_user_id(user_id)
        if not profile:
            return None

        if shipping_address is not None:
            profile.shipping_address = shipping_address
        if phone is not None:
            profile.phone = phone
        if email is not None:
            profile.email = email
        if preferred_categories is not None:
            profile.preferred_categories = preferred_categories

        await self.session.flush()
        await self.session.refresh(profile)
        return profile

    async def increment_stats(self, user_id: int, amount: Decimal) -> None:
        """Increment buyer stats after order completion."""
        await self.session.execute(
            update(BuyerProfile)
            .where(BuyerProfile.user_id == user_id)
            .values(
                total_spent=BuyerProfile.total_spent + amount,
                total_orders=BuyerProfile.total_orders + 1,
            )
        )

    async def get_top_buyers(self, limit: int = 10) -> List[BuyerProfile]:
        """Get top buyers by total spent."""
        stmt = (
            select(BuyerProfile)
            .options(selectinload(BuyerProfile.user))
            .order_by(BuyerProfile.total_spent.desc())
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())