"""Listing repository for KYRO ID MARKET."""
from typing import List, Optional, Tuple
from decimal import Decimal
from datetime import datetime

from sqlalchemy import select, func, update, and_, or_, desc, asc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload, joinedload

from database.repositories.base_repo import BaseRepository
from database.models import (
    Listing, ListingImage, ListingStatus, Category, User, UserRole
)


class ListingRepository(BaseRepository[Listing]):
    """Repository for listing operations."""

    def __init__(self, session: AsyncSession):
        super().__init__(Listing, session)

    async def get_by_slug(self, slug: str) -> Optional[Listing]:
        """Get listing by slug."""
        stmt = select(Listing).where(Listing.slug == slug)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_with_details(self, listing_id: int) -> Optional[Listing]:
        """Get listing with seller, category, and images loaded."""
        stmt = (
            select(Listing)
            .options(
                selectinload(Listing.seller).selectinload(User.seller_profile),
                selectinload(Listing.category),
                selectinload(Listing.images),
            )
            .where(Listing.id == listing_id)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def create_listing(
        self,
        seller_id: int,
        category_id: int,
        title: str,
        slug: str,
        description: str,
        price: Decimal,
        short_description: Optional[str] = None,
        original_price: Optional[Decimal] = None,
        tags: Optional[List[str]] = None,
        metadata: Optional[dict] = None,
        is_digital: bool = True,
        delivery_time_hours: Optional[int] = None,
        requires_authorization: bool = True,
        authorization_proof_url: Optional[str] = None,
    ) -> Listing:
        """Create a new listing."""
        listing = Listing(
            seller_id=seller_id,
            category_id=category_id,
            title=title,
            slug=slug,
            description=description,
            short_description=short_description,
            price=price,
            original_price=original_price,
            status=ListingStatus.DRAFT,
            tags=tags or [],
            metadata=metadata or {},
            is_digital=is_digital,
            delivery_time_hours=delivery_time_hours,
            requires_authorization=requires_authorization,
            authorization_proof_url=authorization_proof_url,
        )
        self.session.add(listing)
        await self.session.flush()
        await self.session.refresh(listing)
        return listing

    async def add_image(
        self,
        listing_id: int,
        image_url: str,
        thumbnail_url: Optional[str] = None,
        alt_text: Optional[str] = None,
        sort_order: int = 0,
        is_primary: bool = False,
    ) -> ListingImage:
        """Add an image to a listing."""
        # If this is primary, unset other primary images
        if is_primary:
            await self.session.execute(
                update(ListingImage)
                .where(and_(ListingImage.listing_id == listing_id, ListingImage.is_primary == True))
                .values(is_primary=False)
            )

        image = ListingImage(
            listing_id=listing_id,
            image_url=image_url,
            thumbnail_url=thumbnail_url,
            alt_text=alt_text,
            sort_order=sort_order,
            is_primary=is_primary,
        )
        self.session.add(image)
        await self.session.flush()
        await self.session.refresh(image)
        return image

    async def submit_for_approval(self, listing_id: int) -> Optional[Listing]:
        """Submit listing for approval."""
        return await self.update(
            listing_id,
            status=ListingStatus.PENDING_APPROVAL,
        )

    async def approve_listing(self, listing_id: int, admin_id: int) -> Optional[Listing]:
        """Approve a listing."""
        return await self.update(
            listing_id,
            status=ListingStatus.APPROVED,
            approved_at=datetime.utcnow(),
            approved_by=admin_id,
        )

    async def reject_listing(self, listing_id: int, reason: str, admin_id: int) -> Optional[Listing]:
        """Reject a listing."""
        return await self.update(
            listing_id,
            status=ListingStatus.REJECTED,
            rejection_reason=reason,
            approved_by=admin_id,
        )

    async def activate_listing(self, listing_id: int) -> Optional[Listing]:
        """Activate an approved listing."""
        return await self.update(
            listing_id,
            status=ListingStatus.ACTIVE,
            published_at=datetime.utcnow(),
        )

    async def pause_listing(self, listing_id: int) -> Optional[Listing]:
        """Pause an active listing."""
        return await self.update(listing_id, status=ListingStatus.PAUSED)

    async def resume_listing(self, listing_id: int) -> Optional[Listing]:
        """Resume a paused listing."""
        return await self.update(listing_id, status=ListingStatus.ACTIVE)

    async def mark_sold(self, listing_id: int) -> Optional[Listing]:
        """Mark listing as sold."""
        return await self.update(listing_id, status=ListingStatus.SOLD)

    async def remove_listing(self, listing_id: int) -> Optional[Listing]:
        """Remove a listing."""
        return await self.update(listing_id, status=ListingStatus.REMOVED)

    async def update_listing(
        self,
        listing_id: int,
        title: Optional[str] = None,
        description: Optional[str] = None,
        short_description: Optional[str] = None,
        price: Optional[Decimal] = None,
        original_price: Optional[Decimal] = None,
        category_id: Optional[int] = None,
        tags: Optional[List[str]] = None,
        metadata: Optional[dict] = None,
        delivery_time_hours: Optional[int] = None,
        requires_authorization: Optional[bool] = None,
        authorization_proof_url: Optional[str] = None,
    ) -> Optional[Listing]:
        """Update listing details."""
        kwargs = {}
        if title is not None:
            kwargs["title"] = title
        if description is not None:
            kwargs["description"] = description
        if short_description is not None:
            kwargs["short_description"] = short_description
        if price is not None:
            kwargs["price"] = price
        if original_price is not None:
            kwargs["original_price"] = original_price
        if category_id is not None:
            kwargs["category_id"] = category_id
        if tags is not None:
            kwargs["tags"] = tags
        if metadata is not None:
            kwargs["metadata"] = metadata
        if delivery_time_hours is not None:
            kwargs["delivery_time_hours"] = delivery_time_hours
        if requires_authorization is not None:
            kwargs["requires_authorization"] = requires_authorization
        if authorization_proof_url is not None:
            kwargs["authorization_proof_url"] = authorization_proof_url

        # If listing was approved/active, move back to pending approval
        listing = await self.get_by_id(listing_id)
        if listing and listing.status in [ListingStatus.APPROVED, ListingStatus.ACTIVE]:
            kwargs["status"] = ListingStatus.PENDING_APPROVAL
            kwargs["approved_at"] = None
            kwargs["approved_by"] = None
            kwargs["published_at"] = None

        return await self.update(listing_id, **kwargs)

    async def increment_views(self, listing_id: int) -> None:
        """Increment listing view count."""
        await self.session.execute(
            update(Listing)
            .where(Listing.id == listing_id)
            .values(views_count=Listing.views_count + 1)
        )

    async def increment_orders(self, listing_id: int) -> None:
        """Increment listing order count."""
        await self.session.execute(
            update(Listing)
            .where(Listing.id == listing_id)
            .values(orders_count=Listing.orders_count + 1)
        )

    async def update_rating(self, listing_id: int, new_rating: Decimal, reviews_count: int) -> None:
        """Update listing rating."""
        await self.session.execute(
            update(Listing)
            .where(Listing.id == listing_id)
            .values(rating=new_rating, reviews_count=reviews_count)
        )

    async def get_seller_listings(
        self,
        seller_id: int,
        status: Optional[ListingStatus] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Listing]:
        """Get seller's listings with optional status filter."""
        stmt = (
            select(Listing)
            .options(selectinload(Listing.category), selectinload(Listing.images))
            .where(Listing.seller_id == seller_id)
        )
        if status:
            stmt = stmt.where(Listing.status == status)
        stmt = stmt.order_by(Listing.created_at.desc()).offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def count_seller_listings(self, seller_id: int, status: Optional[ListingStatus] = None) -> int:
        """Count seller's listings."""
        stmt = select(func.count()).select_from(Listing).where(Listing.seller_id == seller_id)
        if status:
            stmt = stmt.where(Listing.status == status)
        result = await self.session.execute(stmt)
        return result.scalar_one()

    async def search_listings(
        self,
        query: Optional[str] = None,
        category_id: Optional[int] = None,
        min_price: Optional[Decimal] = None,
        max_price: Optional[Decimal] = None,
        status: ListingStatus = ListingStatus.ACTIVE,
        sort_by: str = "created_at",
        sort_order: str = "desc",
        skip: int = 0,
        limit: int = 100,
        seller_id: Optional[int] = None,
        is_featured: Optional[bool] = None,
    ) -> Tuple[List[Listing], int]:
        """Search listings with filters and pagination."""
        stmt = (
            select(Listing)
            .options(
                selectinload(Listing.seller).selectinload(User.seller_profile),
                selectinload(Listing.category),
                selectinload(Listing.images),
            )
            .where(Listing.status == status)
        )

        if query:
            stmt = stmt.where(
                or_(
                    Listing.title.ilike(f"%{query}%"),
                    Listing.description.ilike(f"%{query}%"),
                    Listing.tags.contains([query]),
                )
            )

        if category_id:
            stmt = stmt.where(Listing.category_id == category_id)

        if min_price is not None:
            stmt = stmt.where(Listing.price >= min_price)

        if max_price is not None:
            stmt = stmt.where(Listing.price <= max_price)

        if seller_id:
            stmt = stmt.where(Listing.seller_id == seller_id)

        if is_featured is not None:
            stmt = stmt.where(Listing.is_featured == is_featured)

        # Get total count
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = await self.session.scalar(count_stmt) or 0

        # Apply sorting
        sort_column = getattr(Listing, sort_by, Listing.created_at)
        if sort_order == "desc":
            stmt = stmt.order_by(desc(sort_column))
        else:
            stmt = stmt.order_by(asc(sort_column))

        stmt = stmt.offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        listings = list(result.scalars().all())

        return listings, total

    async def get_featured_listings(self, limit: int = 10) -> List[Listing]:
        """Get featured active listings."""
        stmt = (
            select(Listing)
            .options(
                selectinload(Listing.seller).selectinload(User.seller_profile),
                selectinload(Listing.category),
                selectinload(Listing.images),
            )
            .where(and_(Listing.status == ListingStatus.ACTIVE, Listing.is_featured == True))
            .order_by(Listing.created_at.desc())
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_latest_listings(self, limit: int = 10) -> List[Listing]:
        """Get latest active listings."""
        stmt = (
            select(Listing)
            .options(
                selectinload(Listing.seller).selectinload(User.seller_profile),
                selectinload(Listing.category),
                selectinload(Listing.images),
            )
            .where(Listing.status == ListingStatus.ACTIVE)
            .order_by(Listing.published_at.desc().nullslast(), Listing.created_at.desc())
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_pending_approval(self, skip: int = 0, limit: int = 100) -> List[Listing]:
        """Get listings pending approval."""
        stmt = (
            select(Listing)
            .options(
                selectinload(Listing.seller).selectinload(User.seller_profile),
                selectinload(Listing.category),
                selectinload(Listing.images),
            )
            .where(Listing.status == ListingStatus.PENDING_APPROVAL)
            .order_by(Listing.created_at.asc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def count_pending_approval(self) -> int:
        """Count listings pending approval."""
        stmt = select(func.count()).select_from(Listing).where(Listing.status == ListingStatus.PENDING_APPROVAL)
        result = await self.session.execute(stmt)
        return result.scalar_one()

    async def check_duplicate_listing(self, seller_id: int, title: str, category_id: int) -> bool:
        """Check if seller has a duplicate listing."""
        stmt = select(func.count()).select_from(Listing).where(
            and_(
                Listing.seller_id == seller_id,
                Listing.category_id == category_id,
                Listing.title == title,
                Listing.status.in_([ListingStatus.DRAFT, ListingStatus.PENDING_APPROVAL, ListingStatus.APPROVED, ListingStatus.ACTIVE]),
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one() > 0