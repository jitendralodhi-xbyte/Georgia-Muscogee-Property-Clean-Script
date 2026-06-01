import os
import shutil

# TODO - -------------------- CONFIGURATION --------------------
State = "Colorado"
County = "Adams"

# TODO - Choose one category
# Category = "Property"
# Category = "Business"
Category = "Permits"
# Category = "Transaction_Log"

# -------------------- PATH DEFINITIONS --------------------
# Base directories
base_path = fr"\\192.168.0.111\data\[XB3421] Data Extraction For USA Counties_Virec"
src_dir = os.path.join(base_path, "3.1 Full Extraction Phase", State, County, Category)
dest_base = os.path.join(base_path, "4.1 Cleaning & Transformation Phase", State, County, Category)

# Folders to create
folders = ["Clean_Script", "Cleaned_Data", "QA_Report", "Raw_Data", "Transformation"]

# -------------------- CREATE FOLDERS --------------------
for folder in folders:
    folder_path = os.path.join(dest_base, folder)
    os.makedirs(folder_path, exist_ok=True)
    print(f"Created: {folder_path}")
# -------------------- COPY RAW CSV FILES --------------------
dst_dir = os.path.join(dest_base, "Raw_Data")
os.makedirs(dst_dir, exist_ok=True)
buffer_size = 16 * 1024 * 1024  # 16 MB

# Copy only CSV files
for file_name in os.listdir(src_dir):
    if file_name.lower().endswith(".csv"):
        src_path = os.path.join(src_dir, file_name)
        dst_path = os.path.join(dst_dir, file_name)
        with open(src_path, 'rb') as src, open(dst_path, 'wb') as dst:
            shutil.copyfileobj(src, dst, buffer_size)
        print(f"Copied: {file_name}")
print("✅ All folders created and CSV files copied successfully.")