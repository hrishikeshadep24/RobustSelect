from pathlib import Path

def create_world_population_csv():
    scratch_dir = Path("scratch")
    scratch_dir.mkdir(parents=True, exist_ok=True)
    csv_path = scratch_dir / "world_population.csv"

    countries = [
        "China", "India", "United States", "Indonesia", "Pakistan", "Nigeria", "Brazil", "Bangladesh",
        "Russia", "Mexico", "Ethiopia", "Japan", "Philippines", "Egypt", "DR Congo", "Vietnam",
        "Iran", "Turkey", "Germany", "Thailand", "United Kingdom", "Tanzania", "France", "South Africa",
        "Italy", "Kenya", "Myanmar", "Colombia", "South Korea", "Uganda", "Sudan", "Argentina",
        "Algeria", "Iraq", "Afghanistan", "Poland", "Canada", "Morocco", "Saudi Arabia", "Ukraine",
        "Angola", "Uzbekistan", "Yemen", "Mozambique", "Ghana", "Peru", "Malaysia", "Nepal",
        "Madagascar", "Ivory Coast", "Venezuela", "Cameroon", "Niger", "Australia", "North Korea",
        "Taiwan", "Mali", "Sri Lanka", "Syria", "Kazakhstan", "Chile", "Zambia", "Romania", "Chad"
    ]

    lines = ["Rank,Country/Territory,Population,Area"]
    for i, c in enumerate(countries, 1):
        lines.append(f"{i},{c},{1000000 * i},{50000 * i}")

    csv_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Created {csv_path} ({len(countries)} rows)")

if __name__ == "__main__":
    create_world_population_csv()
