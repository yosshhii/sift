"""Provide database operations for users and documents."""

from sqlalchemy import delete, select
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


async def get_document(
    session: AsyncSession,
    *,
    document_id: int,
    telegram_id: int,
) -> Document | None:
    """Retrieve a document by its ID and owner's Telegram ID."""
    stmt = (
        select(Document)
        .join(User)
        .where(
            Document.id == document_id,
            User.telegram_id == telegram_id,
        )
    )

    result = await session.execute(stmt)

    return result.scalar_one_or_none()


async def get_user_documents(
    session: AsyncSession,
    *,
    telegram_id: int,
    limit: int = 5,
    offset: int = 0,
) -> list[Document]:
    """Retrieve a paginated list of user documents ordered by newest first."""
    stmt = (
        select(Document)
        .join(User)
        .where(User.telegram_id == telegram_id)
        .order_by(
            Document.created_at.desc(),
            Document.id.desc(),
        )
        .limit(limit)
        .offset(offset)
    )

    result = await session.execute(stmt)

    return list(result.scalars().all())


async def delete_document(
    session: AsyncSession,
    *,
    document_id: int,
    telegram_id: int,
) -> bool:
    """Delete a document if it belongs to the specified user."""
    user_id = select(User.id).where(User.telegram_id == telegram_id).scalar_subquery()

    stmt = (
        delete(Document)
        .where(
            Document.id == document_id,
            Document.user_id == user_id,
        )
        .returning(Document.id)
    )

    result = await session.execute(stmt)

    return result.scalar_one_or_none() is not None
