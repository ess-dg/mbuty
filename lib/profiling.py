"""Cumulative phase timing for the MBUTY pipeline."""

from collections import defaultdict
from contextlib import contextmanager
from time import perf_counter


class PhaseProfiler:
    def __init__(self) -> None:
        self._totals: dict[str, list[float | int]] = defaultdict(lambda: [0.0, 0])

    @contextmanager
    def measure(self, label: str):
        started = perf_counter()
        try:
            yield
        finally:
            self.record(label, perf_counter() - started)

    def record(self, label: str, duration: float, calls: int = 1) -> None:
        total = self._totals[label]
        total[0] += duration
        total[1] += calls

    def report(self) -> None:
        if not self._totals:
            return

        sections = defaultdict(list)
        for label, (duration, calls) in self._totals.items():
            path = [part.strip() for part in label.split(" / ")]
            sections[path[0]].append((path[1:], duration, calls))

        print("\nMBUTY profiling (cumulative seconds; slowest sections first):")
        print("Indented rows are subsections. Parent and child timings overlap.")
        section_order = sorted(
            sections,
            key=lambda section: max(row[1] for row in sections[section]),
            reverse=True
        )
        for section in section_order:
            print(f"\n{section}")
            rows = sorted(sections[section], key=lambda row: row[1], reverse=True)
            for path, duration, calls in rows:
                depth = max(1, len(path))
                label = " / ".join(path) if path else "(total)"
                indent = "\t" * depth
                print(f"{indent}{duration:10.3f} s  {calls:>7} calls  {label}")
