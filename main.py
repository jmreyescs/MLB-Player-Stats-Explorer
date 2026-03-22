import pandas as pd
import matplotlib.pyplot as plt


def load_data(file_path: str) -> pd.DataFrame:
    """Load MLB player stats from CSV."""
    try:
        df = pd.read_csv(file_path)
        print("Data loaded successfully.\n")

        if df.shape[1] == 1:
            print("Detected single-column import. Fixing column split.\n")
            raw = pd.read_csv(file_path, header=None)
            df = raw[0].str.split(",", expand=True)
            df.columns = df.iloc[0]
            df = df[1:].reset_index(drop=True)

        return df
    except FileNotFoundError:
        print(f"Error: Could not find file '{file_path}'.")
        raise


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean and standardize the dataset."""
    df = df.drop_duplicates()

    df = df.rename(columns={
        "Player": "Name",
        "Tm": "Team",
        "BA": "AVG"
    })

    if "Name" in df.columns:
        df["Name"] = df["Name"].astype(str).str.strip()
        df = df[df["Name"] != ""]
        df = df[df["Name"] != "Player"]

    numeric_cols = ["AB", "HR", "RBI", "AVG"]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["AB", "HR", "RBI", "AVG"])

    return df.reset_index(drop=True)


def show_basic_info(df: pd.DataFrame) -> None:
    """Display dataset info."""
    print("Columns in dataset:")
    print(df.columns.tolist())

    print("\nFirst 5 rows:")
    print(df.head())

    print("\nDataset shape:")
    print(df.shape)
    print()


def show_top_players(df: pd.DataFrame, stat: str, top_n: int = 10, min_ab: int = 0) -> None:
    """Display top players by selected stat."""
    if stat not in df.columns:
        print(f"Stat '{stat}' not found.\n")
        return

    filtered_df = df.copy()

    if stat == "AVG" and "AB" in filtered_df.columns:
        filtered_df = filtered_df[filtered_df["AB"] >= min_ab]

    top_players = filtered_df.sort_values(by=stat, ascending=False)[["Name", "Team", "AB", stat]].head(top_n)

    print(f"Top {top_n} players by {stat}:")
    print(top_players.to_string(index=False))
    print()


def filter_by_team(df: pd.DataFrame, team_name: str) -> pd.DataFrame:
    """Filter players by team."""
    if "Team" not in df.columns:
        print("Team column not found.\n")
        return pd.DataFrame()

    filtered = df[df["Team"].str.upper() == team_name.upper()]
    return filtered


def create_bar_chart(df: pd.DataFrame, stat: str, top_n: int = 10) -> None:
    """Create a bar chart for top players by stat."""
    if stat not in df.columns:
        print(f"Stat '{stat}' not found.\n")
        return

    top_players = df.sort_values(by=stat, ascending=False)[["Name", stat]].head(top_n)

    plt.figure(figsize=(12, 6))
    plt.bar(top_players["Name"], top_players[stat])
    plt.title(f"Top {top_n} MLB Players by {stat}")
    plt.xlabel("Player")
    plt.ylabel(stat)
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(f"top_players_{stat.lower()}.png")
    plt.show()


def main() -> None:
    file_path = "MLB_Player_Stats.csv"

    df = load_data(file_path)
    df = clean_data(df)

    show_basic_info(df)

    show_top_players(df, "HR")
    show_top_players(df, "RBI")
    show_top_players(df, "AVG", min_ab=300)

    team_input = input("Enter a team abbreviation to filter players (example: NYY), or press Enter to skip: ").strip()
    if team_input:
        filtered_df = filter_by_team(df, team_input)
        if not filtered_df.empty:
            print(f"\nPlayers for team {team_input}:")
            print(filtered_df[["Name", "Team", "AB", "HR", "RBI", "AVG"]].to_string(index=False))
            print()
        else:
            print(f"No players found for team '{team_input}'.\n")

    create_bar_chart(df, "HR")


if __name__ == "__main__":
    main()