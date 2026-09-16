# Telecom West Africa Market — public demo

This folder is a runnable, public reconstruction of the methodology behind
the "Telecom West Africa Market" case study on my portfolio.

**Why a demo instead of the original repo:** the real analysis was built on
proprietary/aggregated operator disclosures across Senegal, Côte d'Ivoire
and Mali that I don't have the right to republish. So this version ships
with a small, clearly-synthetic sample dataset (`data/operator_kpis_sample.csv`)
that mirrors the real schema — month, country, operator, subscriber base,
ARPU, market share — so the full pipeline is inspectable and runnable
end-to-end. The headline figures on the case study page (3 countries, 9
operators, 540 KPI records, $813.6M modeled) come from the original,
larger analysis, not from this sample.

## What it does

1. Loads monthly operator-level KPIs (`market_model.py::load_data`).
2. Models revenue as `subscribers × ARPU`, the same approach used in the
   original analysis, rather than asserting revenue directly (most
   operators don't disclose it at this granularity).
3. Aggregates to country level and exports:
   - `out/revenue_by_country.png` — a real chart rendered from this run
   - `out/chart_data.json` — the same numbers, consumed by the live chart
     embedded in the case study page

## Run it yourself

```bash
pip install -r requirements.txt
python market_model.py
```

## Original approach (full analysis)

- Python + SQL, staged in BigQuery
- scikit-learn for market-dynamics modeling on top of the aggregated KPIs
- Looker views for an explorable operator/country breakdown

See the [case study](../../telecom-west-africa-market.html) for the full
write-up.
