"""ChartPlotter: draws and saves the three required charts."""
import os
import matplotlib.pyplot as plt


class ChartPlotter:
    def __init__(self, analyzer, folder="charts"):
        self.an = analyzer
        self.folder = folder
        os.makedirs(folder, exist_ok=True)

    def _finish(self, fig, filename):
        fig.tight_layout()
        path = os.path.join(self.folder, filename)
        fig.savefig(path, dpi=120)
        return path

    def wins_bar(self):
        t = self.an.team_table().sort_values("won", ascending=False)
        fig, ax = plt.subplots(figsize=(10, 6))
        bars = ax.bar(t["team"], t["won"], color="#4c72b0")
        ax.bar_label(bars, padding=2)
        ax.set_title("Matches Won by Each IPL Team")
        ax.set_xlabel("Team")
        ax.set_ylabel("Number of wins")
        plt.setp(ax.get_xticklabels(), rotation=55, ha="right")
        return self._finish(fig, "wins_by_team.png")

    def toss_pie(self):
        s = self.an.toss()
        fig, ax = plt.subplots(figsize=(6, 6))
        ax.pie([s["won"], s["lost"]], labels=["Toss winner won", "Toss winner lost"],
               autopct="%1.1f%%", startangle=90, explode=(0.04, 0), colors=["#55a868", "#c44e52"])
        ax.set_title("Toss Winner vs Match Result")
        return self._finish(fig, "toss_pie.png")

    def season_line(self):
        s = self.an.matches_per_season()
        fig, ax = plt.subplots(figsize=(10, 5))
        ax.plot(s.index.astype(int), s.values, marker="s", color="#8172b2")
        ax.set_title("Number of Matches per IPL Season")
        ax.set_xlabel("Season (year)")
        ax.set_ylabel("Matches played")
        ax.grid(True, linestyle="--", alpha=0.4)
        return self._finish(fig, "matches_per_season.png")

    def draw_all(self, show=True):
        paths = [self.wins_bar(), self.toss_pie(), self.season_line()]
        if show:
            plt.show()
        return paths
