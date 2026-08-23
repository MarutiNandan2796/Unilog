"""
Representative raw catalogue rows, matching the 6-column schema described
for Sample-1000_Items.xlsx: Mfg_Part_Num, Part_Desc, E1_Brand, Unilog_Brand,
DIB_Brand, Part_Manuf. Includes the brief's own worked dishwasher example
plus two illustrative rows in the Fittings and Faucets categories (those are
the two categories the brief specs end-to-end).
"""

SAMPLE_ROWS = [
    {
        "Mfg_Part_Num": "PDSH4816AF",
        "Part_Desc": "PDSH4816AF Dishwasher SS - Display Only",
        "E1_Brand": "frigidare",
        "Unilog_Brand": "-- Unbranded --",
        "DIB_Brand": "-- No DIB Brand --",
        "Part_Manuf": "Frigidaire Home Products",
    },
    {
        "Mfg_Part_Num": "CPLG-0375-BRS",
        "Part_Desc": "3/8 CPLG BRS 150#",
        "E1_Brand": "-- No Unilog Brand --",
        "Unilog_Brand": "-- Unbranded --",
        "DIB_Brand": "parker hannafin",
        "Part_Manuf": "Parker Hannifin Corp",
    },
    {
        "Mfg_Part_Num": "MK-7425-CH",
        "Part_Desc": "MK7425 Kitchen Fct SGL HDL Chrm 1.5GPM Deck",
        "E1_Brand": "moen",
        "Unilog_Brand": "-- Unbranded --",
        "DIB_Brand": "-- No DIB Brand --",
        "Part_Manuf": "Moen Inc",
    },
]
