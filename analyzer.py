"""MatchAnalyzer: all statistics, returned as plain dictionaries / lists (no printing)."""
import pandas as pd

from .constants import normalize_team
from .exceptions import AmbiguousVenueError, TeamNotFoundError, VenueNotFoundError


class MatchAnalyzer:
    def __init__(self, dataset):
        self.ds = dataset

    # ---- lookups ----
    def resolve_team(self, text):
        wanted = normalize_team(text).lower()
        for team in self.ds.teams:
            if team.lower() == wanted:
                return team
        raise TeamNotFoundError(text)

    def resolve_venue(self, text):
        text = text.strip().lower()
        exact = [v for v in self.ds.venues if v.lower() == text]
        partial = [v for v in self.ds.venues if text and text in v.lower()]
        found = exact or partial
        if not found:
            raise VenueNotFoundError(text)
        if len(found) > 1:
            raise AmbiguousVenueError(found)
        return found[0]

    # ---- requirement 3 ----
    def team_table(self):
        d = self.ds.decided
        played = pd.concat([d["team1"], d["team2"]]).value_counts()
        won = d["winner"].value_counts()
        t = pd.DataFrame({"played": played, "won": won}).fillna(0).astype(int)
        t["win_pct"] = (t["won"] / t["played"] * 100).round(2)
        return t.sort_values(["win_pct", "played"], ascending=False).rename_axis("team").reset_index()

    # ---- requirement 4 ----
    def toss(self):
        d = self.ds.decided
        won = int((d["toss_winner"] == d["winner"]).sum())
        n = len(d)
        return {"total": n, "won": won, "lost": n - won, "pct": round(100 * won / n, 2) if n else 0.0}

    # ---- requirement 5 ----
    def venue(self, venue):
        d = self.ds.decided
        d = d[d["venue"] == venue]
        bat = int((d["winner"] == d["bat_first"]).sum())
        n = len(d)
        pct = lambda x: round(100 * x / n, 2) if n else 0.0
        return {"venue": venue, "total": n, "bat": bat, "field": n - bat,
                "bat_pct": pct(bat), "field_pct": pct(n - bat)}

    def all_venues(self):
        return [self.venue(v) for v in self.ds.venues]

    # ---- requirement 6 ----
    def top_players(self, n=10):
        m = self.ds.matches
        counts = m.loc[m["player_of_match"] != "Unknown", "player_of_match"].value_counts().head(n)
        return list(counts.items())

    # ---- requirement 7 ----
    def head_to_head(self, a, b):
        m = self.ds.matches
        pair = m[((m["team1"] == a) & (m["team2"] == b)) | ((m["team1"] == b) & (m["team2"] == a))]
        wa, wb = int((pair["winner"] == a).sum()), int((pair["winner"] == b).sum())
        return {"a": a, "b": b, "played": len(pair), "a_won": wa, "b_won": wb,
                "no_result": len(pair) - wa - wb}

    # ---- for the line chart ----
    def matches_per_season(self):
        return self.ds.matches.groupby("season").size()
