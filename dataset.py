"""IPLDataset: owns the raw and cleaned DataFrames."""
import numpy as np
import pandas as pd

from .constants import (NO_RESULT_WORDS, REQUIRED_COLUMNS, TEAM_COLUMNS,
                        normalize_team, normalize_venue, season_from_text)
from .exceptions import DataFileError


class IPLDataset:
    def __init__(self, path="matches.csv"):
        self.path = path
        self.raw = None
        self.matches = None          # cleaned data
        self.cleaning_log = []

    # ---------- loading ----------
    def load(self):
        try:
            self.raw = pd.read_csv(self.path)
        except FileNotFoundError:
            raise DataFileError(f"File '{self.path}' was not found.")
        except pd.errors.EmptyDataError:
            raise DataFileError("The file is empty.")
        except (pd.errors.ParserError, UnicodeDecodeError) as err:
            raise DataFileError(f"The file is not a readable CSV: {err}")
        except OSError as err:
            raise DataFileError(f"Cannot open the file: {err}")
        missing = [c for c in REQUIRED_COLUMNS if c not in self.raw.columns]
        if missing:
            raise DataFileError("Required column(s) missing: " + ", ".join(missing))
        return self

    # ---------- inspection ----------
    def overview(self):
        """Dictionary describing the RAW data (rows, columns, dtypes, missing)."""
        return {"rows": len(self.raw), "columns": len(self.raw.columns),
                "schema": [(c, str(self.raw[c].dtype), int(self.raw[c].isna().sum()))
                           for c in self.raw.columns],           # list of tuples
                "seasons": sorted(self.raw["season"].astype(str).unique())}

    # ---------- cleaning ----------
    def clean(self):
        df = self.raw.drop_duplicates().copy()
        log = [f"Removed {len(self.raw) - len(df)} duplicate row(s)."]

        for col in TEAM_COLUMNS:
            df[col] = df[col].map(normalize_team, na_action="ignore")
        df["venue"] = df["venue"].map(normalize_venue, na_action="ignore").fillna("Unknown Venue")
        log.append("Team and venue names made consistent.")

        text = df["winner"].astype(str).str.strip().str.lower()
        df.loc[text.isin(NO_RESULT_WORDS), "winner"] = np.nan
        log.append(f"{int(df['winner'].isna().sum())} match(es) without a winner (excluded from win %).")

        gaps = int(df["player_of_match"].isna().sum())
        df["player_of_match"] = df["player_of_match"].fillna("Unknown")
        log.append(f"Filled {gaps} missing Player of the Match with 'Unknown'.")

        df["toss_decision"] = df["toss_decision"].astype(str).str.strip().str.lower()

        years = (pd.to_datetime(df["date"], errors="coerce").dt.year
                 if "date" in df.columns else pd.Series(np.nan, index=df.index))
        df["season"] = years.fillna(df["season"].map(season_from_text)).astype("Int64")
        log.append("Season values converted to a single year.")

        opponent = np.where(df["toss_winner"] == df["team1"], df["team2"], df["team1"])
        df["bat_first"] = np.where(df["toss_decision"] == "bat", df["toss_winner"], opponent)
        df.loc[df["toss_winner"].isna(), "bat_first"] = np.nan

        self.matches, self.cleaning_log = df, log
        return self

    # ---------- convenience ----------
    @property
    def decided(self):
        """Only matches that produced a winner."""
        return self.matches[self.matches["winner"].notna()]

    @property
    def teams(self):
        return sorted(set(self.matches["team1"].dropna()) | set(self.matches["team2"].dropna()))

    @property
    def venues(self):
        return sorted(self.matches["venue"].unique())
