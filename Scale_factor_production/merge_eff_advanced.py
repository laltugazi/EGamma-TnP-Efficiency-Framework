import os
import json
import argparse

def parse_first_file(filename, mode):
    """
    Logic for FILE 1:
    - Extracts 3rd column for tracking pt_bin edges.
    - Standard mode: extracts last 6 columns + 1 dummy value (0.0) to maintain 13 total columns.
    - RMS mode: extracts exactly the LAST 7 COLUMNS.
    """
    rows = []
    pt_bins = []
    
    with open(filename, 'r') as f:
        for line in f:
            if line.startswith("#") or line.strip() == "":
                continue
            parts = line.split()
            try:
                nums = [float(x) for x in parts]
                if len(nums) > 2:
                    pt_bins.append(nums[2])
                
                # Dynamic slicing based on mode with junk value injection
                if mode == "standard":
                    # Take last 6, append a dummy 0.0 to pad the 7th column
                    last_cols = nums[-6:] + [0.0]
                else:
                    # Take last 7 for RMS
                    last_cols = nums[-7:] 
                    
                rows.append(last_cols)
            except:
                pass
                
    if pt_bins:
        pt_bins.append(200.0)

    return rows, pt_bins

def load_last6_filtered(filename):
    """
    Logic for FILE 2:
    - Grabs the exact last 6 columns.
    - Filters out any -1.0 rows.
    """
    rows = []
    with open(filename) as f:
        for line in f:
            if line.startswith("#") or line.strip() == "":
                continue
            parts = line.split()
            try:
                nums = [float(x) for x in parts]
                last6 = nums[-6:]
                filtered = [x for x in last6 if x != -1.0]
                rows.append(filtered)
            except:
                pass
    return rows

def merge_rows_side_by_side(file1, file2, output, category_name, bins_output_file, mode):
    """Merges processed rows from TWO files side-by-side (always resulting in 13 columns)."""
    
    # Process File 1 (Always 7 columns now, thanks to the dummy value in standard mode)
    rows_a, pt_bins = parse_first_file(file1, mode)
    
    # Process File 2 (Last 6 columns)
    rows_b = load_last6_filtered(file2)

    # Safe merging validation
    len_a, len_b = len(rows_a), len(rows_b)
    if not (len_a == len_b):
        print(f"   [!] WARNING: Files have different valid row counts! File1: {len_a}, File2: {len_b}")
        print("   [!] Merging only the matching number of rows to prevent crashing.")
        
    min_rows = min(len_a, len_b)
    
    merged = []
    for i in range(min_rows):
        # 7 columns + 6 columns = 13 columns
        row = rows_a[i] + rows_b[i]  
        merged.append(row)
        
    with open(output, "w") as f:
        for row in merged:
            f.write(",".join(f"{x:.4f}" for x in row) + "\n")
            
    print(f"-> Successfully saved merged efficiencies to: {output}")
    
    final_bins = pt_bins[:min_rows] + [200.0] if pt_bins else []
    print(f"   Extracted PT_bins: {final_bins}")

    with open(bins_output_file, "a") as bf:
        bf.write(f"{category_name}: {final_bins}\n")

    return final_bins

def main():
    parser = argparse.ArgumentParser(description="Merge efficiency txt files from TWO sources and auto-update config.")
    parser.add_argument("category", type=str, help="The category to process (e.g., EBHR9, EEHR9, or 'all')")
    parser.add_argument("--mode", type=str, choices=["standard", "rms"], required=True, help="Match the analysis mode to pad columns correctly.")
    parser.add_argument("--config", type=str, default="config.json", help="Path to config file")
    args = parser.parse_args()

    try:
        with open(args.config, 'r') as f:
            config = json.load(f)
    except FileNotFoundError:
        print(f"Error: Could not find configuration file '{args.config}'.")
        return

    output_dir = config.get("output_dir", "./")
    categories = config.get("categories", {})
    os.makedirs(output_dir, exist_ok=True)
    
    bins_output_file = os.path.join(output_dir, "category_bins.txt")

    if args.category.lower() == "all":
        targets = list(categories.keys())
        open(bins_output_file, 'w').close() 
    else:
        if args.category not in categories:
            print(f"Error: Category '{args.category}' not found.")
            return
        targets = [args.category]

    config_was_modified = False

    for target in targets:
        category_data = categories[target]
        files = category_data.get("files", [])
        
        if len(files) < 2:
            print(f"Warning: Category '{target}' does not have at least 2 files defined. Skipping...")
            continue
            
        output_file = os.path.join(output_dir, f"{target}.txt")
        print(f"\nProcessing category: {target}...")
        
        try:
            pt_bins = merge_rows_side_by_side(files[0], files[1], output_file, target, bins_output_file, args.mode)
            config["categories"][target]["PT_bins"] = pt_bins
            config_was_modified = True
        except Exception as e:
            print(f"Failed to process {target}. Error: {e}")

    if config_was_modified:
        with open(args.config, 'w') as f:
            json.dump(config, f, indent=2)
        print(f"\n[*] Successfully auto-updated '{args.config}' with the extracted PT_bins!")

if __name__ == "__main__":
    main()
