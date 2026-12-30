# KWELI Testing Strategy

## 1. Approach

Test hardest where a mistake costs trust or money: permissions, badges, commission, private data. Tests are written with each feature, not at the end.

| Kind | Tool | Covers | Runs |
|---|---|---|---|
| Unit | Pytest | Commission, status rules, unit conversion, validity dates | Every pull request |
| Integration | Pytest with real PostgreSQL | Services, triggers, views | Every pull request |
| API | Pytest with HTTPX | Every endpoint: success, invalid, not allowed | Every pull request |
| Authentication | Pytest | Login, reset, session end, MFA, limits | Every pull request |
| Authorisation | Pytest | Every role against every endpoint | Every pull request |
| Database integrity | Pytest | Rules that must hold even when code is wrong | Every pull request |
| File upload | Pytest with Azurite | Disguised files, size, GPS removal, private access | Every pull request |
| Components | Vitest, Testing Library | Forms, badges, filters | Every pull request |
| End to end | Playwright | Seven journeys below | Pull requests to `main` |
| Mobile | Playwright at 360, 390, 768, 1280 px | No sideways scroll, main action reachable | With end to end |
| Accessibility | axe in Playwright, manual keyboard check | WCAG 2.2 AA | With end to end, plus per phase |
| Security | `pip-audit`, `npm audit`, CodeQL, OWASP ZAP baseline | Known faults, headers | Weekly and before launch |
| Performance | Lighthouse CI, k6 | LCP, 50 simultaneous users, search under 300 ms at the 95th percentile with 10,000 listings | Phase 11 and before launch |

Use real PostgreSQL in tests, never SQLite, because KWELI relies on PostgreSQL features.

**Coverage:** 80% of the backend overall and 100% of branches in commission, permissions and verification. A number does not prove quality, so reviewers still ask, "What would break this?"

## 2. End-to-end journeys

1. Visitor searches, opens a listing, enquires and receives a reference.
2. Seller registers, verifies, creates and submits a listing.
3. Reviewer requests a change, the seller corrects it, the reviewer publishes.
4. Reviewer and partner complete checks, a second person awards KWELI Verified, then a revocation removes it.
5. Finance records an agreement, a sale and two part payments.
6. A promotion is requested, paid, activated and ended.
7. Admin suspends a seller, and the seller's listings disappear.

## 3. Examples

**Commission calculation.** The function and tests below were run with Pytest while preparing this document. They become `modules/monetisation/commission.py` and `tests/unit/test_commission.py`.

```python
from decimal import ROUND_HALF_UP, Decimal


def calculate_commission(
    price: Decimal,
    commission_type: str,
    *,
    percentage: Decimal | None = None,
    fixed_amount: Decimal | None = None,
    minimum_amount: Decimal | None = None,
    minor_units: int = 0,
) -> Decimal:
    """Commission before tax, rounded half up to the currency's smallest unit."""
    if price <= 0:
        raise ValueError("price must be above zero")
    if commission_type == "fixed" and fixed_amount is not None:
        amount = fixed_amount
    elif commission_type == "percentage" and percentage is not None:
        amount = price * percentage / Decimal(100)
    elif commission_type == "percentage_with_minimum" and percentage is not None and minimum_amount is not None:
        amount = max(price * percentage / Decimal(100), minimum_amount)
    else:
        raise ValueError("terms do not match commission type")
    return amount.quantize(Decimal(1).scaleb(-minor_units), rounding=ROUND_HALF_UP)
```

