# Chat transcript

Authenticated client `acme`. POST `/chat` with local fixtures and a temporary session database.

## User

Cost per conversion on the Search campaigns rose sharply last week. What happened, and what should we tell the client?

## Assistant

## Executive summary

Search CPA increased from **12.94** to **17.79**.

Relative CPA change: **37.42%**.

| Metric | Relative change |
|---|---:|
| Advertising spend | 8.64% |
| Clicks | -7.09% |
| Conversions | -20.94% |
| Cost per click | 16.93% |
| Conversion rate | -14.91% |

Values are rounded for display. Effects reconcile before rounding. Campaign, device and keyword breakdowns overlap and must not be added together.

## Campaign drivers

| Group | CPA contribution | Share |
|---|---:|---:|
| Search - Generic | 2.40 | 49.62% |
| Search - Brand | 2.36 | 48.73% |
| Search - Competitor | 0.08 | 1.65% |

- Total CPA change: 4.84
- Spending effect: 1.12
- Conversion effect: 3.73
- Unexplained remainder: 0.00

## Device drivers

| Group | CPA contribution | Share |
|---|---:|---:|
| MOBILE | 2.55 | 52.72% |
| DESKTOP | 2.29 | 47.28% |

- Total CPA change: 4.84
- Spending effect: 1.12
- Conversion effect: 3.73
- Unexplained remainder: 0.00

## Conversion cross-check

Search Ads vs GA4 google / cpc. Organic traffic is excluded. Google CPC can include other campaigns. Key events and Ads conversions can differ in attribution and counting.

- Previous Ads minus GA4: 433.04 - 408.80 = 24.24
- Current Ads minus GA4: 342.34 - 332.33 = 10.01
A discrepancy alone cannot establish a tracking fault.

## Search performance comparison

**Previous period:** 2026-11-23 to 2026-11-29

**Current period:** 2026-11-30 to 2026-12-06

| Metric | Previous | Current | Change |
|---|---:|---:|---:|
| Spend | 5,604.82 | 6,088.99 | 8.64% |
| Impressions | 98,912.00 | 100,420.00 | 1.52% |
| Clicks | 6,442.00 | 5,985.00 | -7.09% |
| Conversions | 433.04 | 342.34 | -20.94% |
| CPA | 12.94 | 17.79 | 37.42% |
| CPC | 0.87 | 1.02 | 16.93% |
| CTR | 6.51% | 5.96% | -8.49% |
| Conversion rate | 6.72% | 5.72% | -14.91% |
| ROAS | 6.36 | 4.61 | -27.49% |


## Top 5 keyword groups

**Previous period:** 2026-11-23 to 2026-11-29

**Current period:** 2026-11-30 to 2026-12-06

| Keyword | Campaign | Device | Previous CPA | Current CPA | Contribution |
|---|---|---|---:|---:|---:|
| acme outdoor | Search - Brand | DESKTOP | 3.79 | 4.18 | 1.06 |
| acme outdoor | Search - Brand | MOBILE | 4.42 | 4.89 | 0.72 |
| trail running shoes | Search - Generic | MOBILE | 43.48 | 71.82 | 0.57 |
| trail running shoes | Search - Generic | DESKTOP | 31.88 | 46.04 | 0.42 |
| buy running shoes online | Search - Generic | MOBILE | 38.09 | 63.16 | 0.35 |

- Total keyword CPA change: 4.84
- Top keyword groups' contribution: 3.12
- Remaining keyword groups' contribution: 1.73
- Unexplained remainder: 0.00
- Keyword coverage matches Search totals.

Keyword contributions are mathematical effects, not proof of business causation.

## GA4: google / cpc

**Previous period:** 2026-11-23 to 2026-11-29

**Current period:** 2026-11-30 to 2026-12-06

| Metric | Previous | Current | Change |
|---|---:|---:|---:|
| Sessions | 7,389.00 | 7,156.00 | -3.15% |
| Engaged sessions | 4,603.00 | 4,458.00 | -3.15% |
| Engagement rate | 62.30% | 62.30% | 0.00% |
| Key event conversions | 408.80 | 332.33 | -18.71% |
| Key events per 100 sessions | 5.53% | 4.64% | -16.06% |
| Revenue | 34,126.88 | 27,458.71 | -19.54% |
| Revenue per session | 4.62 | 3.84 | -16.92% |

