def clean_data(raw_data):
    print("Normalizing and cleaning data for final output...")
    cleaned_data = []

    for row in raw_data:
        # Step 1: Normalize all blank/None values to "N/A" across every field
        for key in row:
            if row[key] is None or str(row[key]).strip() == "":
                row[key] = "N/A"

        # Step 2: Skip rows with no startup name
        if row.get("startup_name") == "N/A":
            continue

        # Step 3: Clean startup name (remove accidental prefixes, apply title case)
        if row["startup_name"].startswith("Company Name "):
            row["startup_name"] = row["startup_name"].replace("Company Name ", "").strip()
        row["startup_name"] = row["startup_name"].title()

        # Step 4: Clean city (remove trailing commas)
        if row.get("city") and row["city"] != "N/A":
            row["city"] = row["city"].replace(",", "").strip()

        # Step 5: Clean website (identify fake URLs, emails, company-name placeholders)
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

        # Step 6: Clean description (collapse newlines, truncate to 150 chars)
        if row.get("description") and row["description"] != "N/A":
            clean_text = row["description"].replace("\n", " ").strip()
            row["description"] = (clean_text[:147] + "...") if len(clean_text) > 150 else clean_text

        # Step 7: Normalize industry casing
        if row.get("industry") and row["industry"] != "N/A":
            row["industry"] = row["industry"].title()

        # Step 8: Clean active_years (strip "Years"/"Year", guard empty result)
        if row.get("active_years") and row["active_years"] != "N/A":
            cleaned_years = row["active_years"].replace("Years", "").replace("Year", "").strip()
            row["active_years"] = cleaned_years if cleaned_years else "N/A"

        cleaned_data.append(row)

    return cleaned_data
