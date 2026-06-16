# Citation classifier

Install dependencies:

```bash
pip install -r requirements.txt
```

Edit `articles.txt` so it contains one DOI, OpenAlex Work ID, or title per line.

Run with defaults:

```bash
python get_cites.py
```

Run with explicit options:

```bash
python get_cites.py --articles articles.txt --me "Daniel Clemente-Lopez" --email "your.email@example.com" --xlsx citation_details.xlsx
```

The Excel file contains one summary sheet and one detail sheet per original work.
