"""Rules for finding published listings."""

import uuid
from collections.abc import Sequence
from decimal import Decimal

from sqlalchemy.orm import Session

from app.modules.monetisation import service as monetisation
from app.modules.properties import service as properties
from app.modules.search import repository
from app.modules.search.schemas import PropertyCard, SearchPage, SearchQuery, Sitemap, SitemapProperty
from app.modules.search.words import REFERENCE, understand
from app.modules.verification import service as verification

LISTINGS_FOR_A_PLACE_PAGE = 3
SITEMAP_LIMIT = 45_000  # search engines accept 50,000 addresses in one file


def search(session: Session, query: SearchQuery) -> SearchPage:
    if query.q and (reference := REFERENCE.match(query.q)):
        found = repository.by_reference(session, reference.group(1).upper())
        items = _describe(session, found)
        return SearchPage(items=items, page=1, page_size=query.page_size, total=len(items), featured=[])

    words = understand(query.q or "")
    # A kind chosen on the form counts more than a word in the text
    kinds = {query.kind} if query.kind else words.kinds
    conditions = repository.matching(query, words.text, kinds)
    rows = repository.find(
        session,
        conditions,
        repository.order(query, words.text),
        offset=(query.page - 1) * query.page_size,
        limit=query.page_size,
    )
    promoted = repository.featured(session, monetisation.featured_ids(session), conditions, 2)
    return SearchPage(
        items=_describe(session, rows),
        page=query.page,
        page_size=query.page_size,
        total=repository.count(session, conditions),
        featured=_describe(session, promoted),
    )


def list_featured(session: Session, limit: int) -> list[PropertyCard]:
    return _describe(session, repository.featured(session, monetisation.featured_ids(session), [], limit))


def list_latest(session: Session, limit: int) -> list[PropertyCard]:
    query = SearchQuery()
    rows = repository.find(
        session, repository.matching(query, [], []), repository.order(query, []), limit=limit
    )
    return _describe(session, rows)


def list_similar(session: Session, property_id: uuid.UUID) -> list[PropertyCard]:
    """Up to 4 of the same kind in the same district, within 30% of the price. Nearest price first."""
    listing, kind = properties.find_public(session, property_id)
    price = listing.price or Decimal(0)
    rows = repository.similar(session, listing, kind, price * Decimal("0.7"), price * Decimal("1.3"), 4)
    return _describe(session, rows)


def get_sitemap(session: Session) -> Sitemap:
    return Sitemap(
        properties=[
            SitemapProperty(slug=listing.slug, changed_at=listing.updated_at)
            for listing in repository.list_public_addresses(session, SITEMAP_LIMIT)
            if listing.slug
        ],
        places=list(repository.list_places_with(session, LISTINGS_FOR_A_PLACE_PAGE)),
    )


def _describe(session: Session, rows: Sequence[repository.Card]) -> list[PropertyCard]:
    ids = [listing.id for listing, _, _ in rows]
    badges = verification.badges_of(session, ids)
    promoted = monetisation.featured_ids(session)
    return [
        PropertyCard.model_validate(
            {
                **properties.columns_of(listing, PropertyCard),
                "kind": kind,
                "category": listing.category_code,
                "cover_image_url": properties.image_url(cover, 800) if cover else None,
                "badges": badges[listing.id],
                "is_featured": listing.id in promoted,
            }
        )
        for listing, kind, cover in rows
    ]
