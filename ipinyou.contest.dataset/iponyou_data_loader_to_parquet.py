import pandas as pd
import os
import pyarrow

col_names_schemas = {
    "bid": [
        "bid_id", "timestamp", "ipinyou_id", "user_agent", "ip", "region", "city",
        "ad_exchange", "domain", "url", "anonymous_url_id", "ad_slot_id",
        "ad_slot_width", "ad_slot_height", "ad_slot_visibility", "ad_slot_format",
        "ad_slot_floor_price", "creative_id", "bidding_price"
    ],
    "log": [
            "bid_id", "timestamp","log_type", "ipinyou_id", "user_agent", "ip", "region",
            "city", "ad_exchange", "domain", "url", "anonymous_url_id", "ad_slot_id", "ad_slot_width",
            "ad_slot_height", "ad_slot_visibility", "ad_slot_format", "ad_slot_floor_price", "creative_id",
            "bidding_price","paying_price","key_page_url"
    ],
    'additional' : [
        'advertiser_id', 'user_tag'
    ]

}


dict_map_bug = {'imp': 1, 'clk': 2, 'conv': 3}
seasons = ['training1st', 'training2nd', 'training3rd']

for season in seasons:
    # 1. Create output directories
    os.makedirs(os.path.join(season, "processed_bids"), exist_ok=True)
    os.makedirs(os.path.join(season, "processed_logs"), exist_ok=True)

    # 2. Get sorted bz2 files
    files = sorted(f for f in os.listdir(season) if f.endswith(".bz2"))
    
    dict_count = {'bid': 0, 'log': 0}

    for filename in files:
        # Determine schema and increment counters
        schema_type = "bid" if filename.startswith("bid") else "log"
        dict_count[schema_type] += 1
        
        output_dir = os.path.join(season, f"processed_{schema_type}s")
        file_path = os.path.join(season, filename)

        # 3. DRY Refactor: Determine columns dynamically to avoid duplicating pd.read_csv
        cols = list(col_names_schemas[schema_type])
        if (season != 'training1st') and (schema_type == 'bid'):
            cols = cols + list(col_names_schemas['additional'])

        # Read compressed TSV
        df = pd.read_csv(
            file_path,
            sep="\t",
            compression="bz2",
            names=cols,
            dtype= 'str'
        )

        # ----------------------------------------
        # FIX: Season 1 conversion bug
        # ----------------------------------------
        if season == 'training1st' and schema_type == "log" and "log_type" in df.columns:
            for key, mapped_val in dict_map_bug.items():
                if filename.startswith(key):
                    # 4. Optimization: Break loop once a match is found
                    df['log_type'] = df['log_type'].replace({2: mapped_val})
                    break  

        # Save as parquet with consistent numbering
        output_file = os.path.join(output_dir, f"{schema_type}_part_{dict_count[schema_type]}.parquet")
        df.to_parquet(output_file)

        print(f"Processed {filename} -> {output_file}")