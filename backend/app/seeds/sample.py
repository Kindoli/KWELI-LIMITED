"""Load invented listings with pictures, for development only: python -m app.seeds.sample

Running it again changes nothing except the password of the sample seller, which it prints.
"""

import secrets
import uuid
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from sqlalchemy import Connection, func, select, text, update
from sqlalchemy.orm import Session

from app.core import storage
from app.core.config import get_settings
from app.core.database import get_engine
from app.core.photos import process_photo
from app.core.security import encrypt, hash_password
from app.core.sql import run_sql_file
from app.modules.identity.models import User
from app.modules.properties.models import Property, PropertyImage

SQL = Path(__file__).with_name("sample.sql")
SELLER_ID = uuid.UUID("00000000-0000-4000-8000-000000000004")
COLOURS = ("#0b3a26", "#7a5a1e", "#5b6660", "#03170f", "#1c5a3f")
LISTING_IDS = [uuid.UUID(f"20000000-0000-4000-8000-00000000000{n}") for n in (1, 2)]


def load(connection: Connection) -> bool:
    """Returns False if the records were already there."""
    if connection.scalar(select(func.count()).select_from(User).where(User.id == SELLER_ID)):
        # Phase 2 used addresses that end in .test, which the login form refuses
        connection.execute(
            text(
                "UPDATE users SET email = replace(email::text, '@example.test', '@example.com')"
                " WHERE id::text LIKE '00000000-0000-4000-8000-%'"
            )
        )
        return False
    run_sql_file(connection, SQL)
    return True


def draw_picture(number: int) -> bytes:
    """A plain picture that nobody could mistake for a real property."""
    picture = Image.new("RGB", (1600, 1067), COLOURS[number - 1])
    draw = ImageDraw.Draw(picture)
    draw.polygon([(0, 1067), (0, 760), (520, 560), (1040, 720), (1600, 500), (1600, 1067)], fill="#e8cc91")
    draw.text((80, 80), f"Sample picture {number}", font=ImageFont.load_default(90), fill="white")
    output = BytesIO()
    picture.save(output, "JPEG")
    return output.getvalue()


def complete_listings(session: Session) -> None:
    """Add the title references. They are encrypted, which the SQL file cannot do."""
    session.execute(
        update(Property)
        .where(Property.id.in_(LISTING_IDS), Property.title_reference_encrypted.is_(None))
        .values(title_reference_encrypted=encrypt("Sample title reference"))
    )


def add_pictures(session: Session, property_id: uuid.UUID) -> None:
    if session.scalar(select(PropertyImage.id).where(PropertyImage.property_id == property_id).limit(1)):
        return
    for number in range(1, 6):
        photo = process_photo(draw_picture(number))
        key = f"properties/{property_id}/{uuid.uuid4()}"
        for width, content in photo.sizes.items():
            storage.save("public-images", f"{key}-{width}.webp", content, "image/webp")
        session.add(
            PropertyImage(
                property_id=property_id,
                blob_key=key,
                alt_text=f"Sample picture {number}",
                width=photo.width,
                height=photo.height,
                sort_order=number - 1,
                is_cover=number == 1,
                processing_status="ready",
                uploaded_by=SELLER_ID,
            )
        )


def main() -> None:
    if get_settings().app_env not in ("development", "test"):
        raise SystemExit("Refused: sample data is for development only.")
    password = secrets.token_urlsafe(12)
    storage.prepare_local()
    with get_engine().begin() as connection:
        is_new = load(connection)
        with Session(connection) as session:
            session.execute(
                update(User).where(User.id == SELLER_ID).values(password_hash=hash_password(password))
            )
            complete_listings(session)
            for property_id in LISTING_IDS:
                add_pictures(session, property_id)
            session.flush()
    print("Sample data is loaded." if is_new else "Sample data was already loaded.")
    print(f"Log in as the sample seller: seller@example.com, password {password}")


if __name__ == "__main__":
    main()
