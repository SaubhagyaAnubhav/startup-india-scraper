# startup-india-scraper

A two-phase Python web scraper built with **Playwright** that extracts structured startup data from the [Startup India Directory](https://www.startupindia.gov.in/content/sih/en/search.html?roles=Startup&page=0) — a JavaScript-heavy, dynamically rendered government portal.

---

## What It Does

The scraper works in two sequential phases:

1. **Listing pages** — navigates through paginated search results, collecting startup cards (name, stage, location, industry, profile URL).
2. **Profile pages** — visits each startup's individual profile page to extract richer detail (description, website, DPIIT recognition, active years, joined date).

The final result is a clean, deduplicated CSV with 14 fields per startup.

---

## Output Sample

| `startup_name` | `industry` | `funding_stage` | `city` | `dpiit_recognized` | `website` |
|---|---|---|---|---|---|
| Agremate Private Limited | Enterprise Software | Validation | Bengaluru Urban | Yes | agremate.com |
| Zayan Energy Private Limited | Green Technology | Ideation | Kannur | Yes | zayanenergy.com |
| Meralwin Pharma Private Limited | Biotechnology | Validation | Chennai | Yes | N/A |

Full schema → [see Fields section](#fields)

---

## Tech Stack

- **Python 3.8+**
- **Playwright** (sync API) — browser automation for JS-rendered pages
- **CSV** (stdlib) — structured output
- **pathlib** (stdlib) — portable config resolution
- **random + time** — rate-limiting with human-like delays

---

## Project Structure

```
startup-india-scraper/
├── main.py               # Entry point — orchestrates scraping and cleaning
├── scraper.py            # Playwright scraping logic (Phase 1 + Phase 2)
├── cleaner.py            # Data normalization and validation pipeline
├── config.json           # CSS selectors, page count, delay settings
├── requirements.txt
├── .gitignore
├── failed_profiles.log   # Auto-generated if any profile pages fail
└── data/
    └── startup_india_data.csv
```

---

## Fields

| Column | Source | Description |
|---|---|---|
| `startup_name` | Profile page | Name of the startup |
| `description` | Profile page | Mission/description (max 150 chars) |
| `industry` | Profile page | Primary industry category |
| `sector` | Profile page | Focus sector within the industry |
| `funding_stage` | Profile page | Ideation / Validation / Early Traction / Scaling |
| `city` | Listing card | Headquarters city |
| `state` | Listing card | Headquarters state |
| `dpiit_recognized` | Profile page | DPIIT badge present (Yes / No) |
| `active_years` | Profile page | Years the startup has been active |
| `joined_date` | Profile page | "Active on Portal Since" date |
| `website` | Profile page | Validated website URL |
| `profile_link` | Listing card | URL to the startup's Startup India profile |
| `source_page` | Runtime | Listing page URL where the card was found |
| `scraped_at` | Runtime | ISO 8601 timestamp of collection |

---

## Setup

```bash
# 1. Clone and enter the directory
git clone https://github.com/your-username/startup-india-scraper.git
cd startup-india-scraper

# 2. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Install the Playwright browser
playwright install chromium
```

---

## Usage

```bash
python main.py
```

Output is saved to `data/startup_india_data.csv`. If any profile pages fail, they are logged to `failed_profiles.log` with timestamps and error details.

### Configuration

Edit `config.json` to change behaviour without touching code:

| Key | Default | Description |
|---|---|---|
| `target_pages` | `5` | Number of listing pages to scrape |
| `delays.min` | `1.5` | Min delay between requests (seconds) |
| `delays.max` | `3.5` | Max delay between requests (seconds) |

---

## How It Handles Failures

| Scenario | Behaviour |
|---|---|
| JS element not found | `try/except Exception` per field — skips silently, keeps `N/A` |
| Listing page load fails | Retries up to **3 times** with exponential backoff (1s → 2s) |
| Profile page crash | Logs URL + error to `failed_profiles.log`, continues to next |
| `active_years` missing | Tries 4 fallback CSS selectors before settling on `N/A` |
| `website` is `None` | `None`-guard on `get_attribute` before assignment |

---

## Data Cleaning

Before writing to CSV, every record goes through `cleaner.py`:

- All `None` / empty fields → `"N/A"`
- Startup names → Title Cased
- City names → trailing commas stripped
- Website URLs → fake entries (`http://na`, emails, company-name URLs) → `"N/A"`, valid ones lowercased
- Descriptions → newlines collapsed, truncated to 150 characters
- `active_years` → `"Years"` / `"Year"` suffix stripped

---

## Ethical Use

- Scrapes **publicly visible data only** — no authentication bypassed
- Enforces **random delays** between every request to avoid server strain
- Uses a **single sequential browser** — no concurrent flooding
- Intended for **research and educational purposes**

---

## License

MIT