- GA4 and Ads measure conversions differently.
- Google CPC traffic is not necessarily Search-only.
- Key event conversions per session are not necessarily the percentage of sessions that converted.
- Observed performance differences do not establish causation.

## Configuration change assessment

| Recorded change | Event ID | Causal impact |
|---|---|---|
| AD_COPY | acme-chg-0009 | Cannot be determined |
| BIDDING_STRATEGY | acme-chg-0010 | Cannot be determined |
| DAILY_BUDGET | acme-chg-0011 | Cannot be determined |
| KEYWORD_ADDED | acme-chg-0012 | Cannot be determined |

The configuration changes are confirmed by the recorded events.

Their individual causal impact on CPA cannot be established from change history and aggregate performance data alone.

Additional evidence required:

- Compare affected campaigns with unaffected controls and check overlapping edits.
- Conversion-level tracking records and counting configuration audits.
- Landing page experiments or granular attribution evidence.

## Mathematical hypothesis assessment

| Hypothesis | Classification | Evidence |
|---|---|---|
| Spending changes increased CPA | Supported | Spending effect: 1.12 |
| Conversion changes increased CPA | Supported | Conversion effect: 3.73 |

These classifications describe mathematical effects, not independently established business causes.

## Recommended next actions

- Prioritize investigation of Search - Generic, which has the largest positive contribution in this breakdown.
- Prioritize investigation of MOBILE, which has the largest positive contribution in this breakdown.
- Review the highest-contributing keyword groups, their search terms, bidding settings and conversion performance.

---

### Verified CPA contribution breakdown

| Group | Previous CPA | Current CPA | Spend effect | Conversion effect | Contribution | Share |
|---|---:|---:|---:|---:|---:|---:|
| Search - Generic | 36.23 | 54.44 | 1.69 | 0.71 | 2.40 | 49.62% |
| Search - Brand | 4.81 | 5.11 | -0.64 | 3.00 | 2.36 | 48.73% |
| Search - Competitor | 70.48 | 76.55 | 0.06 | 0.02 | 0.08 | 1.65% |

- Total CPA change: 4.84
- Explained change: 4.84
- Unexplained remainder: 0.00
- Mathematical reconciliation: PASSED

These are mathematical contributions, not proof of business causation.

### Verified CPA contribution breakdown

| Group | Previous CPA | Current CPA | Spend effect | Conversion effect | Contribution | Share |
|---|---:|---:|---:|---:|---:|---:|
| MOBILE | 14.20 | 20.42 | 0.83 | 1.72 | 2.55 | 52.72% |
| DESKTOP | 11.91 | 15.64 | 0.28 | 2.01 | 2.29 | 47.28% |

- Total CPA change: 4.84
- Explained change: 4.84
- Unexplained remainder: 0.00
- Mathematical reconciliation: PASSED

These are mathematical contributions, not proof of business causation.

### Recorded configuration changes

| Event ID | Timestamp UTC | Resource | Change | Previous value | New value |
|---|---|---|---|---|---|
| acme-chg-0009 | 2026-11-25T11:02:00Z | Brand RSA #3 | AD_COPY | Headline 2: 'Gear for the Trail' | Headline 2: 'Black Friday Gear Deals' |
| acme-chg-0010 | 2026-12-01T14:05:00Z | Search - Generic | BIDDING_STRATEGY | TARGET_CPA (target 30.00) | MAXIMIZE_CLICKS |
| acme-chg-0011 | 2026-12-02T09:30:00Z | Search - Brand | DAILY_BUDGET | 300.00 | 220.00 |
| acme-chg-0012 | 2026-12-04T10:15:00Z | Search - Generic | KEYWORD_ADDED |  | free (BROAD, negative) |

These events confirm that settings changed. Their individual causal impact cannot be established from change history alone.


---

