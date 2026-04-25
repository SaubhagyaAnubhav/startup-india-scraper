import csv
import os
import json
from scraper import scrape
from cleaner import clean_data

# Set the output file path
with open('config.json', 'r') as f:
    CONFIG = json.load(f)

def main():
    print("Starting Startup India Scraper")
    
    # Collect data from the website
    raw_data = scrape()
    if not raw_data:
        print("No data was extracted.")
        return
        
    # Remove errors and format the data
    cleaned_data = clean_data(raw_data)
    
    # Save as a CSV file
    if not cleaned_data:
        print("All records were filtered out during cleaning. No CSV saved.")
        return

    output_dir = os.path.dirname(CONFIG['output_file'])
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
    with open(CONFIG['output_file'], mode='w', newline='', encoding='utf-8') as file:
        writer = csv.DictWriter(file, fieldnames=cleaned_data[0].keys())
        writer.writeheader()
        writer.writerows(cleaned_data)
    print(f"Success! Saved {len(cleaned_data)} clean records to {CONFIG['output_file']}")

if __name__ == "__main__":
    main()