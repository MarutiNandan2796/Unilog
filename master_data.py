"""
Representative reference data, modeled on the structure described in the
Unilog solution guide (UniCat_Manufacturer_and_Brand_List, Unilog_Master_UOM
Standards, Decimal_Fraction, Unicat_Lov, FAUCETS_LOV, Fittings_LOV).

This is a small illustrative slice, NOT the real 27k/161k/500-row files —
swap in the actual uploaded xlsx files and the pipeline logic is unchanged.
"""

# --- Manufacturer / brand master list (sample slice) -----------------------
# canonical_name -> (brand_name_with_symbol, known messy variants)
MANUFACTURER_MASTER = {
    "Frigidaire": {
        "brand": "FRIGIDAIRE\u00ae",
        "variants": ["frigidaire", "frigidare", "frig", "frigidaire inc", "frigidaire home products"],
    },
    "Moen Incorporated": {
        "brand": "MOEN\u00ae",
        "variants": ["moen", "moen inc", "moen incorporated", "moen faucets"],
    },
    "Parker Hannifin Corporation": {
        "brand": "PARKER\u00ae",
        "variants": ["parker", "parker hannifin", "parker hannifin corp", "parker hannafin"],
    },
    "-- Unbranded --": {"brand": None, "variants": ["-- unbranded --", "-- no unilog brand --", "-- no dib brand --", ""]},
}

# --- UOM approved abbreviations (sample slice) ------------------------------
UOM_APPROVED = {
    "inch": "in", "inches": "in", "in.": "in", "\"": "in",
    "pound": "lb", "lbs": "lb", "lb.": "lb",
    "volt": "V", "volts": "V", "v": "V",
    "amp": "A", "amps": "A", "a": "A",
    "decibel": "dBA", "db": "dBA", "dba": "dBA",
    "brass": "BRS", "stainless steel": "SST", "ss": "SST",
    "psi": "psi", "#": "#",  # pressure class shorthand kept as-is for fittings
}

# --- Decimal <-> fraction lookup (sample slice of the 63-row table) --------
DECIMAL_TO_FRACTION = {
    0.015625: "1/64", 0.125: "1/8", 0.25: "1/4", 0.375: "3/8",
    0.5: "1/2", 0.625: "5/8", 0.75: "3/4", 0.875: "7/8",
}

# --- Category LOV (classpath -> required attrs -> permitted values) --------
CATEGORY_LOV = {
    "Appliances & Consumer Electronics > Kitchen Appliances > Built-In Dishwashers": {
        "required_attrs": ["Series", "Mounting", "Wash Cycles", "Sound Level", "Color/Finish", "Voltage", "Amperage"],
        "permitted": {
            "Mounting": ["Leg", "Rack", "Bracket"],
            "Color/Finish": ["Stainless Steel", "Black", "White", "Slate"],
        },
    },
    "Plumbing > Pipe Fittings > Couplings": {
        "required_attrs": ["Fitting Type", "Material", "Connection Type", "Pressure Rating", "Size"],
        "permitted": {
            "Fitting Type": ["Coupling"],
            "Material": ["Brass", "Bronze", "Carbon Steel", "PVC", "Stainless Steel"],
            "Connection Type": ["NPT", "BSP", "Compression", "Sweat"],
        },
    },
    "Kitchen & Bath > Faucets > Kitchen Faucets": {
        "required_attrs": ["Mount Type", "Handle Type", "Finish", "Spout Height", "Flow Rate"],
        "permitted": {
            "Mount Type": ["Deck Mount", "Wall Mount"],
            "Handle Type": ["Single Handle", "Double Handle"],
            "Finish": ["Chrome", "Brushed Nickel", "Matte Black", "Stainless Steel"],
        },
    },
}

# --- Content-guideline style rules (subset) --------------------------------
FIELD_RULES = {
    "invoice_desc": {"max_len": 40, "case": "upper"},
    "mobile_desc": {"min_len": 60, "max_len": 80, "case": "title"},
    "title": {"max_len": 150, "case": "title"},
}