### Executed analysis and source evidence

#### Evidence 1

- **Tool:** `compare_ads`
- **Source:** `ads_campaign_daily.json`
- **Executed parameters:**

```json
{
  "old_start": "2026-11-23",
  "old_end": "2026-11-29",
  "new_start": "2026-11-30",
  "new_end": "2026-12-06"
}
```

**Applied filters:**

```json
{
  "campaign_type": "SEARCH"
}
```

**Reproduce with the authenticated client and parameters above:**

~~~python
from app.agent.tools import build_tools
next(t for t in build_tools(client) if t.name == 'compare_ads').invoke({'old_start': '2026-11-23', 'old_end': '2026-11-29', 'new_start': '2026-11-30', 'new_end': '2026-12-06'})
~~~

**Calculation formulas:**

- `cpa` = `sum(cost) / sum(conversions)`
- `cpc` = `sum(cost) / sum(clicks)`
- `ctr_percent` = `100 * clicks / impressions`
- `conversion_rate_percent` = `100 * conversions / clicks`
- `percentage_change` = `100 * (new - old) / old`


**Exact source IDs (84):**

acme-adscamp-000337, acme-adscamp-000338, acme-adscamp-000339, acme-adscamp-000340, acme-adscamp-000341, acme-adscamp-000342, acme-adscamp-000345, acme-adscamp-000346, acme-adscamp-000347, acme-adscamp-000348, acme-adscamp-000349, acme-adscamp-000350, acme-adscamp-000353, acme-adscamp-000354, acme-adscamp-000355, acme-adscamp-000356, acme-adscamp-000357, acme-adscamp-000358, acme-adscamp-000361, acme-adscamp-000362, acme-adscamp-000363, acme-adscamp-000364, acme-adscamp-000365, acme-adscamp-000366, acme-adscamp-000369, acme-adscamp-000370, acme-adscamp-000371, acme-adscamp-000372, acme-adscamp-000373, acme-adscamp-000374, acme-adscamp-000377, acme-adscamp-000378, acme-adscamp-000379, acme-adscamp-000380, acme-adscamp-000381, acme-adscamp-000382, acme-adscamp-000385, acme-adscamp-000386, acme-adscamp-000387, acme-adscamp-000388, acme-adscamp-000389, acme-adscamp-000390, acme-adscamp-000393, acme-adscamp-000394, acme-adscamp-000395, acme-adscamp-000396, acme-adscamp-000397, acme-adscamp-000398, acme-adscamp-000401, acme-adscamp-000402, acme-adscamp-000403, acme-adscamp-000404, acme-adscamp-000405, acme-adscamp-000406, acme-adscamp-000409, acme-adscamp-000410, acme-adscamp-000411, acme-adscamp-000412, acme-adscamp-000413, acme-adscamp-000414, acme-adscamp-000417, acme-adscamp-000418, acme-adscamp-000419, acme-adscamp-000420, acme-adscamp-000421, acme-adscamp-000422, acme-adscamp-000425, acme-adscamp-000426, acme-adscamp-000427, acme-adscamp-000428, acme-adscamp-000429, acme-adscamp-000430, acme-adscamp-000433, acme-adscamp-000434, acme-adscamp-000435, acme-adscamp-000436, acme-adscamp-000437, acme-adscamp-000438, acme-adscamp-000441, acme-adscamp-000442, acme-adscamp-000443, acme-adscamp-000444, acme-adscamp-000445, acme-adscamp-000446

#### Evidence 2

- **Tool:** `contributions`
- **Source:** `ads_campaign_daily.json`
- **Executed parameters:**

```json
{
  "old_start": "2026-11-23",
  "old_end": "2026-11-29",
  "new_start": "2026-11-30",
  "new_end": "2026-12-06",
  "group_by": "campaign_name"
}
```

**Applied filters:**

```json
{
  "campaign_type": "SEARCH"
}
```

**Reproduce with the authenticated client and parameters above:**

