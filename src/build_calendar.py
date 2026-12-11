"""Build UC Berkeley academic-period CSVs from Registrar key dates.

Every date from 2020-08-01 to 2027-01-18 gets exactly one label:
instruction, thanksgiving_break, rrr_week, finals, winter_break,
spring_break, summer.
Source: UC Berkeley Office of the Registrar academic calendar PDFs.
"""
import pandas as pd

D = pd.Timestamp
ONE = pd.Timedelta(days=1)

# Key dates per semester, copied from the Registrar PDFs.
FALL = {  # term: (instruction begins, Thanksgiving non-instructional Wed, formal classes end, finals begin, finals end)
    "Fall 2020": ("2020-08-26", "2020-11-25", "2020-12-04", "2020-12-14", "2020-12-18"),
    "Fall 2021": ("2021-08-25", "2021-11-24", "2021-12-03", "2021-12-13", "2021-12-17"),
    "Fall 2022": ("2022-08-24", "2022-11-23", "2022-12-02", "2022-12-12", "2022-12-16"),
    "Fall 2023": ("2023-08-23", "2023-11-22", "2023-12-01", "2023-12-11", "2023-12-15"),
    "Fall 2024": ("2024-08-28", "2024-11-27", "2024-12-06", "2024-12-16", "2024-12-20"),
    "Fall 2025": ("2025-08-27", "2025-11-26", "2025-12-05", "2025-12-15", "2025-12-19"),
    "Fall 2026": ("2026-08-26", "2026-11-25", "2026-12-04", "2026-12-14", "2026-12-18"),
}
SPRING = {  # term: (instruction begins, recess Monday, last weekday off incl. Cesar Chavez holiday, formal classes end, finals begin, finals end)
    "Spring 2021": ("2021-01-19", "2021-03-22", "2021-03-26", "2021-04-30", "2021-05-10", "2021-05-14"),
    "Spring 2022": ("2022-01-18", "2022-03-21", "2022-03-25", "2022-04-29", "2022-05-09", "2022-05-13"),
    "Spring 2023": ("2023-01-17", "2023-03-27", "2023-03-31", "2023-04-28", "2023-05-08", "2023-05-12"),
    "Spring 2024": ("2024-01-16", "2024-03-25", "2024-03-29", "2024-04-26", "2024-05-06", "2024-05-10"),
    "Spring 2025": ("2025-01-21", "2025-03-24", "2025-03-28", "2025-05-02", "2025-05-12", "2025-05-16"),
    "Spring 2026": ("2026-01-20", "2026-03-23", "2026-03-27", "2026-05-01", "2026-05-11", "2026-05-15"),
}
SPRING_2027_INSTRUCTION = D("2027-01-19")
START = D("2020-08-01")

rows = []
def add(start, end, period, term):
    rows.append({"start_date": start.date(), "end_date": end.date(), "period": period, "term": term})

fall = {k: [D(x) for x in v] for k, v in FALL.items()}
spring = {k: [D(x) for x in v] for k, v in SPRING.items()}
fall_terms, spring_terms = list(fall), list(spring)

add(START, fall["Fall 2020"][0] - ONE, "summer", "Summer 2020")
for i, f in enumerate(fall_terms):
    instr, thx, cls_end, fin_start, fin_end = fall[f]
    add(instr, thx - ONE, "instruction", f)
    add(thx, thx + 4 * ONE, "thanksgiving_break", f)            # Wed-Sun
    add(thx + 5 * ONE, cls_end, "instruction", f)
    add(cls_end + ONE, fin_start - ONE, "rrr_week", f)            # Sat after classes end - Sun before finals
    add(fin_start, fin_end, "finals", f)
    nxt = spring[spring_terms[i]][0] if i < len(spring_terms) else SPRING_2027_INSTRUCTION
    add(fin_end + ONE, nxt - ONE, "winter_break", f)
    if i < len(spring_terms):
        s = spring_terms[i]
        instr, rec_mon, rec_last, cls_end, fin_start, fin_end = spring[s]
        add(instr, rec_mon - 3 * ONE, "instruction", s)          # through Friday before recess
        add(rec_mon - 2 * ONE, rec_mon + 6 * ONE, "spring_break", s)  # Sat before - Sun after
        add(rec_mon + 7 * ONE, cls_end, "instruction", s)
        add(cls_end + ONE, fin_start - ONE, "rrr_week", s)
        add(fin_start, fin_end, "finals", s)
        add(fin_end + ONE, fall[fall_terms[i + 1]][0] - ONE, "summer", f"Summer {fin_end.year}")

periods = pd.DataFrame(rows)
periods.to_csv("uc_berkeley_academic_periods.csv", index=False)

# Expand to one row per date and check coverage has no gaps or overlaps.
daily = pd.concat(
    pd.DataFrame({"date": pd.date_range(r.start_date, r.end_date), "period": r.period, "term": r.term})
    for r in periods.itertuples()
)
full = pd.date_range(START, SPRING_2027_INSTRUCTION - ONE)
assert len(daily) == len(full) and (daily["date"].values == full.values).all(), "gap or overlap"
daily["date"] = daily["date"].dt.date
daily.to_csv("uc_berkeley_academic_calendar_daily.csv", index=False)
print(periods.to_string())
print(daily["period"].value_counts())
