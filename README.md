# Magnit Retail Store Async Promotions Scraper & Bot 🛒⚡

An enterprise-grade, fully asynchronous data engineering pipeline that interacts with Magnit's production API facade (`stores-facade`/`promotions`). It concurrently processes geo-targeted store IDs across major Russian regions (Moscow & St. Petersburg) and streams real-time promotional inventories into localized CSV reports.

## ⚡ Technical Highlights
- **100% Asynchronous Architecture:** Built on top of `aiohttp` for non-blocking HTTP requests and leverages `aiofiles` combined with `aiocsv` (`AsyncWriter`) to eliminate disk I/O bottlenecks.
- **Regex Temporal Extraction:** Implements optimized regex patterns (`re.compile`) to isolate and extract promotion validity dates from complex unstructured retail description strings.
- **Data Normalization Pipeline:** Automatically sanitizes monetary units (converting micro-units/kopecks to float values) and enforces proper `utf-8-sig` formatting for plug-and-play Excel sorting.

## 🛠️ Tech Stack
- **Asynchronous Stack:** aiohttp (Async Client Sessions), aiofiles, aiocsv
- **Data Engineering:** Python 3, Regular Expressions (re), Pathlib Architecture, LXML JSON Maps