~~~python
from app.agent.tools import build_tools
next(t for t in build_tools(client) if t.name == 'contributions').invoke({'old_start': '2026-11-23', 'old_end': '2026-11-29', 'new_start': '2026-11-30', 'new_end': '2026-12-06', 'group_by': 'campaign_name'})
~~~

**Calculation formulas:**

- `cpa` = `sum(cost) / sum(conversions)`
- `percentage_change` = `100 * (new - old) / old`
- `absolute_change` = `new - old`
- `spend_effect` = `(new_group_spend - old_group_spend) / old_total_conversions`
- `conversion_effect` = `-new_total_spend * (new_group_conversions - old_group_conversions) / (old_total_conversions * new_total_conversions)`
- `contribution` = `spend_effect + conversion_effect`
- `contribution_share_percent` = `100 * contribution / total_change`
- `unexplained_remainder` = `total_change - sum(group_contributions)`


**Group: Search - Generic**

**Previous period IDs:**

acme-adscamp-000339, acme-adscamp-000340, acme-adscamp-000347, acme-adscamp-000348, acme-adscamp-000355, acme-adscamp-000356, acme-adscamp-000363, acme-adscamp-000364, acme-adscamp-000371, acme-adscamp-000372, acme-adscamp-000379, acme-adscamp-000380, acme-adscamp-000387, acme-adscamp-000388

**Current period IDs:**

acme-adscamp-000395, acme-adscamp-000396, acme-adscamp-000403, acme-adscamp-000404, acme-adscamp-000411, acme-adscamp-000412, acme-adscamp-000419, acme-adscamp-000420, acme-adscamp-000427, acme-adscamp-000428, acme-adscamp-000435, acme-adscamp-000436, acme-adscamp-000443, acme-adscamp-000444

**Group: Search - Brand**

**Previous period IDs:**

acme-adscamp-000337, acme-adscamp-000338, acme-adscamp-000345, acme-adscamp-000346, acme-adscamp-000353, acme-adscamp-000354, acme-adscamp-000361, acme-adscamp-000362, acme-adscamp-000369, acme-adscamp-000370, acme-adscamp-000377, acme-adscamp-000378, acme-adscamp-000385, acme-adscamp-000386

**Current period IDs:**

acme-adscamp-000393, acme-adscamp-000394, acme-adscamp-000401, acme-adscamp-000402, acme-adscamp-000409, acme-adscamp-000410, acme-adscamp-000417, acme-adscamp-000418, acme-adscamp-000425, acme-adscamp-000426, acme-adscamp-000433, acme-adscamp-000434, acme-adscamp-000441, acme-adscamp-000442

**Group: Search - Competitor**

**Previous period IDs:**

acme-adscamp-000341, acme-adscamp-000342, acme-adscamp-000349, acme-adscamp-000350, acme-adscamp-000357, acme-adscamp-000358, acme-adscamp-000365, acme-adscamp-000366, acme-adscamp-000373, acme-adscamp-000374, acme-adscamp-000381, acme-adscamp-000382, acme-adscamp-000389, acme-adscamp-000390

**Current period IDs:**

acme-adscamp-000397, acme-adscamp-000398, acme-adscamp-000405, acme-adscamp-000406, acme-adscamp-000413, acme-adscamp-000414, acme-adscamp-000421, acme-adscamp-000422, acme-adscamp-000429, acme-adscamp-000430, acme-adscamp-000437, acme-adscamp-000438, acme-adscamp-000445, acme-adscamp-000446

**Exact source IDs (84):**

Same combined source IDs as Evidence 1.

#### Evidence 3

- **Tool:** `contributions`
- **Source:** `ads_campaign_daily.json`
- **Executed parameters:**

```json
{
  "old_start": "2026-11-23",
  "old_end": "2026-11-29",
  "new_start": "2026-11-30",
  "new_end": "2026-12-06",
  "group_by": "device"
}
```

**Applied filters:**

```json
{
  "campaign_type": "SEARCH"
}
```

**Reproduce with the authenticated client and parameters above:**

~~~python
from app.agent.tools import build_tools
next(t for t in build_tools(client) if t.name == 'contributions').invoke({'old_start': '2026-11-23', 'old_end': '2026-11-29', 'new_start': '2026-11-30', 'new_end': '2026-12-06', 'group_by': 'device'})
~~~

