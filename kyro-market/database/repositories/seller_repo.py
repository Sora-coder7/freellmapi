"""Seller profile repository for KYRO ID MARKET."""
from typing import List, Optional
from decimal import Decimal
from datetime import datetime

from sqlalchemy import select, func, update, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from database.repositories.base_repo import BaseRepository
from database.models import SellerProfile, SellerVerificationStatus, User


class SellerRepository(BaseRepository[SellerProfile]):
    """Repository for seller profile operations."""

    def __init__(self, session: AsyncSession):
        super().__init__(SellerProfile, session)

    async def get_by_user_id(self, user_id: int) -> Optional[SellerProfile]:
        """Get seller profile by user ID."""
        stmt = select(SellerProfile).where(SellerProfile.user_id == user_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_with_user(self, seller_id: int) -> Optional[SellerProfile]:
        """Get seller profile with user data loaded."""
        stmt = (
            select(SellerProfile)
            .options(selectinload(SellerProfile.user))
            .where(SellerProfile.id == seller_id)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def create_profile(
        self,
        user_id: int,
        business_name: Optional[str] = None,
        business_description: Optional[str] = None,
        business_address: Optional[str] = None,
        business_phone: Optional[str] = None,
        business_email: Optional[str] = None,
        gst_number: Optional[str] = None,
        pan_number: Optional[str] = None,
    ) -> SellerProfile:
        """Create a new seller profile."""
        profile = SellerProfile(
            user_id=user_id,
            business_name=business_name,
            business_description=business_description,
            business_address=business_address,
            business_phone=business_phone,
            business_email=business_email,
            gst_number=gst_number,
            pan_number=pan_number,
            is_active=True,
        )
        self.session.add(profile)
        await self.session.flush()
        await self.session.refresh(profile)
        return profile

    async def update_verification(
        self,
        user_id: int,
        status: SellerVerificationStatus,
        document_url: Optional[str] = None,
        notes: Optional[str] = None,
        verified_by: Optional[int] = None,
    ) -> Optional[SellerProfile]:
        """Update seller verification status."""
        profile = await self.get_by_user_id(user_id)
        if not profile:
            return None

        profile.verification_document_url = document_url
        profile.verification_submitted_at = datetime.utcnow()
        profile.verification_notes = notes

        if status == SellerVerificationStatus.VERIFIED:
            profile.verified_at = datetime.utcnow()
            profile.verified_by = verified_by

        await self.session.flush()
        await self.session.refresh(profile)
        return profile

    async def update_bank_details(
        self,
        user_id: int,
        bank_account_name: str,
        bank_account_number: str,
        bank_ifsc: str,
        bank_name: str,
    ) -> Optional[SellerProfile]:
        """Update seller bank details for withdrawals."""
        profile = await self.get_by_user_id(user_id)
        if not profile:
            return None

        profile.bank_account_name = bank_account_name
        profile.bank_account_number = bank_account_number
        profile.bank_ifsc = bank_ifsc
        profile.bank_name = bank_name

        await self.session.flush()
        await self.session.refresh(profile)
        return profile

    async def set_commission_override(self, user_id: int, commission: Optional[Decimal]) -> Optional[SellerProfile]:
        """Set custom commission override for seller."""
        profile = await self.get_by_user_id(user_id)
        if not profile:
            return None

        profile.commission_override = commission
        await self.session.flush()
        await self.session.refresh(profile)
        return profile

    async def get_pending_verification(
        self,
        skip: int = 0,
        limit: int = 100,
    ) -> List[SellerProfile]:
        """Get sellers pending verification."""
        stmt = (
            select(SellerProfile)
            .options(selectinload(SellerProfile.user))
            .where(SellerProfile.user.has(User.seller_verification_status == SellerVerificationStatus.PENDING))
            .order_by(SellerProfile.verification_submitted_at.asc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_verified_sellers(
        self,
        skip: int = 0,
        limit: int = 100,
    ) -> List[SellerProfile]:
        """Get verified sellers."""
        stmt = (
            select(SellerProfile)
            .options(selectinload(SellerProfile.user))
            .where(SellerProfile.user.has(User.is_seller_verified == True))
            .order_by(SellerProfile.verified_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def count_pending_verification(self) -> int:
        """Count sellers pending verification."""
        stmt = select(func.count()).select_from(SellerProfile).where(
            SellerProfile.user.has(User.seller_verification_status == SellerVerificationStatus.PENDING)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one()

    async def get_seller_stats(self, user_id: int) -> dict:
        """Get seller statistics."""
        from database.models import Listing, Order, OrderStatus, Commission
        from sqlalchemy import func

        profile = await self.get_by_user_id(user_id)
        if not profile:
            return {}

        # Total listings
        total_listings = await self.session.scalar(
            select(func.count()).select_from(Listing).where(Listing.seller_id == user_id)
        )

        # Active listings
        active_listings = await self.session.scalar(
            select(func.count()).select_from(Listing).where(
                and_(Listing.seller_id == user_id, Listing.status == "active")
            )
        )

        # Total sales
        total_sales = await self.session.scalar(
            select(func.count()).select_from(Order).where(
                and_(Order.seller_id == user_id, Order.status == OrderStatus.COMPLETED)
            )
        )

        # Total earnings
        total_earnings = await self.session.scalar(
            select(func.coalesce(func.sum(Order.seller_earnings), 0)).select_from(Order).where(
                and_(Order.seller_id == user_id, Order.status == OrderStatus.COMPLETED)
            )
        ) or Decimal("0.00")

        # Pending earnings
        pending_earnings = await self.session.scalar(
            select(func.coalesce(func.sum(Order.seller_earnings), 0)).select_from(Order).where(
                and_(Order.seller_id == user_id, Order.status.in_([
                    OrderStatus.PROCESSING, OrderStatus.PAYMENT_VERIFIED
                ]))
            )
        ) or Decimal("0.00")

        return {
            "total_listings": total_listings or 0,
            "active_listings": active_listings or 0,
            "total_sales": total_sales or 0,
            "total_earnings": total_earnings,
            "pending_earnings": pending_earnings,
        }