# Unilog Intelligence Engine

A minimal, runnable slice of the enrichment pipeline described in the UniHack
brief: classify -> extract attributes -> resolve manufacturer/brand ->
normalise units -> build descriptions -> validate against LOV -> flag for
human review.

A distributor hands us `3/8 CPLG BRS 150#`. This pipeline hands back a
complete, search-ready product record — every field checked against
Unilog's own vocabularies before it ships.

## Run it

```
python3 pipeline.py
```

Reads `sample_input.py` (representative rows matching the brief's 6-column
schema) and `master_data.py` (a small illustrative slice of the manufacturer
list, UOM table, decimal-fraction table, and category LOVs). Writes
`pipeline_output.json` with full per-field confidence and source traces.

Regenerate the MVP screenshots straight from that output:

```
python3 render_screenshots.py
```

Or open `live_demo.html` directly in a browser — no server, no build step —
to run the same logic interactively against any row you type in.

## Files

- `pipeline.py` — the pipeline stages
- `master_data.py` — reference/lookup data (swap for the real Unilog files)
- `sample_input.py` — sample raw catalogue rows
- `render_screenshots.py` — renders the MVP screenshots from real pipeline output
- `live_demo.html` — interactive, in-browser port of the same pipeline logic
- `unihack_prototype_submission.pptx` — the hackathon submission deck

## Note on data

This prototype was built without access to the real `Sample-1000_Items.xlsx`,
`Unicat_Lov`, `UniCat_Manufacturer_and_Brand_List`, or UOM/Decimal-Fraction
files — only the brief's text description. `master_data.py` and
`sample_input.py` are illustrative slices modeled on that description.
Pointing `master_data.py`'s loaders at the real xlsx files (openpyxl/pandas)
is a drop-in swap; the pipeline logic in `pipeline.py` is unchanged.