**Calculation formulas:**

- `cpa` = `sum(cost) / sum(conversions)`
- `percentage_change` = `100 * (new - old) / old`
- `absolute_change` = `new - old`
- `spend_effect` = `(new_group_spend - old_group_spend) / old_total_conversions`
- `conversion_effect` = `-new_total_spend * (new_group_conversions - old_group_conversions) / (old_total_conversions * new_total_conversions)`
- `contribution` = `spend_effect + conversion_effect`
- `contribution_share_percent` = `100 * contribution / total_change`
- `unexplained_remainder` = `total_change - sum(group_contributions)`


**Group: MOBILE**

**Previous period IDs:**

acme-adscamp-000337, acme-adscamp-000339, acme-adscamp-000341, acme-adscamp-000345, acme-adscamp-000347, acme-adscamp-000349, acme-adscamp-000353, acme-adscamp-000355, acme-adscamp-000357, acme-adscamp-000361, acme-adscamp-000363, acme-adscamp-000365, acme-adscamp-000369, acme-adscamp-000371, acme-adscamp-000373, acme-adscamp-000377, acme-adscamp-000379, acme-adscamp-000381, acme-adscamp-000385, acme-adscamp-000387, acme-adscamp-000389

**Current period IDs:**

acme-adscamp-000393, acme-adscamp-000395, acme-adscamp-000397, acme-adscamp-000401, acme-adscamp-000403, acme-adscamp-000405, acme-adscamp-000409, acme-adscamp-000411, acme-adscamp-000413, acme-adscamp-000417, acme-adscamp-000419, acme-adscamp-000421, acme-adscamp-000425, acme-adscamp-000427, acme-adscamp-000429, acme-adscamp-000433, acme-adscamp-000435, acme-adscamp-000437, acme-adscamp-000441, acme-adscamp-000443, acme-adscamp-000445

**Group: DESKTOP**

**Previous period IDs:**

acme-adscamp-000338, acme-adscamp-000340, acme-adscamp-000342, acme-adscamp-000346, acme-adscamp-000348, acme-adscamp-000350, acme-adscamp-000354, acme-adscamp-000356, acme-adscamp-000358, acme-adscamp-000362, acme-adscamp-000364, acme-adscamp-000366, acme-adscamp-000370, acme-adscamp-000372, acme-adscamp-000374, acme-adscamp-000378, acme-adscamp-000380, acme-adscamp-000382, acme-adscamp-000386, acme-adscamp-000388, acme-adscamp-000390

**Current period IDs:**

acme-adscamp-000394, acme-adscamp-000396, acme-adscamp-000398, acme-adscamp-000402, acme-adscamp-000404, acme-adscamp-000406, acme-adscamp-000410, acme-adscamp-000412, acme-adscamp-000414, acme-adscamp-000418, acme-adscamp-000420, acme-adscamp-000422, acme-adscamp-000426, acme-adscamp-000428, acme-adscamp-000430, acme-adscamp-000434, acme-adscamp-000436, acme-adscamp-000438, acme-adscamp-000442, acme-adscamp-000444, acme-adscamp-000446

**Exact source IDs (84):**

Same combined source IDs as Evidence 1.

#### Evidence 4

- **Tool:** `keyword_analysis`
- **Source:** `ads_keyword_daily.json`
- **Executed parameters:**

```json
{
  "old_start": "2026-11-23",
  "old_end": "2026-11-29",
  "new_start": "2026-11-30",
  "new_end": "2026-12-06",
  "top_n": 5
}
```

**Reproduce with the authenticated client and parameters above:**

~~~python
from app.agent.tools import build_tools
next(t for t in build_tools(client) if t.name == 'keyword_analysis').invoke({'old_start': '2026-11-23', 'old_end': '2026-11-29', 'new_start': '2026-11-30', 'new_end': '2026-12-06', 'top_n': 5})
~~~

**Calculation formulas:**

