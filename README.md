# Toronto Island Ferry Ticket Analytics

**Author:** Sayan Giri  
**Course:** Data Science Intern  
**Programme:** Unified Mentor

## Project overview
An exploratory analytics project using historical ticket sales and redemption records for Toronto Island ferry services.

## Dataset
Place `Toronto Island Ferry Tickets.csv` in this folder or upload it through the Streamlit sidebar. The source file has 261,538 rows and columns `_id`, `Timestamp`, `Redemption Count`, and `Sales Count`.

## Run locally
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
streamlit run app.py
```

## Files
- `app.py` — Streamlit dashboard
- `analysis_notebook.ipynb` — analysis workflow
- `Research_Paper_Sayan_Giri.docx` — research paper draft
- `Executive_Summary_Sayan_Giri.docx` — stakeholder summary
- `requirements.txt` — dependencies

## Important interpretation notes
- The CSV is historical, not a live feed. The dashboard is interactive but does not receive real-time transactions.
- Sales minus redemptions is a **net activity indicator**, not a verified count of people physically on the island. The records do not contain unique passenger IDs, trip direction, or occupancy data.
- Extreme counts are flagged using the IQR rule for investigation, not automatically deleted.
- Missing 15-minute intervals should be treated as unknown/no recorded event unless the data provider confirms that absence means zero activity.
- The off-season utilization index should be interpreted comparatively and defined transparently in the report; it is not an official City of Toronto metric.
