"""Provide database operations for users and documents."""

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from sift.database import Document, User


async def get_or_create_user(session: AsyncSession, telegram_id: int) -> User:
    """Retrieve a user by Telegram ID or create a new one."""
    stmt = (
        insert(User)
        .values(telegram_id=telegram_id)
        .on_conflict_do_nothing(index_elements=[User.telegram_id])
    )

    await session.execute(stmt)

    result = await session.execute(select(User).where(User.telegram_id == telegram_id))

    return result.scalar_one()


async def create_document(
    session: AsyncSession,
    *,
    user_id: int,
    file_name: str,
    content: str,
    summary: str,
) -> Document:
    """Create a document and associate it with a user."""
    document = Document(
        user_id=user_id,
        file_name=file_name,
        content=content,
        summary=summary,
    )

    session.add(document)

    await session.flush()

    return document
