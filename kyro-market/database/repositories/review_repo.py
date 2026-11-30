"""Review repository for KYRO ID MARKET."""
from typing import List, Optional
from decimal import Decimal
from datetime import datetime

from sqlalchemy import select, func, update, and_, or_, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from database.repositories.base_repo import BaseRepository
from database.models import Review, Order, Listing, User


class ReviewRepository(BaseRepository[Review]):
    """Repository for review operations."""

    def __init__(self, session: AsyncSession):
        super().__init__(Review, session)

    async def get_with_details(self, review_id: int) -> Optional[Review]:
        """Get review with reviewer, reviewee, order, and listing loaded."""
        stmt = (
            select(Review)
            .options(
                selectinload(Review.reviewer),
                selectinload(Review.reviewee),
                selectinload(Review.order),
                selectinload(Review.listing),
            )
            .where(Review.id == review_id)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def create_review(
        self,
        order_id: int,
        reviewer_id: int,
        reviewee_id: int,
        listing_id: int,
        rating: int,
        title: Optional[str] = None,
        comment: Optional[str] = None,
    ) -> Review:
        """Create a new review."""
        review = Review(
            order_id=order_id,
            reviewer_id=reviewer_id,
            reviewee_id=reviewee_id,
            listing_id=listing_id,
            rating=rating,
            title=title,
            comment=comment,
            is_verified_purchase=True,
            is_public=True,
        )
        self.session.add(review)
        await self.session.flush()
        await self.session.refresh(review)
        return review

    async def add_seller_response(
        self,
        review_id: int,
        response: str,
    ) -> Optional[Review]:
        """Add seller response to review."""
        return await self.update(
            review_id,
            seller_response=response,
            seller_responded_at=datetime.utcnow(),
        )

    async def get_order_review(self, order_id: int, reviewer_id: int) -> Optional[Review]:
        """Get review for an order by a specific reviewer."""
        stmt = select(Review).where(
            and_(Review.order_id == order_id, Review.reviewer_id == reviewer_id)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_listing_reviews(
        self,
        listing_id: int,
        is_public: bool = True,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Review]:
        """Get reviews for a listing."""
        stmt = (
            select(Review)
            .options(selectinload(Review.reviewer))
            .where(and_(Review.listing_id == listing_id, Review.is_public == is_public))
            .order_by(Review.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_seller_reviews(
        self,
        seller_id: int,
        is_public: bool = True,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Review]:
        """Get reviews for a seller (as reviewee)."""
        stmt = (
            select(Review)
            .options(
                selectinload(Review.reviewer),
                selectinload(Review.listing),
                selectinload(Review.order),
            )
            .where(and_(Review.reviewee_id == seller_id, Review.is_public == is_public))
            .order_by(Review.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_seller_rating_stats(self, seller_id: int) -> dict:
        """Get seller's rating statistics."""
        stmt = select(
            func.count(Review.id).label("total_reviews"),
            func.coalesce(func.avg(Review.rating), Decimal("0.00")).label("average_rating"),
            func.coalesce(func.sum(case((Review.rating == 5, 1), else_=0)), 0).label("five_star"),
            func.coalesce(func.sum(case((Review.rating == 4, 1), else_=0)), 0).label("four_star"),
            func.coalesce(func.sum(case((Review.rating == 3, 1), else_=0)), 0).label("three_star"),
            func.coalesce(func.sum(case((Review.rating == 2, 1), else_=0)), 0).label("two_star"),
            func.coalesce(func.sum(case((Review.rating == 1, 1), else_=0)), 0).label("one_star"),
        ).where(and_(Review.reviewee_id == seller_id, Review.is_public == True))

        from sqlalchemy import case
        result = await self.session.execute(stmt)
        row = result.one()

        return {
            "total_reviews": row.total_reviews or 0,
            "average_rating": round(float(row.average_rating or 0), 2),
            "rating_distribution": {
                "5": row.five_star or 0,
                "4": row.four_star or 0,
                "3": row.three_star or 0,
                "2": row.two_star or 0,
                "1": row.one_star or 0,
            },
        }

    async def get_user_given_reviews(
        self,
        user_id: int,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Review]:
        """Get reviews given by a user."""
        stmt = (
            select(Review)
            .options(
                selectinload(Review.reviewee),
                selectinload(Review.listing),
                selectinload(Review.order),
            )
            .where(Review.reviewer_id == user_id)
            .order_by(Review.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def can_review_order(self, order_id: int, user_id: int) -> bool:
        """Check if user can review an order."""
        from database.models import Order, OrderStatus

        stmt = select(Order).where(
            and_(
                Order.id == order_id,
                Order.buyer_id == user_id,
                Order.status == OrderStatus.COMPLETED,
            )
        )
        result = await self.session.execute(stmt)
        order = result.scalar_one_or_none()

        if not order:
            return False

        # Check if already reviewed
        existing = await self.get_order_review(order_id, user_id)
        return existing is None