- `cpa` = `spend / conversions`
- `spend_effect` = `(new_group_spend - old_group_spend) / old_total_conversions`
- `conversion_effect` = `-new_total_spend * conversion_change / (old_total_conversions * new_total_conversions)`
- `contribution` = `spend_effect + conversion_effect`

**Additional source:** `ads_campaign_daily.json`

**Exact source IDs (336):**

acme-adscamp-000337, acme-adscamp-000338, acme-adscamp-000339, acme-adscamp-000340, acme-adscamp-000341, acme-adscamp-000342, acme-adscamp-000345, acme-adscamp-000346, acme-adscamp-000347, acme-adscamp-000348, acme-adscamp-000349, acme-adscamp-000350, acme-adscamp-000353, acme-adscamp-000354, acme-adscamp-000355, acme-adscamp-000356, acme-adscamp-000357, acme-adscamp-000358, acme-adscamp-000361, acme-adscamp-000362, acme-adscamp-000363, acme-adscamp-000364, acme-adscamp-000365, acme-adscamp-000366, acme-adscamp-000369, acme-adscamp-000370, acme-adscamp-000371, acme-adscamp-000372, acme-adscamp-000373, acme-adscamp-000374, acme-adscamp-000377, acme-adscamp-000378, acme-adscamp-000379, acme-adscamp-000380, acme-adscamp-000381, acme-adscamp-000382, acme-adscamp-000385, acme-adscamp-000386, acme-adscamp-000387, acme-adscamp-000388, acme-adscamp-000389, acme-adscamp-000390, acme-adscamp-000393, acme-adscamp-000394, acme-adscamp-000395, acme-adscamp-000396, acme-adscamp-000397, acme-adscamp-000398, acme-adscamp-000401, acme-adscamp-000402, acme-adscamp-000403, acme-adscamp-000404, acme-adscamp-000405, acme-adscamp-000406, acme-adscamp-000409, acme-adscamp-000410, acme-adscamp-000411, acme-adscamp-000412, acme-adscamp-000413, acme-adscamp-000414, acme-adscamp-000417, acme-adscamp-000418, acme-adscamp-000419, acme-adscamp-000420, acme-adscamp-000421, acme-adscamp-000422, acme-adscamp-000425, acme-adscamp-000426, acme-adscamp-000427, acme-adscamp-000428, acme-adscamp-000429, acme-adscamp-000430, acme-adscamp-000433, acme-adscamp-000434, acme-adscamp-000435, acme-adscamp-000436, acme-adscamp-000437, acme-adscamp-000438, acme-adscamp-000441, acme-adscamp-000442, acme-adscamp-000443, acme-adscamp-000444, acme-adscamp-000445, acme-adscamp-000446, acme-adskw-000757, acme-adskw-000758, acme-adskw-000759, acme-adskw-000760, acme-adskw-000761, acme-adskw-000762, acme-adskw-000763, acme-adskw-000764, acme-adskw-000765, acme-adskw-000766, acme-adskw-000767, acme-adskw-000768, acme-adskw-000769, acme-adskw-000770, acme-adskw-000771, acme-adskw-000772, acme-adskw-000773, acme-adskw-000774, acme-adskw-000775, acme-adskw-000776, acme-adskw-000777, acme-adskw-000778, acme-adskw-000779, acme-adskw-000780, acme-adskw-000781, acme-adskw-000782, acme-adskw-000783, acme-adskw-000784, acme-adskw-000785, acme-adskw-000786, acme-adskw-000787, acme-adskw-000788, acme-adskw-000789, acme-adskw-000790, acme-adskw-000791, acme-adskw-000792, acme-adskw-000793, acme-adskw-000794, acme-adskw-000795, acme-adskw-000796, acme-adskw-000797, acme-adskw-000798, acme-adskw-000799, acme-adskw-000800, acme-adskw-000801, acme-adskw-000802, acme-adskw-000803, acme-adskw-000804, acme-adskw-000805, acme-adskw-000806, acme-adskw-000807, acme-adskw-000808, acme-adskw-000809, acme-adskw-000810, acme-adskw-000811, acme-adskw-000812, acme-adskw-000813, acme-adskw-000814, acme-adskw-000815, acme-adskw-000816, acme-adskw-000817, acme-adskw-000818, acme-adskw-000819, acme-adskw-000820, acme-adskw-000821, acme-adskw-000822, acme-adskw-000823, acme-adskw-000824, acme-adskw-000825, acme-adskw-000826, acme-adskw-000827, acme-adskw-000828, acme-adskw-000829, acme-adskw-000830, acme-adskw-000831, acme-adskw-000832, acme-adskw-000833, acme-adskw-000834, acme-adskw-000835, acme-adskw-000836, acme-adskw-000837, acme-adskw-000838, acme-adskw-000839, acme-adskw-000840, acme-adskw-000841, acme-adskw-000842, acme-adskw-000843, acme-adskw-000844, acme-adskw-000845, acme-adskw-000846, acme-adskw-000847, acme-adskw-000848, acme-adskw-000849, acme-adskw-000850, acme-adskw-000851, acme-adskw-000852, acme-adskw-000853, acme-adskw-000854, acme-adskw-000855, acme-adskw-000856, acme-adskw-000857, acme-adskw-000858, acme-adskw-000859, acme-adskw-000860, acme-adskw-000861, acme-adskw-000862, acme-adskw-000863, acme-adskw-000864, acme-adskw-000865, acme-adskw-000866, acme-adskw-000867, acme-adskw-000868, acme-adskw-000869, acme-adskw-000870, acme-adskw-000871, acme-adskw-000872, acme-adskw-000873, acme-adskw-000874, acme-adskw-000875, acme-adskw-000876, acme-adskw-000877, acme-adskw-000878, acme-adskw-000879, acme-adskw-000880, acme-adskw-000881, acme-adskw-000882, acme-adskw-000883, acme-adskw-000884, acme-adskw-000885, acme-adskw-000886, acme-adskw-000887, acme-adskw-000888, acme-adskw-000889, acme-adskw-000890, acme-adskw-000891, acme-adskw-000892, acme-adskw-000893, acme-adskw-000894, acme-adskw-000895, acme-adskw-000896, acme-adskw-000897, acme-adskw-000898, acme-adskw-000899, acme-adskw-000900, acme-adskw-000901, acme-adskw-000902, acme-adskw-000903, acme-adskw-000904, acme-adskw-000905, acme-adskw-000906, acme-adskw-000907, acme-adskw-000908, acme-adskw-000909, acme-adskw-000910, acme-adskw-000911, acme-adskw-000912, acme-adskw-000913, acme-adskw-000914, acme-adskw-000915, acme-adskw-000916, acme-adskw-000917, acme-adskw-000918, acme-adskw-000919, acme-adskw-000920, acme-adskw-000921, acme-adskw-000922, acme-adskw-000923, acme-adskw-000924, acme-adskw-000925, acme-adskw-000926, acme-adskw-000927, acme-adskw-000928, acme-adskw-000929, acme-adskw-000930, acme-adskw-000931, acme-adskw-000932, acme-adskw-000933, acme-adskw-000934, acme-adskw-000935, acme-adskw-000936, acme-adskw-000937, acme-adskw-000938, acme-adskw-000939, acme-adskw-000940, acme-adskw-000941, acme-adskw-000942, acme-adskw-000943, acme-adskw-000944, acme-adskw-000945, acme-adskw-000946, acme-adskw-000947, acme-adskw-000948, acme-adskw-000949, acme-adskw-000950, acme-adskw-000951, acme-adskw-000952, acme-adskw-000953, acme-adskw-000954, acme-adskw-000955, acme-adskw-000956, acme-adskw-000957, acme-adskw-000958, acme-adskw-000959, acme-adskw-000960, acme-adskw-000961, acme-adskw-000962, acme-adskw-000963, acme-adskw-000964, acme-adskw-000965, acme-adskw-000966, acme-adskw-000967, acme-adskw-000968, acme-adskw-000969, acme-adskw-000970, acme-adskw-000971, acme-adskw-000972, acme-adskw-000973, acme-adskw-000974, acme-adskw-000975, acme-adskw-000976, acme-adskw-000977, acme-adskw-000978, acme-adskw-000979, acme-adskw-000980, acme-adskw-000981, acme-adskw-000982, acme-adskw-000983, acme-adskw-000984, acme-adskw-000985, acme-adskw-000986, acme-adskw-000987, acme-adskw-000988, acme-adskw-000989, acme-adskw-000990, acme-adskw-000991, acme-adskw-000992, acme-adskw-000993, acme-adskw-000994, acme-adskw-000995, acme-adskw-000996, acme-adskw-000997, acme-adskw-000998, acme-adskw-000999, acme-adskw-001000, acme-adskw-001001, acme-adskw-001002, acme-adskw-001003, acme-adskw-001004, acme-adskw-001005, acme-adskw-001006, acme-adskw-001007, acme-adskw-001008

