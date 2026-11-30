"""Notification repository for KYRO ID MARKET."""
from typing import List, Optional
from datetime import datetime

from sqlalchemy import select, func, update, and_, or_, desc
from sqlalchemy.ext.asyncio import AsyncSession

from database.repositories.base_repo import BaseRepository
from database.models import Notification, NotificationType, User


class NotificationRepository(BaseRepository[Notification]):
    """Repository for notification operations."""

    def __init__(self, session: AsyncSession):
        super().__init__(Notification, session)

    async def create_notification(
        self,
        user_id: int,
        notification_type: NotificationType,
        title: str,
        message: str,
        data: Optional[dict] = None,
    ) -> Notification:
        """Create a new notification."""
        notification = Notification(
            user_id=user_id,
            type=notification_type,
            title=title,
            message=message,
            data=data or {},
            is_read=False,
            sent_via_telegram=False,
        )
        self.session.add(notification)
        await self.session.flush()
        await self.session.refresh(notification)
        return notification

    async def mark_as_read(self, notification_id: int) -> Optional[Notification]:
        """Mark notification as read."""
        return await self.update(
            notification_id,
            is_read=True,
            read_at=datetime.utcnow(),
        )

    async def mark_all_as_read(self, user_id: int) -> int:
        """Mark all user notifications as read."""
        stmt = (
            update(Notification)
            .where(and_(Notification.user_id == user_id, Notification.is_read == False))
            .values(is_read=True, read_at=datetime.utcnow())
        )
        result = await self.session.execute(stmt)
        return result.rowcount

    async def get_user_notifications(
        self,
        user_id: int,
        is_read: Optional[bool] = None,
        notification_type: Optional[NotificationType] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Notification]:
        """Get user notifications."""
        stmt = select(Notification).where(Notification.user_id == user_id)

        if is_read is not None:
            stmt = stmt.where(Notification.is_read == is_read)

        if notification_type:
            stmt = stmt.where(Notification.type == notification_type)

        stmt = stmt.order_by(Notification.created_at.desc()).offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def count_unread(self, user_id: int) -> int:
        """Count unread notifications for user."""
        stmt = select(func.count()).select_from(Notification).where(
            and_(Notification.user_id == user_id, Notification.is_read == False)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one()

    async def mark_telegram_sent(self, notification_id: int, message_id: Optional[int] = None) -> Optional[Notification]:
        """Mark notification as sent via Telegram."""
        kwargs = {"sent_via_telegram": True}
        if message_id:
            kwargs["telegram_message_id"] = message_id
        return await self.update(notification_id, **kwargs)

    async def get_recent_notifications(self, user_id: int, limit: int = 10) -> List[Notification]:
        """Get recent notifications for user."""
        stmt = (
            select(Notification)
            .where(Notification.user_id == user_id)
            .order_by(Notification.created_at.desc())
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def create_bulk_notifications(
        self,
        user_ids: List[int],
        notification_type: NotificationType,
        title: str,
        message: str,
        data: Optional[dict] = None,
    ) -> List[Notification]:
        """Create notifications for multiple users."""
        notifications = []
        for user_id in user_ids:
            notification = Notification(
                user_id=user_id,
                type=notification_type,
                title=title,
                message=message,
                data=data or {},
                is_read=False,
                sent_via_telegram=False,
            )
            notifications.append(notification)

        self.session.add_all(notifications)
        await self.session.flush()
        return notifications