```python
from decimal import Decimal as D

import pytest

from app.modules.monetisation.commission import calculate_commission


@pytest.mark.parametrize(
    ("price", "kind", "terms", "expected"),
    [
        (D("350000000"), "percentage", {"percentage": D("3")}, D("10500000")),
        (D("350000000"), "fixed", {"fixed_amount": D("8000000")}, D("8000000")),
        (D("120000000"), "percentage_with_minimum", {"percentage": D("3"), "minimum_amount": D("5000000")}, D("5000000")),
        (D("350000000"), "percentage_with_minimum", {"percentage": D("3"), "minimum_amount": D("5000000")}, D("10500000")),
        (D("50"), "percentage", {"percentage": D("1")}, D("1")),  # 0.5 rounds up
    ],
)
def test_commission(price, kind, terms, expected):
    assert calculate_commission(price, kind, **terms) == expected


def test_two_decimal_currency():
    assert calculate_commission(D("1000.55"), "percentage", percentage=D("3"), minor_units=2) == D("30.02")


@pytest.mark.parametrize("price", [D("0"), D("-1")])
def test_price_must_be_positive(price):
    with pytest.raises(ValueError):
        calculate_commission(price, "percentage", percentage=D("3"))


def test_missing_terms_are_refused():
    with pytest.raises(ValueError):
        calculate_commission(D("100"), "fixed", percentage=D("3"))
```

The remaining examples show the intended pattern. They depend on code that does not exist yet and have not been run.

**Permissions**

```python
@pytest.mark.parametrize("role", ["buyer", "seller", "partner"])
async def test_admin_dashboard_is_staff_only(client_as, role):
    response = await client_as(role).get("/api/v1/admin/dashboard")
    assert response.status_code == 403


async def test_seller_cannot_read_another_sellers_enquiry(client_as, enquiry_of_other_seller):
    response = await client_as("seller").get(f"/api/v1/enquiries/{enquiry_of_other_seller.id}")
    assert response.status_code == 404
```

**Private fields never leak**

```python
PRIVATE = {"address_private", "title_reference", "encumbrance_details", "occupant_details", "contact_phone", "contact_email"}


async def test_public_listing_has_no_private_fields(client, published_property):
    body = (await client.get(f"/api/v1/properties/{published_property.id}")).json()
    assert PRIVATE.isdisjoint(all_keys(body))
    assert body["map"]["is_exact"] is False
```

**A disguised upload**

```python
async def test_executable_named_pdf_is_refused(client_as, upload):
    key = await upload("title.pdf", b"MZ\x90\x00not a pdf")
    response = await client_as("seller").post("/api/v1/properties/{id}/documents", json={"upload_key": key, "document_type": "certificate_of_title"})
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "invalid_file"
```

**Component** (`BadgeRow.test.tsx`)

```tsx
import { render, screen } from "@testing-library/react";
import { expect, it } from "vitest";
import { BadgeRow } from "./BadgeRow";

const none = { seller_verified: false, documents_reviewed: false, independently_inspected: false, kweli_verified: false };

it("never implies a property check from a seller check", () => {
  const { container } = render(<BadgeRow badges={{ ...none, seller_verified: true }} />);
  expect(container).toBeEmptyDOMElement();
});

it("shows a document review on its own", () => {
  render(<BadgeRow badges={{ ...none, documents_reviewed: true }} />);
  expect(screen.getByText("Documents Reviewed")).toBeInTheDocument();
  expect(screen.queryByText("KWELI Verified")).toBeNull();
});
```

**End to end**

```ts
import { expect, test } from "@playwright/test";

test("a visitor can enquire", async ({ page }) => {
  await page.goto("/land");
  await page.getByRole("article").first().getByRole("link").click();
  await page.getByLabel("Name").fill("Test Buyer");
  await page.getByLabel("Email").fill("buyer@example.test");
  await page.getByLabel("Message").fill("Is this plot still available?");
  await page.getByLabel(/privacy/i).check();
  await page.getByRole("button", { name: "Enquire" }).click();
  await expect(page.getByText(/KW-ENQ-\d{6}/)).toBeVisible();
});
```

## 4. Test data

Each test creates what it needs and rolls back. People and properties are invented, using `example.test` addresses. Production data is never copied into tests.

## 5. Continuous integration

The pipeline is in [Deployment and DevOps](KWELI_Deployment_and_DevOps.md), section 6. A pull request cannot merge while any check fails. A failing test is fixed or the feature is corrected. It is never switched off to make the build pass.

## 6. Before launch

Full regression, security scan with no high finding, restore rehearsal, takedown rehearsal, and testing on a real low-cost Android phone over mobile data in Kampala.
