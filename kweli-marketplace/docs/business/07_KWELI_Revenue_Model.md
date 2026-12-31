# 07. KWELI Revenue Model and Monetisation Strategy

Commission and featured listings are confirmed [C6]. Every rate and volume below is an assumption or recommendation.

## 1. Commission

### How it works

1. KWELI and the seller sign an agreement for a property.
2. KWELI introduces a buyer and logs it with an enquiry reference.
3. The sale completes between the parties.
4. KWELI calculates commission from that agreement and invoices the seller.

### Terms every agreement should state [R, wording L8]

| Term | Suggested default |
|---|---|
| Type | Percentage, fixed amount, or percentage with a minimum |
| Base | Actual sale price, excluding taxes and the buyer's costs |
| Payer | Seller [A4] |
| When due | On signing of the sale agreement or on transfer. Choose one per agreement |
| Introduction period | 12 months from the logged introduction [R2] |
| Tax | State whether the figure includes VAT, if VAT applies [L6] |
| Exclusivity | Non-exclusive at launch |

### Setting the rate

Agents reportedly charge sellers 5% to 10% ([Global Property Guide](https://www.globalpropertyguide.com/Africa/Uganda/Buying-Guide), undated). KWELI often works beside an agent who also needs paying, so it cannot assume the full rate. Suggested opening positions for negotiation [R]:

| Seller | Opening position |
|---|---|
| Direct owner, no agent | 4% to 5% |
| Agent or agency | 2% to 3%, or a share of the agent's commission |
| Developer, several units | 2% to 3%, or a fixed amount per unit |

The planning model uses 3% [A5].

### Worked examples

| Agreement | Sale price (UGX) | Commission (UGX) |
|---|---|---|
| 3% | 350,000,000 | 10,500,000 |
| Fixed 8,000,000 | 350,000,000 | 8,000,000 |
| 3%, minimum 5,000,000 | 120,000,000 | 5,000,000 (3% would be 3,600,000) |

Amounts are rounded to the nearest shilling, half up. Tax is recorded separately.

### Protecting commission

This is the largest commercial risk. The controls work together:

- Signed agreement before publication [C18].
- KWELI makes the first introduction, and seller phone numbers stay private [R9].
- The enquiry reference, buyer, seller, property and time are stored permanently.
- KWELI contacts both parties 7, 30 and 90 days after the introduction.
- The seller must record a reason when withdrawing a listing.
- Sellers who conceal a sale lose their account.

Software reduces leakage. It cannot remove it.

## 2. Featured listings

- Only published listings can be featured. The label "Featured" is always visible.
- Being featured changes position, never verification status.
- Suggested launch offer: UGX 150,000 for 30 days [A6], with a small number of slots so prominence keeps its value.
- Activation needs a confirmed payment, or a waiver with a recorded reason.
- Each seller receives views and enquiries for the promoted period.
- Payments are confirmed manually first [C10]. Mobile money follows once volume justifies the integration [L11].

## 3. Later options

Consider these only after the two main streams work: seller subscriptions, photography packages, inspection coordination, property marketing. **Do not sell a verification result.** A fee may cover the cost of performing a check, whatever its outcome.

## 4. Twelve-month model

| Input [A] | Low | Base | High |
|---|---|---|---|
| Enquiries in the year | 600 | 1,500 | 3,600 |
| Enquiry to viewing | 8% | 12% | 15% |
| Viewing to completed sale | 3% | 5% | 7% |
| Completed sales | 1.44 | 9.0 | 37.8 |
| Share of sales where commission is collected | 40% | 60% | 70% |
| Average sale price (UGX) | 250m | 350m | 450m |
| Average commission rate | 2.5% | 3% | 3% |
| **Commission collected (UGX)** | **3.6m** | **56.7m** | **357.2m** |
| Featured listings per month × price | 2 × 100k | 8 × 150k | 20 × 200k |
| **Featured revenue (UGX)** | **2.4m** | **14.4m** | **48.0m** |
| **Total revenue (UGX)** | **6.0m** | **71.1m** | **405.2m** |
| Operating cash cost (UGX) | 36.0m | 54.0m | 96.0m |
| **Result (UGX)** | **-30.0m** | **+17.1m** | **+309.2m** |

Base-case monthly cost of UGX 4.5m [A]: marketing 1.5m, field checks and transport 1.0m, photography 0.8m, accounting and legal 0.7m, hosting and tools 0.5m. It excludes founder pay, development labour, one-off legal set-up and tax.

**Break-even.** At UGX 4.5m a month and UGX 10.5m per collected commission, KWELI needs about 5.1 collected commissions a year with no featured revenue, or 3.8 with base-case featured revenue.

**What moves the result most.** If base-case collection falls from 60% to 30%, commission halves to UGX 28.4m and the year ends at about -11.3m. Collection discipline matters as much as traffic.

## 5. Tax points to confirm [L6]

- The VAT registration threshold rose from UGX 150m to UGX 300m from 1 July 2026 according to [EY](https://www.ey.com/en_gl/technical/tax-alerts/uganda-issues-tax-amendment-acts-for-2026). [Another source](https://www.vatupdate.com/2026/06/23/uganda-raises-vat-registration-threshold-to-ugx-250-million/) reports 250m. The high case would cross either.
- Penalties apply for failing to issue e-invoices where required. Ask when EFRIS applies to KWELI.
- URA lists a 6% withholding on professional and management fees but [does not clearly say](https://ura.go.ug/en/real-estate-agents-ac/) whether commissions are covered.

The system stores tax rate and amount per invoice and assumes neither.
