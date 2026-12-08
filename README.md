# Multi-Portal Java C2C Lead Finder

## Run in Windows / VS Code

```cmd
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Supported public-index search targets

- LinkedIn public posts and job pages
- Indeed
- Dice
- ZipRecruiter
- Glassdoor
- Monster
- CareerBuilder
- SimplyHired
- Wellfound
- Greenhouse, Lever and Ashby company job boards

Searches require the phrase `Java Developer` plus at least one entered keyword (defaults: C2C, Corp to Corp, Bench Sales, W2, Hotlist). Results are deduplicated and can be filtered/exported.

## Data-source limitations

This version queries a public search-engine RSS index with domain-specific searches. It does not connect directly to private feeds, bypass login, automate accounts, or circumvent access controls. Index coverage and freshness vary by portal. The search engine's past-day filter is approximate; check each original listing's timestamp before treating it as a strict 24-hour match. It may not return results from portals that block indexing.

LinkedIn's job APIs are partner-restricted; Indeed's public developer offering does not provide a general-purpose read API for all listings. Direct integrations require approved access or a third-party licensed job-data provider.

## Files

- `app.py`: Streamlit dashboard
- `lead_sources.py`: multi-portal public-index search
- `main.py`: CLI from earlier version (not used by dashboard)
- `requirements.txt`: dependencies
