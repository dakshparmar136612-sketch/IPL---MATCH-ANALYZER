"""ReportBuilder: creates the summary text and saves it to a .txt or .csv file."""
import os


class ReportBuilder:
    def __init__(self, dataset, analyzer):
        self.ds, self.an = dataset, analyzer

    def text(self):
        m = self.ds.matches
        out = ["IPL MATCH ANALYZER - SUMMARY", "=" * 36,
               f"Matches : {len(m)}   Seasons : {int(m['season'].min())}-{int(m['season'].max())}",
               "", "TEAM PERFORMANCE", f"{'Team':<30}{'Played':>7}{'Won':>5}{'Win %':>8}"]
        out += [f"{r.team:<30}{r.played:>7}{r.won:>5}{r.win_pct:>8.2f}"
                for r in self.an.team_table().itertuples()]
        t = self.an.toss()
        out += ["", "TOSS ANALYSIS", f"Matches with a winner : {t['total']}",
                f"Toss winner won       : {t['won']}", f"Toss winner lost      : {t['lost']}",
                f"Toss winner win %     : {t['pct']:.2f}%", "", "VENUES (batting first vs fielding first)"]
        out += [f"{v['venue']:<45} bat {v['bat']:>3} ({v['bat_pct']:5.1f}%) field {v['field']:>3} ({v['field_pct']:5.1f}%)"
                for v in self.an.all_venues()]
        out += ["", "TOP 10 PLAYER OF THE MATCH"]
        out += [f"{i:>2}. {p:<25}{n}" for i, (p, n) in enumerate(self.an.top_players(), 1)]
        return "\n".join(out) + "\n"

    def save(self, filename):
        filename = filename.strip()
        if not filename:
            raise ValueError("File name cannot be empty.")
        if filename.lower().endswith(".csv"):
            self.an.team_table().to_csv(filename, index=False)
        else:
            with open(filename, "w", encoding="utf-8") as fh:
                fh.write(self.text())
        return os.path.abspath(filename)
