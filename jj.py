import pandas as pd
import numpy as np
from dateutil.parser import parse
import csv, os

#Todo === Input File ===

csv_path =r"D:\Jitendra_lodhi\New York\Albany\Permits\Raw_Data\us_ny_36001_data_permits_sub-records_bronze_20251128.csv"

#Todo === Output File ===

output_path =r"D:\Jitendra_lodhi\New York\Albany\Permits\QA_Report\QA_Report_us_ny_36001_data_permits_sub-records_bronze_20251128.csv"


#Todo === Output path check if not then creating ===

os.makedirs(os.path.dirname(output_path), exist_ok=True)

#Todo === Define null equivalents ===
null_equivalents = ['', 'null', 'none', 'nan', None, 'na', 'n/a', 'n.a.', 'NaN', 'NAN','NULL','nil']

#Todo === Initialize result list ===
results = []

#Todo === Check Data-type ===
def infer_data_type(series):
    file__ = series.dropna().astype(str).str.strip()
    file__ = file__[file__ != ""]
    if file__.empty:
        return "str"
    try:
        converted = pd.to_numeric(file__, errors='raise')
        if (converted % 1 == 0).all():
            return "int"
    except:
        pass
    try:
        pd.to_numeric(file__, errors='raise')
        return "float"
    except:
        pass
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%d-%m-%Y", "%d%m%Y", "%m%d%Y", "%Y%m%d"):
        try:
            pd.to_datetime(file__, format=fmt, errors='raise', utc=True)
            return "date"
        except:
            continue
    return "str"

#Todo === Input CSV File Reading in Chunks ===
chunk_size = 1000
try:
    reader = pd.read_csv(csv_path, chunksize=chunk_size)
except:
    reader = pd.read_csv(csv_path, chunksize=chunk_size, error_bad_lines=False, warn_bad_lines=True, encoding='utf-8', low_memory=False)

#Todo === Concatenate all chunks into one DataFrame ===
# Read CSV in chunks with dtype=str to avoid mixed-type warnings


# Concatenate all chunks into a single DataFrame
df = pd.concat(reader, ignore_index=True)







#Todo === Start column-wise data profiling loop ===
for col in df.columns:
    series = df[col]

    #Todo === Initialize dictionary to store column metadata ===
    col_data = {}
    print(col)

    #Todo === Replace and drop null equivalents ===
    normalized_series = series.astype(str).str.strip().str.lower()
    clean_series = normalized_series.replace(null_equivalents, np.nan)

    total_count = len(series)
    null_count = clean_series.isna().sum()
    valid_series = clean_series.dropna()

    # Todo === Define null equivalents and count ===
    non_na_series = series.dropna()
    normalized = non_na_series.astype(str).str.strip().str.lower()
    is_string_null = normalized.isin(null_equivalents)
    null_equiv_count = is_string_null.sum()
    null_equiv_types = list(non_na_series[is_string_null].unique())

    #Todo === Data type ===
    inferred_type = infer_data_type(valid_series)

    #Todo === Adding attrbites in New Dict ===
    col_data["Column_Name"] = col
    col_data["Data_Type"] = inferred_type
    col_data["Total_Count"] = total_count
    col_data["Null_Count"] = null_count
    col_data["Null_%"] = round((null_count / total_count) * 100, 2)
    col_data["Unique_Values"] = valid_series.nunique()
    col_data["Duplicate_Values"] = valid_series.duplicated().sum()
    col_data["Valid_Entries"] = valid_series.count()
    col_data["Constant_Column"] = valid_series.nunique() == 1
    col_data["Cardinality"] = round(valid_series.nunique() / valid_series.count(), 10) if valid_series.count() else 0
    col_data["Null_Equivalents_Count"] = null_equiv_count
    col_data["Null_Equivalent_Types"] = null_equiv_types

    #Todo === Length Based Attributes ===
    lengths = valid_series.astype(str).map(len)
    col_data["Min_Length"] = lengths.min() if not lengths.empty else None
    col_data["Max_Length"] = lengths.max() if not lengths.empty else None
    col_data["Avg_Length"] = round(lengths.mean(), 2) if not lengths.empty else None

    #Todo === Numeric Attributes ===
    if inferred_type in ["int", "float"]:
        numeric_series = pd.to_numeric(valid_series, errors='coerce').dropna()
        col_data["Q1"] = numeric_series.quantile(0.25)
        col_data["Median"] = numeric_series.median()
        col_data["Q3"] = numeric_series.quantile(0.75)
        col_data["Min_Value"] = numeric_series.min()
        col_data["Max_Value"] = numeric_series.max()
        col_data["Avg_Value"] = round(numeric_series.mean(), 2)
    else:
        col_data["Q1"] = col_data["Median"] = col_data["Q3"] = ""
        col_data["Min_Value"] = col_data["Max_Value"] = col_data["Avg_Value"] = ""

    #Todo === Date Format ===
    if inferred_type == "date":
        try:
            parsed_dates = valid_series.map(lambda x: parse(str(x), fuzzy=True)).dropna()
            col_data["Min_Date"] = parsed_dates.min().strftime('%Y-%m-%d')
            col_data["Max_Date"] = parsed_dates.max().strftime('%Y-%m-%d')
        except:
            col_data["Min_Date"] = col_data["Max_Date"] = None
    else:
        col_data["Min_Date"] = col_data["Max_Date"] = None

    #Todo === Top 20 Frequencies ===
    top_freq_list = [{"value": str(k), "count": int(v)} for k, v in valid_series.value_counts().head(20).items()]
    col_data["Top_Frequencies"] = top_freq_list

    #Todo === New Dict Adding in Results List ===
    results.append(col_data)

#Todo  === Export to CSV ===
fieldnames = results[0].keys()
with open(output_path, mode='w', newline='', encoding='utf-8') as file:
    writer = csv.DictWriter(file, fieldnames=fieldnames)
    writer.writeheader()
    for row in results:
        writer.writerow(row)
print("✅ File exported to:", output_path)