#### Evidence 5

- **Tool:** `change_history`
- **Source:** `ads_change_history.json`
- **Executed parameters:**

```json
{
  "start_date": "2026-11-23",
  "end_date": "2026-12-06"
}
```

**Reproduce with the authenticated client and parameters above:**

~~~python
from app.agent.tools import build_tools
next(t for t in build_tools(client) if t.name == 'change_history').invoke({'start_date': '2026-11-23', 'end_date': '2026-12-06'})
~~~


**Exact source IDs (4):**

acme-chg-0009, acme-chg-0010, acme-chg-0011, acme-chg-0012

#### Evidence 6

- **Tool:** `compare_website`
- **Source:** `ga4_source_medium.json`
- **Executed parameters:**

```json
{
  "old_start": "2026-11-23",
  "old_end": "2026-11-29",
  "new_start": "2026-11-30",
  "new_end": "2026-12-06",
  "source": "google",
  "medium": "cpc",
  "landing_page": null
}
```

**Applied filters:**

```json
{
  "session_source": "google",
  "session_medium": "cpc",
  "landing_page": null
}
```

**Reproduce with the authenticated client and parameters above:**

~~~python
from app.agent.tools import build_tools
next(t for t in build_tools(client) if t.name == 'compare_website').invoke({'old_start': '2026-11-23', 'old_end': '2026-11-29', 'new_start': '2026-11-30', 'new_end': '2026-12-06', 'source': 'google', 'medium': 'cpc', 'landing_page': None})
~~~

