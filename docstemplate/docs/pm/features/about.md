# Features design language

Product managers use feature descriptions to explain what a customer can do and
competitive comparisons to see which products offer that capability. Keep the
material for each feature area in a lowercase directory such as `example-feature/`.

## Features

Write `features.md` for the person deciding whether the product meets their
team's needs. Use `product-focus.md` to understand the people and trade-offs,
and `competitive.md` to understand what the market offers. Use that research
to explain what a person can accomplish and why it matters. Keep interviews,
competitor counts, scoring calculations, and evidence links in the source
documents so each feature stands on its own.

Describe one observable capability at a time. Give it a short user story with
a recognizable person, a situation they face, and an outcome they care about.
Use everyday words. Include technical names when readers need them to
recognize a tool or make a choice. Group related capabilities under a short
category name.

For example, under **Search**, “Find items by name” and “Find items by
description” belong on separate rows. A customer who remembers a phrase from
an item's description can use the second capability even if they forget its name.

When the product adopts a feature, link to the requirement that defines its
behavior and acceptance criteria using the project's requirements conventions.

### File and identifier conventions

Each feature area has one catalog at `<feature-area>/features.md`. Give the
file an H1 that names the area, followed by a one-sentence scope. Use H2
headings for categories and a title-only H3 for each capability. Use sentence
case for the title, with a verb that describes what the user can do.

Use the ID pattern `<feature-area>-<category>[-<subcategory>...]-<number>`.
The prefix comes from the lowercase area directory. Use hyphens between
words, with each word starting with a letter and containing only lowercase
letters or digits. Order categories from broad to specific. Number features
from `001` within each complete category path using three digits.

For example, `catalog-search/features.md` can define
`catalog-search-query-001` and `catalog-search-query-002` for two ways to
search. Each ID identifies one capability across the feature catalog. Keep
it when editing the title, changing priority, or reordering the document.
Assign the next unused number to a distinct capability. Retired IDs stay
reserved. Cite a feature by its full ID and a link to its definition.

### Feature block

Place the full ID in one standalone **bold blue** span (`#2563EB`) immediately
below the H3 and before the first H4. The span text identifies the feature.
Readers and tools can use the same ID in plain text. Examples in code fences
and IDs in links or tables are references, not block declarations.

Keep the following H4 fields together and in this order:

| Field | Use |
| --- | --- |
| Definition | Required. Identify the user or trigger, the capability, and its observable outcome. |
| User story | Required. Show a person's goal and the benefit in a concrete situation. Write one or two sentences in their voice. Use an illustrative scenario unless the words are a verified customer quote. |
| Examples | Optional. Show a concrete situation when it clarifies what qualifies. |
| Priority | Required. Give the final priority or `Undecided` and the product reason in plain language. Identify a deferred feature or proposed priority explicitly. |
| Requirements | Include when engineering defines the contract. Link the applicable requirement IDs to their definitions. |

This example shows the Markdown authors write in `catalog-search/features.md`:

```markdown
## Queries

### Find an item by name

<span style="color: #2563EB; font-weight: bold;">catalog-search-query-001</span>

#### Definition

A customer can enter an item's name to find it in the catalog.

#### User story

I need a second desk lamp for our office. I know its name from my last order,
so I can find the same model without browsing every lamp in the catalog.

#### Priority

Must-have. Returning customers need a quick way to reorder a familiar item.
```

### Product priority

At launch, a product manager (PM) can prioritize a feature using competitor
coverage and product strategy alone. Record the market signal, calculated
score, and final product decision together in `product-focus.md` so a reader
can trace the decision.

