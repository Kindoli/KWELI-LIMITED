"""Places, from countries down to neighbourhoods, and currencies."""

from sqlalchemy import CHAR, ForeignKey, Identity, SmallInteger, UniqueConstraint, text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Currency(Base):
    """Currencies and how many decimals each uses. UGX uses none."""

    __tablename__ = "currencies"

    code: Mapped[str] = mapped_column(CHAR(3), primary_key=True)
    name: Mapped[str]
    minor_units: Mapped[int] = mapped_column(SmallInteger, server_default=text("2"))


class Country(Base):
    """Markets. Only active countries appear to users."""

    __tablename__ = "countries"

    code: Mapped[str] = mapped_column(CHAR(2), primary_key=True)
    name: Mapped[str] = mapped_column(unique=True)
    default_currency: Mapped[str] = mapped_column(CHAR(3), ForeignKey("currencies.code"))
    phone_prefix: Mapped[str]
    timezone: Mapped[str]
    is_active: Mapped[bool] = mapped_column(server_default=text("false"))


class Region(Base):
    """First administrative level, for example Central."""

    __tablename__ = "regions"
    __table_args__ = (UniqueConstraint("country_code", "code"),)

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    country_code: Mapped[str] = mapped_column(CHAR(2), ForeignKey("countries.code"))
    code: Mapped[str]
    name: Mapped[str]


class District(Base):
    """Second administrative level: district in Uganda, county in Kenya."""

    __tablename__ = "districts"
    __table_args__ = (UniqueConstraint("region_id", "slug"),)

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    region_id: Mapped[int] = mapped_column(ForeignKey("regions.id"))
    code: Mapped[str] = mapped_column(unique=True)
    name: Mapped[str]
    slug: Mapped[str]
    is_launch_area: Mapped[bool] = mapped_column(server_default=text("false"))


class City(Base):
    """City, municipality or town within a district."""

    __tablename__ = "cities"
    __table_args__ = (UniqueConstraint("district_id", "slug"),)

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    district_id: Mapped[int] = mapped_column(ForeignKey("districts.id"))
    name: Mapped[str]
    slug: Mapped[str]


class Location(Base):
    """Neighbourhoods buyers search for. Each can have a landing page."""

    __tablename__ = "locations"

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    district_id: Mapped[int] = mapped_column(ForeignKey("districts.id"))
    city_id: Mapped[int | None] = mapped_column(ForeignKey("cities.id"))
    name: Mapped[str]
    slug: Mapped[str] = mapped_column(unique=True)
    is_popular: Mapped[bool] = mapped_column(server_default=text("false"))
    intro_text: Mapped[str | None]