**Calculation formulas:**

- `engagement_rate_percent` = `100 * engaged_sessions / sessions`
- `conversion_rate_percent` = `100 * conversions / sessions`
- `revenue_per_session` = `revenue / sessions`
- `percentage_change` = `100 * (new - old) / old`
- `absolute_change` = `new - old`


**Exact source IDs (14):**

acme-ga4sm-000298, acme-ga4sm-000305, acme-ga4sm-000312, acme-ga4sm-000319, acme-ga4sm-000326, acme-ga4sm-000333, acme-ga4sm-000340, acme-ga4sm-000347, acme-ga4sm-000354, acme-ga4sm-000361, acme-ga4sm-000368, acme-ga4sm-000375, acme-ga4sm-000382, acme-ga4sm-000389

---

### Independent tool verification

| Tool | Verification status |
|---|---|
| compare_ads | PASSED |
| contributions | PASSED |
| contributions | PASSED |
| keyword_analysis | PASSED |
| change_history | PASSED |
| compare_website | PASSED |

- Total checks: 6
- Passed checks: 6
- Failed checks: 0
- Not checked: 0
- Insufficient data: 0

Verification checks structured tool results against the underlying dataset. It does not establish business causation. Insufficient data is not a successful numerical verification.

### Investigation completeness

| Required analysis | Status |
|---|---|
| Overall Search comparison | EXECUTED |
| Campaign contributions | EXECUTED |
| Device contributions | EXECUTED |
| Keyword contribution analysis | EXECUTED |
| Configuration change history | EXECUTED |
| Overall Google CPC traffic | EXECUTED |

Required analyses: 6
Executed analyses: 6
Missing analyses: 0

Execution completeness does not establish numerical accuracy or business causation.
