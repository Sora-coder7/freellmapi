"""Category repository for KYRO ID MARKET."""
from typing import List, Optional
from decimal import Decimal

from sqlalchemy import select, func, update, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from database.repositories.base_repo import BaseRepository
from database.models import Category


class CategoryRepository(BaseRepository[Category]):
    """Repository for category operations."""

    def __init__(self, session: AsyncSession):
        super().__init__(Category, session)

    async def get_by_slug(self, slug: str) -> Optional[Category]:
        """Get category by slug."""
        stmt = select(Category).where(Category.slug == slug)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_active_categories(self) -> List[Category]:
        """Get all active categories ordered by sort_order."""
        stmt = (
            select(Category)
            .where(Category.is_active == True)
            .order_by(Category.sort_order, Category.name)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_root_categories(self) -> List[Category]:
        """Get root categories (no parent)."""
        stmt = (
            select(Category)
            .where(and_(Category.is_active == True, Category.parent_id.is_(None)))
            .order_by(Category.sort_order, Category.name)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_subcategories(self, parent_id: int) -> List[Category]:
        """Get subcategories of a parent category."""
        stmt = (
            select(Category)
            .where(and_(Category.is_active == True, Category.parent_id == parent_id))
            .order_by(Category.sort_order, Category.name)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_category_tree(self) -> List[Category]:
        """Get full category tree with children loaded."""
        stmt = (
            select(Category)
            .options(selectinload(Category.children))
            .where(and_(Category.is_active == True, Category.parent_id.is_(None)))
            .order_by(Category.sort_order, Category.name)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_with_listings_count(self, category_id: int) -> Optional[dict]:
        """Get category with listings count."""
        category = await self.get_by_id(category_id)
        if not category:
            return None

        total_listings = await self.session.scalar(
            select(func.count()).select_from(Category.listings.property.mapper.class_).where(
                and_(
                    Category.listings.property.mapper.class_.category_id == category_id,
                    Category.listings.property.mapper.class_.status == "active"
                )
            )
        )

        return {
            "category": category,
            "active_listings_count": total_listings or 0,
        }

    async def create_category(
        self,
        name: str,
        slug: str,
        description: Optional[str] = None,
        icon: Optional[str] = None,
        image_url: Optional[str] = None,
        parent_id: Optional[int] = None,
        commission_percent: Decimal = Decimal("5.00"),
        sort_order: int = 0,
    ) -> Category:
        """Create a new category."""
        category = Category(
            name=name,
            slug=slug,
            description=description,
            icon=icon,
            image_url=image_url,
            parent_id=parent_id,
            commission_percent=commission_percent,
            sort_order=sort_order,
            is_active=True,
        )
        self.session.add(category)
        await self.session.flush()
        await self.session.refresh(category)
        return category

    async def update_category(
        self,
        category_id: int,
        **kwargs
    ) -> Optional[Category]:
        """Update category."""
        return await self.update(category_id, **kwargs)

    async def get_commission_percent(self, category_id: int) -> Decimal:
        """Get commission percent for a category."""
        category = await self.get_by_id(category_id)
        return category.commission_percent if category else Decimal("5.00")