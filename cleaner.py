def clean_data(raw_data):
    print("Normalizing and cleaning data for final output...")
    cleaned_data = []

    for row in raw_data:
        ## Fill blank values with "N/A"
        for key in row:
            if row[key] is None or str(row[key]).strip() == "":
                row[key] = "N/A"

        # Ignore rows without a startup name
        if row.get("startup_name") == "N/A":
            continue

        # Fix the startup name format
        if row["startup_name"].startswith("Company Name "):
            row["startup_name"] = row["startup_name"].replace("Company Name ", "").strip()
        row["startup_name"] = row["startup_name"].title()

        # Clean the city name by removing extra commas
        if row.get("city") and row["city"] != "N/A":
            row["city"] = row["city"].replace(",", "").strip()

        # Clean website links
        if row.get("website") and row["website"] != "N/A":
            web_lower = row["website"].lower().replace(" ", "").strip()
            is_invalid = False

            if web_lower in ["http://na", "http://nil", "n/a", "", "http://na.co.in", "https://www.na.co.in"]:
                is_invalid = True
            elif "@" in web_lower:
                is_invalid = True
            elif "privatelimited" in web_lower or "llp" in web_lower:
                is_invalid = True

            row["website"] = "N/A" if is_invalid else web_lower

        # Clean description
        if row.get("description") and row["description"] != "N/A":
            clean_text = row["description"].replace("\n", " ").strip()
            row["description"] = (clean_text[:147] + "...") if len(clean_text) > 150 else clean_text

        # Fix industry name format
        if row.get("industry") and row["industry"] != "N/A":
            row["industry"] = row["industry"].title()

        # Clean active years
        if row.get("active_years") and row["active_years"] != "N/A":
            cleaned_years = row["active_years"].replace("Years", "").replace("Year", "").strip()
            row["active_years"] = cleaned_years if cleaned_years else "N/A"

        cleaned_data.append(row)

    return cleaned_data
