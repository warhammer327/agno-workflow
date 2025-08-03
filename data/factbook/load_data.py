"""
Simple World Factbook Data Loader
Loads JSON files into the flattened world_factbook table
"""

import json
import os
import psycopg2
from pathlib import Path

# Database connection
DB_CONFIG = {
    "host": "localhost",
    "database": "fact_book",  # hhChabngoe this
    "user": "postgres",  # Change this
    "password": "2244",  # Change this
}


def get_nested_value(data, path):
    """Safely get nested dictionary values"""
    try:
        for key in path.split("."):
            data = data[key]
        return str(data) if data is not None else None
    except (KeyError, TypeError):
        return None


def load_country_data(json_file):
    """Load a single country JSON file"""
    with open(json_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Extract country code from filename
    country_code = Path(json_file).stem.upper()

    # Map JSON data to database columns
    country_data = {
        "country_code": country_code,
        "country_name": get_nested_value(
            data, "Government.Country name.conventional short form"
        ),
        "conventional_long_form": get_nested_value(
            data, "Government.Country name.conventional long form"
        ),
        "conventional_short_form": get_nested_value(
            data, "Government.Country name.conventional short form"
        ),
        "local_long_form": get_nested_value(
            data, "Government.Country name.local long form"
        ),
        "local_short_form": get_nested_value(
            data, "Government.Country name.local short form"
        ),
        "etymology": get_nested_value(data, "Government.Country name.etymology"),
        "background": get_nested_value(data, "Introduction.Background"),
        # Geography
        "location": get_nested_value(data, "Geography.Location"),
        "geographic_coordinates": get_nested_value(
            data, "Geography.Geographic coordinates"
        ),
        "area_total": get_nested_value(data, "Geography.Area.total"),
        "area_land": get_nested_value(data, "Geography.Area.land"),
        "area_water": get_nested_value(data, "Geography.Area.water"),
        "climate": get_nested_value(data, "Geography.Climate"),
        "terrain": get_nested_value(data, "Geography.Terrain"),
        "natural_resources": get_nested_value(data, "Geography.Natural resources"),
        # People and Society
        "population_total": get_nested_value(
            data, "People and Society.Population.total"
        ),
        "languages": get_nested_value(data, "People and Society.Languages"),
        "religions": get_nested_value(data, "People and Society.Religions"),
        "population_growth_rate": get_nested_value(
            data, "People and Society.Population growth rate"
        ),
        "birth_rate": get_nested_value(data, "People and Society.Birth rate"),
        "death_rate": get_nested_value(data, "People and Society.Death rate"),
        "life_expectancy_total": get_nested_value(
            data, "People and Society.Life expectancy at birth.total population"
        ),
        # Government
        "government_type": get_nested_value(data, "Government.Government type"),
        "capital_name": get_nested_value(data, "Government.Capital.name"),
        "independence": get_nested_value(data, "Government.Independence"),
        "legal_system": get_nested_value(data, "Government.Legal system"),
        # Economy
        "economic_overview": get_nested_value(data, "Economy.Economic overview"),
        "gdp_ppp_2023": get_nested_value(
            data, "Economy.Real GDP (purchasing power parity).2023"
        ),
        "unemployment_rate_2023": get_nested_value(
            data, "Economy.Unemployment rate.2023"
        ),
        "exports_total": get_nested_value(data, "Economy.Exports.total value"),
        "imports_total": get_nested_value(data, "Economy.Imports.total value"),
        # Communications
        "internet_users_total": get_nested_value(
            data, "Communications.Internet users.total"
        ),
        "telephones_mobile_cellular_total": get_nested_value(
            data, "Communications.Telephones - mobile cellular.total subscriptions"
        ),
        # Transportation
        "airports_total": get_nested_value(data, "Transportation.Airports.total"),
        "railways_total": get_nested_value(data, "Transportation.Railways.total"),
        "roadways_total": get_nested_value(data, "Transportation.Roadways.total"),
        # Military
        "military_expenditures_2023": get_nested_value(
            data, "Military and Security.Military expenditures.2023"
        ),
    }

    # Use country name from different possible locations if not found
    if not country_data["country_name"]:
        country_data["country_name"] = (
            get_nested_value(data, "Government.Country name.conventional long form")
            or get_nested_value(data, "name")
            or country_code
        )

    return country_data


def insert_country(cursor, country_data):
    """Insert country data into database"""
    # Get all non-None values
    columns = [k for k, v in country_data.items() if v is not None]
    values = [country_data[k] for k in columns]
    placeholders = ", ".join(["%s"] * len(values))

    query = f"""
        INSERT INTO world_factbook ({", ".join(columns)})
        VALUES ({placeholders})
        ON CONFLICT (country_code) DO UPDATE SET
        {", ".join([f"{col} = EXCLUDED.{col}" for col in columns if col != "country_code"])},
        updated_at = CURRENT_TIMESTAMP
    """

    cursor.execute(query, values)


def main():
    # Connect to database
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()

    # Get all region directories
    regions = [
        "africa",
        "antarctica",
        "australia-oceania",
        "central-america-n-caribbean",
        "central-asia",
        "east-n-southeast-asia",
        "europe",
        "middle-east",
        "north-america",
        "south-america",
        "south-asia",
        "world",
        "oceans",
    ]

    total_processed = 0
    total_success = 0

    for region in regions:
        if not os.path.exists(region):
            continue

        print(f"Processing {region}...")

        for json_file in Path(region).glob("*.json"):
            try:
                country_data = load_country_data(json_file)
                insert_country(cursor, country_data)
                conn.commit()

                print(
                    f"✓ Inserted {country_data['country_code']}: {country_data['country_name']}"
                )
                total_success += 1

            except Exception as e:
                print(f"✗ Error processing {json_file}: {e}")
                conn.rollback()

            total_processed += 1

    cursor.close()
    conn.close()

    print(f"\n{'=' * 50}")
    print(f"Processing complete!")
    print(f"Total files processed: {total_processed}")
    print(f"Successfully inserted: {total_success}")
    print(f"Failed: {total_processed - total_success}")


if __name__ == "__main__":
    main()
