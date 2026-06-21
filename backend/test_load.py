from pathlib import Path
import pandas as pd

def test_file_loading():
    """Test if the CSV file can be loaded"""
    base_dir = Path(__file__).resolve().parent.parent
    data_dir = base_dir / "data"
    
    print(f"Base directory: {base_dir}")
    print(f"Data directory: {data_dir}")
    print(f"Data directory exists: {data_dir.exists()}")
    
    if data_dir.exists():
        csv_files = list(data_dir.glob("*.csv"))
        print(f"CSV files found: {[f.name for f in csv_files]}")
        
        if csv_files:
            for csv_file in csv_files:
                try:
                    df = pd.read_csv(csv_file)
                    print(f"✅ Successfully loaded {csv_file.name}")
                    print(f"   Records: {len(df)}")
                    print(f"   Columns: {df.columns.tolist()}")
                    print(f"   First 5 rows:")
                    print(df.head())
                except Exception as e:
                    print(f"❌ Error loading {csv_file.name}: {e}")
        else:
            print("No CSV files found in data directory")
    else:
        print("Data directory does not exist - creating it...")
        data_dir.mkdir(parents=True, exist_ok=True)
        print(f"Created data directory: {data_dir}")

if __name__ == "__main__":
    test_file_loading()