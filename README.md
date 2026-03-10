# 🥑 Avocado Sales Interactive Dashboard

Interactive Dash dashboard built from the HW1 avocado notebook analysis.

## Setup & Run

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

> `pyjanitor` is optional but recommended (matches the original notebook).
> If it's unavailable, the loader falls back to a built-in column-name cleaner.

### 2. Place your data file
Copy `avocado.csv` into this folder (same directory as `app.py`).

Or set an environment variable pointing to the file:
```bash
export AVOCADO_CSV=/path/to/your/avocado.csv   # macOS/Linux
set AVOCADO_CSV=C:\path\to\avocado.csv         # Windows
```

### 3. Run the app
```bash
python app.py
```

Then open **http://127.0.0.1:8050** in your browser.

---

## Pages

| Page | URL | Content |
|---|---|---|
| Overview | `/` | KPI cards + Q10 Big-Picture 2×2 panel + year-range filter |
| Pricing | `/pricing` | Q2 price distribution, Q3 type comparison, Q5 seasonal pattern |
| Geography | `/geography` | Q6 regional prices, Q9 volume by region & type |
| Trends | `/trends` | Q4 weekly price timeline with smoothing, Deep Dive 2 yearly growth |
| Deep Dives | `/deep-dives` | Deep Dive 1 Super Bowl effect, Q7 scatter, Q8 bag sizes, recommendations |

## File Structure

```
avocado_dashboard/
├── app.py              # Dash entry point + navbar
├── data_loader.py      # All pandas logic (unchanged from notebook)
├── pages/
│   ├── overview.py
│   ├── pricing.py
│   ├── geography.py
│   ├── trends.py
│   └── deep_dives.py
├── requirements.txt
└── README.md
```
