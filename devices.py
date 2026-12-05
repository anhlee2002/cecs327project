MY_HOUSE = "A"      
PEER_HOUSE = "B"    

SENSORS = [
    # House A
    {"house": "A", "role": "fridge_moisture", "device_uid": "43u-4av-094-b99",
     "sensor_uid": "l7n-z61-1ii-4zr", "column_match": "%moisture%"},
    {"house": "A", "role": "fridge_moisture", "device_uid": "39f169e1-5ed4-4f6e-9630-6733816599bc",
     "sensor_uid": "f79bbed2-dd47-45a2-bcec-af89f572b07f", "column_match": "%moisture%"},
    # -- dishwasher water
    {"house": "A", "role": "dishwasher_water", "device_uid": "a6h-pzm-5tt-546",
     "sensor_uid": "18r-6z6-q87-35u", "column_match": "%water level%"},
    # -- electricity (fridge, dupe fridge, dishwasher)
    {"house": "A", "role": "electricity", "device_uid": "43u-4av-094-b99",
     "sensor_uid": "b2e-552-y8k-4il", "column_match": "electricity"},   # exact: skips "ACS712 - electricity" (1 stray row) and old CO2
    {"house": "A", "role": "electricity", "device_uid": "39f169e1-5ed4-4f6e-9630-6733816599bc",
     "sensor_uid": "ec8a3e4a-9cc4-4de7-ac2b-ea1e3603971a", "column_match": "electricity for dupe fridge"},
    {"house": "A", "role": "electricity", "device_uid": "a6h-pzm-5tt-546",
     "sensor_uid": "82m-kh6-3l6-1nh", "column_match": "electricity for dishwasher"},

    # -- fridge moisture (Arduino_Fridge_1 + its "duplicate 1")
    {"house": "B", "role": "fridge_moisture", "device_uid": "5uq-598-53j-2pj",
     "sensor_uid": "i68-rl7-810-bx3", "column_match": "%moisture%"},
    {"house": "B", "role": "fridge_moisture", "device_uid": "fd87234c-262e-430f-a803-03ac4155609b",
     "sensor_uid": "9364ad4e-5fe2-4fce-998a-aca9e9965eef", "column_match": "%moisture%"},
    # -- dishwasher water
    {"house": "B", "role": "dishwasher_water", "device_uid": "75b-3pj-tu5-a88",
     "sensor_uid": "z59-13g-a0n-0hi", "column_match": "%water%"},
    # -- electricity (ammeters / current)
    {"house": "B", "role": "electricity", "device_uid": "5uq-598-53j-2pj",
     "sensor_uid": "i68-rl7-810-bx3", "column_match": "%ammeter%"},
    {"house": "B", "role": "electricity", "device_uid": "fd87234c-262e-430f-a803-03ac4155609b",
     "sensor_uid": "9364ad4e-5fe2-4fce-998a-aca9e9965eef", "column_match": "%ammeter%"},
    {"house": "B", "role": "electricity", "device_uid": "75b-3pj-tu5-a88",
     "sensor_uid": "z59-13g-a0n-0hi", "column_match": "%current%"},
]

WATER_TO_GALLONS = 0.264172      
WATER_CYCLE_THRESHOLD = 1.0      
WATER_CYCLE_MAX_GAP_MIN = 5      
ELECTRICITY_UNIT = "amps"     
MAINS_VOLTS = 120             