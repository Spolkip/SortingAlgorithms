"""Export sort-run statistics to CSV."""
import csv
from datetime import datetime


class StatsExporter:
    FIELDS = (
        "timestamp", "algorithm", "order", "array_size",
        "time_s", "comparisons", "swaps", "accesses",
    )

    def __init__(self):
        self.history: list[dict] = []

    def record(self, algorithm, order, array_size,
               time_s, comparisons, swaps, accesses):
        self.history.append({
            "timestamp"  : datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "algorithm"  : algorithm,
            "order"      : order,
            "array_size" : array_size,
            "time_s"     : round(time_s, 6),
            "comparisons": comparisons,
            "swaps"      : swaps,
            "accesses"   : accesses,
        })

    def export_csv(self, filepath: str) -> bool:
        """Write all history rows to *filepath*. Returns True on success."""
        if not self.history:
            return False
        with open(filepath, "w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=self.FIELDS)
            writer.writeheader()
            writer.writerows(self.history)
        return True

    def clear(self):
        self.history.clear()

    def __len__(self):
        return len(self.history)
