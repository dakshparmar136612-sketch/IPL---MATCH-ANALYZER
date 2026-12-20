"""MenuApp: the interactive menu (dictionary dispatch, custom exceptions)."""
from .analyzer import MatchAnalyzer
from .dataset import IPLDataset
from .exceptions import (AmbiguousVenueError, DataFileError, TeamNotFoundError,
                         VenueNotFoundError)
from .plotter import ChartPlotter
from .reporter import ReportBuilder


class MenuApp:
    TITLE = "===== IPL MATCH ANALYZER ====="
    ITEMS = (("1", "Dataset overview"), ("2", "Team performance"), ("3", "Toss analysis"),
             ("4", "Venue analysis"), ("5", "Top Player of the Match winners"),
             ("6", "Head-to-head record"), ("7", "Show charts"), ("8", "Save report"), ("0", "Exit"))

    def __init__(self, path="matches.csv"):
        self.dataset = self._load(path)
        self.analyzer = MatchAnalyzer(self.dataset)
        self.handlers = {"1": self.overview, "2": self.teams, "3": self.toss, "4": self.venue,
                         "5": self.players, "6": self.h2h, "7": self.charts, "8": self.save}

    # ---------- start-up ----------
    @staticmethod
    def _load(path):
        while True:
            try:
                return IPLDataset(path).load().clean()
            except DataFileError as err:
                print("Error:", err)
                path = input("Enter path to matches.csv (or q to quit):\n>> ").strip()
                if path.lower() == "q":
                    raise SystemExit("Goodbye.")

    # ---------- helpers ----------
    @staticmethod
    def ask(prompt):
        print(prompt)
        return input(">> ").strip()

    def ask_team(self, prompt):
        while True:
            try:
                return self.analyzer.resolve_team(self.ask(prompt))
            except TeamNotFoundError:
                print("Team not found. Please try again.")

    # ---------- menu actions ----------
    def overview(self):
        o = self.dataset.overview()
        print(f"\nRows: {o['rows']}   Columns: {o['columns']}")
        print(f"\n{'Column':<22}{'Type':<12}{'Missing':>8}")
        for name, dtype, missing in o["schema"]:
            print(f"{name:<22}{dtype:<12}{missing:>8}")
        print("\nSeasons in file:", ", ".join(o["seasons"]))
        print("\nCleaning performed:")
        for line in self.dataset.cleaning_log:
            print(" -", line)

    def teams(self):
        print("\nOption 2: Team performance")
        print(f"{'Team':<30}{'Played':>7}{'Won':>5}{'Win %':>8}")
        for r in self.analyzer.team_table().itertuples():
            print(f"{r.team:<30}{r.played:>7}{r.won:>5}{r.win_pct:>8.2f}")

    def toss(self):
        t = self.analyzer.toss()
        print("\nOption 3: Toss analysis")
        print(f"Matches with a winner      : {t['total']}")
        print(f"Toss winner won the match  : {t['won']}")
        print(f"Toss winner lost the match : {t['lost']}")
        print(f"Toss winner win percentage : {t['pct']:.2f}%")

    def venue(self):
        print("\nOption 4: Venue analysis")
        while True:
            text = self.ask("Enter venue name (or 'list' for all venues):")
            if text.lower() == "list":
                print("\n".join(self.dataset.venues))
                continue
            try:
                v = self.analyzer.venue(self.analyzer.resolve_venue(text))
                break
            except VenueNotFoundError:
                print("Venue not found. Please try again.")
            except AmbiguousVenueError as err:
                print("Be more specific. Matches:\n  " + "\n  ".join(err.options))
        print(f"\nVenue : {v['venue']}")
        print(f"Matches with a winner : {v['total']}")
        print(f"Won batting first     : {v['bat']} ({v['bat_pct']:.2f}%)")
        print(f"Won fielding first    : {v['field']} ({v['field_pct']:.2f}%)")

    def players(self):
        print("\nOption 5: Top 10 Player of the Match winners")
        for i, (name, n) in enumerate(self.analyzer.top_players(), 1):
            print(f"{i:>2}. {name:<25}{n}")

    def h2h(self):
        print("\nOption 6: Head-to-head record")
        a = self.ask_team("Enter first team:")
        b = self.ask_team("Enter second team:")
        if a == b:
            print("Please choose two different teams.")
            return
        r = self.analyzer.head_to_head(a, b)
        print(f"\nMatches played : {r['played']}")
        print(f"{a} won : {r['a_won']}")
        print(f"{b} won : {r['b_won']}")
        print(f"No result : {r['no_result']}")

    def charts(self):
        print("Drawing charts (close the windows to continue)...")
        for p in ChartPlotter(self.analyzer).draw_all():
            print("Saved", p)

    def save(self):
        name = self.ask("Enter file name (e.g. summary.txt or summary.csv):")
        try:
            print("Report saved to", ReportBuilder(self.dataset, self.analyzer).save(name))
        except (OSError, ValueError) as err:
            print("Could not save report:", err)

    # ---------- main loop ----------
    def run(self):
        while True:
            print("\n" + self.TITLE)
            for key, label in self.ITEMS:
                print(f"{key}. {label}")
            try:
                choice = self.ask("Enter your choice:")
            except (EOFError, KeyboardInterrupt):
                choice = "0"
            if choice == "0":
                print("Thank you for using IPL Match Analyzer.")
                return
            if choice in self.handlers:
                self.handlers[choice]()
            else:
                print("Invalid input. Please enter a number from 0 to 8.")
