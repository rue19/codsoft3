import pandas as pd
import glob

# Get all CSV files starting with "dance_data_"
csv_files = glob.glob("dance_data_*.csv")

if not csv_files:
    print("❌ No CSV files found!")
else:
    dataframes = [pd.read_csv(file) for file in csv_files]
    merged_df = pd.concat(dataframes, ignore_index=True)
    merged_df.to_csv("dance_dataset_all.csv", index=False)
    print(f"✅ Merged {len(csv_files)} files into dance_dataset_all.csv")
