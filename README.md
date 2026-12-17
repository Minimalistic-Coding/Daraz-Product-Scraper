# Daraz E-Commerce Product Scraper (`Selenium`)

An automated Python web scraper built with **Selenium** that extracts structured product data across paginated search results on **Daraz.pk**—handling dynamic JavaScript rendering and lazy-loaded images—and exports clean datasets to **CSV** or **Excel (`.xlsx`)**.

## Business Use Cases
* **Competitor Price Monitoring:** Track live pricing, discounts, and seller positioning across product categories.
* **Market & Demand Research:** Identify top-selling products using unit sales volume and customer ratings.
* **Catalog & Lead Aggregation:** Build clean, ready-to-analyze spreadsheets of regional sellers and product listings.

## Extracted Data Fields
For every product card in the search results, the scraper extracts:
* **Name:** Full product title
* **Price:** Current listed price (PKR)
* **Rating:** Customer star rating out of five
* **Sold:** Total units sold (when displayed by seller)
* **Area:** Seller location / province
* **URL:** Direct link to the product page
* **Img:** Direct URL to the lazy-loaded product image

## Sample Output (`sample data/sample_csv_output.csv`)

| Name | Price | Rating | Sold | Area |
| :--- | :--- | :--- | :--- | :--- |
| Air Pro TWS Earbuds Wireless buds I12 Noise Cancellation woofer Bluetooth headset | Rs. 599 | 4 / 5 | 12.8K sold | Punjab |
| MT EIRPODS Air Pro 3rd Gen TWS (True Wireless Stereo) Bluetooth Earbuds... | Rs. 519 | 4 / 5 | 8.3K sold | Punjab |
| U39 Wireless Earbuds Bluetooth 5.0 TWS Earphones \| Heavy Bass Sound... | Rs. 949 | 5 / 5 | 10 sold | Sindh |
| A9 white Bluetooth Touch Control Display ANC ENC Wireless Earbuds... | Rs. 1,519 | 4 / 5 | 1.7K sold | Sindh |

*(Full product URLs, image links, and additional scraped rows are included in [`sample data/sample_csv_output.csv`](sample_data/sample_csv_output.csv).)*

## Key Features
* **Lazy-Load Resolution:** Scrolls incrementally through the viewport and populate product's image URLs reliably.
* **Resilient Selectors:** Targets `data-qa-locator="product-item"` attributes paired with CSS class fallbacks to adapt to dynamic frontend rendering.
* **Flexible Export Formats:** Generates UTF-8 BOM encoded `.csv` files and `.xlsx` workbooks via `pandas`.
* **Command-Line Interface:** Configure search queries, page counts, headless execution, and output filenames directly from the terminal via `argparse`.
* **Session Persistence & Rate-Limit Mitigation:** Supports an optional `--profile` flag (`--user-data-dir`) to reuse browser cookies across consecutive runs alongside randomized inter-page delays and `navigator.webdriver` masking.


## Setup & Usage

### 1. Clone the repository and install dependencies
```bash
git clone https://github.com/Minimalistic-Coding/Daraz-Product-Scraper.git
cd Daraz-Product-Scraper
pip install -r requirements.txt
```

### 2. Run the scraper
```bash
# Default: scrapes 1 page for "wireless earbuds" and saves to daraz_products.csv
python daraz_scraper.py -q "wireless earbuds"

# Scrape 3 pages in headless mode with persistent session cookies and export to Excel (.xlsx)
python daraz_scraper.py --query "gaming mouse" --pages 3 --format xlsx --name gaming_mice --headless --profile
```

### CLI Options

| Flag | Short | Default | Description |
| :--- | :--- | :--- | :--- |
| `--query` | `-q` | *(Required)* | Product search keyword |
| `--pages` | `-p` | `1` | Number of search result pages to scrape |
| `--format` | `-f` | `csv` | Export file format (`csv` or `xlsx`) |
| `--name` | `-n` | `daraz_products` | Output filename without extension |
| `--headless` | — | `False` | Run Google Chrome in headless mode |
| `--profile` | — | `False` | Persist Chrome session cookies across runs |

## Session Persistence (`--profile`)
When running multiple scrapes back-to-back, pass `--profile` to store session cookies in a local `chrome_profile/` directory next to the script. Reusing a warm browser session helps avoid guest-session throttling on consecutive runs.