| Input | How to use it |
| --- | --- |
| Market baseline | Take the signal from [Competitors](#competitors). A Differentiator candidate starts at 1, a Should-have candidate at 2, and a Must-have candidate at 3. Unconfirmed leaves the baseline blank. |
| Strategic fit | Assign −2 to +2 points. The default is 0. For an adjustment, name the product criterion and explain why the feature advances or conflicts with it. |
| Weighted evidence | Each product defines its evidence sources, scoring rules, and weights. Apply the same rule and weight across the features being compared. Leave unassessed inputs blank. An explicit 0 records an assessment with no adjustment. |
| PM decision | Use `Auto` by default. Use `Require` for a final priority of Must-have or `Exclude` for a final decision of Excluded. Record the reason for either override. |

For a feature with a market baseline, calculate:

```text
score = market baseline + strategic fit + sum(evidence points × source weight)
```

An empty evidence sum contributes zero. Use the unrounded score to assign the
calculated tier and to rank features within a tier.

| Score | Calculated tier |
| --- | --- |
| Below 1.5 | Differentiator |
| At least 1.5 and below 2.5 | Should-have |
| At least 2.5 | Must-have |

`Auto` takes the calculated tier. Without a market baseline, leave the score
and calculated tier blank. The PM can still require or exclude the feature.
An override determines the final priority and preserves the underlying evidence.

| Example feature | Baseline | Adjustment and reason | Score | PM decision | Final priority |
| --- | ---: | --- | ---: | --- | --- |
| Offline search | 1 | +2 strategic fit. The launch workflow requires use without connectivity. | 3 | Auto | Must-have |
| Built-in reporting | 3 | −1 strategic fit. The target team uses a separate reporting service. | 2 | Auto | Should-have |
| Integration with a legacy service | 3 | 0 | 3 | Exclude. The product serves customers who use a different service. | Excluded |

### Product focus interview

Use the PM interview to set the **Strategic fit** adjustment. Begin with five
broad questions, adapt the wording to the feature area, and collect the answers
before proposing weights.

1. Who needs the product first, and what outcome would make it worth adopting?
2. Which workflows and integrations matter at launch, and which can wait?
3. What must the product fit into, and what should it own or leave to other tools?
4. When priorities compete, which trade-offs matter most to this audience?
5. What must the product always deliver, and what would you explicitly exclude?

After the answers, restate the focus in the PM's terms. Translate it into a
short list of criteria and show which features move. For example, if working
offline is essential to the launch workflow, propose +2 for features that
enable that workflow. Use one net adjustment per feature within −2 to +2.
Several answers about the same need count as one reason.

Show the market baseline, proposed adjustment, resulting priority, and reason
together. Ask focused follow-ups where answers conflict or leave a decision
open. Record the confirmed criteria in the feature area's product notes.
Use an explicit PM decision for a hard requirement or exclusion. A PM answer
informs strategy; customer interviews supply the separate Kano evidence.

### Customer evidence with Kano

Record `Unassessed` until customers answer both questions about the same
capability. For offline search, ask “How would you feel if you could search
offline?” and “How would you feel if you could only search while connected?”
Offer the same responses to each question: like it, expect it, feel neutral,
can live with it, or dislike it.

Use the [Kano evaluation table](https://mhealth.jmir.org/2022/1/e26563/) to
classify each pair of answers. Record the customer segment, respondent count,
and distribution across Must-be, Performance, Attractive, Indifferent, Reverse,
and Questionable. Keep the distribution so a divided response remains visible.

A product that uses Kano results for scoring defines how responses from its
target segment translate into evidence points. For example, a product might
award +1 point when a majority of that segment classifies a feature as Must-be.
With a source weight of 0.5, that finding adds 0.5 to the score. A feature at
2 reaches 2.5 and becomes a Must-have under `Auto`. The rule and weight in
this example are product choices.

## Competitors

Keep the two comparison files together in the feature area's directory.

| File | Purpose |
| --- | --- |
| `competitive.md` | State the review date and scope, identify the competitors and why each belongs, summarize the shared entry baseline, and list the sources behind the scores. Link to the workbook. |
| `competitive.xlsx` | Score each feature in the **Feature matrix** sheet and record the basis for each score in the **Evidence** sheet. |

### Feature matrix

Use one row per capability. Start with **Category** and **Feature**, then give
each competing product one column and one vote. Count optional configurations
when they meet the stated behavior. Define any distinction that affects a
score. For example, a demonstration that finds a word in an item's name earns
credit for name search. To verify description search, use a word that appears
only in the description.
Exclude the product under consideration from the competitor count.

Enter numeric **1** for verified support and **0** for no credit. End each row
with three formula columns. **Support** sums the competitor scores. **Share**
divides Support by the number of competitors. **Market signal** applies these
bands to the unrounded share.

| Share | Market signal | Meaning |
| --- | --- | --- |
| 100% | Must-have candidate | Every reviewed competitor offers the feature. These rows form the proposed entry baseline. |
| More than 50% and less than 100% | Should-have candidate | A majority offers the feature. |
| More than 0% and at most 50% | Differentiator candidate | Some competitors offer the feature. |
| 0% | Unconfirmed | No reviewed competitor earns credit. |

Keep the matrix filterable by category and market signal. A blank score leaves
the row incomplete. Resolve it before using the result.

### Evidence

Match each evidence cell to the same category, feature, and competitor as its
score. Number the primary sources under each competitor in `competitive.md`.
Identify the product version or edition reviewed when it affects the score.
Link to the specific evidence, such as a product manual or a source revision.

| Score | Evidence cell | Interpretation |
| --- | --- | --- |
| 1 | Competitor name and source number | The cited documentation or code establishes the behavior in the reviewed configuration. |
| 0 | Scope | The reviewed product or deployment excludes the behavior. |
| 0 | Open | Available evidence leaves support unresolved. |

An **Open** cell can lower a feature's share. Recheck those cells before using
the baseline for a product decision. Use [customer evidence with Kano](#customer-evidence-with-kano)
to investigate how the capability affects customer satisfaction.

### Competitive pricing

Use one **Pricing** row per offer, edition, and billing model. A vendor can
have several pricing rows while retaining one vote in a feature comparison.
Group direct competitors by what the customer buys. Label adjacent services
separately so their prices do not set the baseline for a different purchase.

| Field | What to record |
| --- | --- |
| Offer and scope | Vendor, plan, deployment, and who supplies the infrastructure or other inputs. |
| Base price | Numeric list price, currency, billing period, commitment, and billing unit such as organization, seat, or site. |
| Allowance and eligibility | Included usage and its unit, tier limits, and purchase conditions such as minimum seats or annual payment. |
| Variable charges | Overage rate and unit, resource size, and region where applicable. Distinguish prepaid effective rates from overage rates. |
| Other costs | Customer-paid infrastructure, storage, support, or other material exclusions. Identify which are included and which need an estimate. |
| Evidence | Primary pricing URL, date checked, and any qualification. Use an explicit status for quote-only or unverified amounts. Enter zero only for a documented zero charge. |

For a cost comparison, define one illustrative workload with explicit units.
Check each plan's eligibility. Calculate the recurring fee and billable usage
above the allowance. Show any annual commitment alongside its monthly
equivalent. Keep the source currency unless the report identifies an exchange
rate and date. Label each result as a vendor subtotal or full cost according
to the costs actually included. Leave unknown amounts open.

Keep pricing findings distinct from capability scores and PM priorities.
Documented pricing establishes what a vendor offers. Customer research
establishes what buyers will pay for the product under consideration.
