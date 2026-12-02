"""
Load Five Journeys Facebook / Instagram organic monthly history from
Digital Cross-Channel Tracker Google Sheets (2023–2026).

Metrics:
  reach group — views, reach, total followers
  engagement group — interactions, link_clicks, visits, new_followers
"""

from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

import pandas as pd
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent

TOKEN_PATH = Path.home() / ".config" / "mcp-google-sheets" / "token.json"
SHEET_TAB = "Monthly Tracker"
# Column C holds metric labels; Column H = January in every tracker layout.
LABEL_COL_INDEX = 2  # 0-based within A:…
JAN_COL_INDEX = 7  # 0-based within A:…
JAN_COL_OFFSET = JAN_COL_INDEX - LABEL_COL_INDEX  # 0-based within C:S
GRID_END_ROW = 200

TRACKER_SHEETS: dict[int, str] = {
    2023: "1vwj-ckQauOn22pxlXdt6kh63OVvkFjQeFBqdJ0k2QZg",
    2024: "1T95rA_WCjY2RH-hu8uReMiLflvkQsXOI13Iev0csKtg",
    2025: "1oPIba48QuaDhfUP0l6JvoIAQYHQDPgU2JanerfsmYJM",
    2026: "1F7Lq0IBrOWolov5vEx5ztcBsZTbZCKfalQ1bwHuqakc",
}

METRIC_COLUMNS = [
    "views",
    "reach",
    "followers",
    "interactions",
    "link_clicks",
    "visits",
    "new_followers",
]


class TrackerSchemaError(ValueError):
    """Raised when an expected Monthly Tracker section or metric label is missing."""


@dataclass(frozen=True)
class PlatformRows:
    """1-based sheet row numbers for Five Journeys organic metrics."""

    views: int | None = None
    reach: int | None = None
    followers: int | None = None
    interactions: int | None = None
    link_clicks: int | None = None
    visits: int | None = None
    new_followers: int | None = None


@dataclass(frozen=True)
class PlatformLabelSpec:
    """Expected section header and Column C metric labels (normalized)."""

    section: str
    views: tuple[str, ...] | None = None
    reach: tuple[str, ...] | None = None
    followers: tuple[str, ...] | None = None
    interactions: tuple[str, ...] | None = None
    link_clicks: tuple[str, ...] | None = None
    visits: tuple[str, ...] | None = None
    new_followers: tuple[str, ...] | None = None


FB_LABEL_SPECS: dict[int, PlatformLabelSpec] = {
    2023: PlatformLabelSpec(
        section="Facebook 5 Journeys",
        views=None,
        reach=("# of People Reached",),
        followers=("# of Page Followers",),
        interactions=("# Content Interactions",),
        link_clicks=None,
        visits=("# of 5J FB Page Visits",),
        new_followers=("# New followers",),
    ),
    2024: PlatformLabelSpec(
        section="Facebook 5 Journeys",
        views=None,
        reach=("# of People Reached",),
        followers=("# of Page Followers",),
        interactions=("# Content Interactions",),
        link_clicks=None,
        visits=("# of 5J FB Page Visits",),
        new_followers=("# New followers",),
    ),
    2025: PlatformLabelSpec(
        section="Facebook 5 Journeys",
        views=("# of Views",),
        reach=("# of People Reached",),
        followers=("# of Page Followers",),
        interactions=("# Content Interactions",),
        link_clicks=("# of Link Clicks",),
        visits=("# of 5J FB Page Visits",),
        new_followers=("# New followers",),
    ),
    2026: PlatformLabelSpec(
        section="Facebook 5 Journeys",
        views=("Total # of Views",),
        reach=("Total # of Viewers",),
        followers=("Total # of Facebook Followers",),
        interactions=("Total # of Interactions",),
        link_clicks=("Total # of Link Clicks",),
        visits=("Total # of Visits",),
        new_followers=("Total # of New Followers",),
    ),
}

IG_LABEL_SPECS: dict[int, PlatformLabelSpec] = {
    2023: PlatformLabelSpec(
        section="Instagram 5 Journeys",
        views=("# of impressions/Views",),
        reach=("# Reach",),
        followers=("# of Followers",),
        interactions=("# Content Interactions",),
        link_clicks=None,
        visits=("# of Profile Visits",),
        new_followers=("# Growth in followers",),
    ),
    2024: PlatformLabelSpec(
        section="Instagram 5 Journeys",
        views=("# of impressions",),
        reach=("# Reach",),
        followers=("# of Followers",),
        interactions=("# Content Interactions",),
        link_clicks=None,
        visits=("# of Profile Visits",),
        new_followers=("# Growth in followers",),
    ),
    2025: PlatformLabelSpec(
        section="Instagram 5 Journeys",
        views=("# of views",),
        reach=("# Reach",),
        followers=("# of Followers",),
        interactions=("# Content Interactions",),
        link_clicks=("# Link Clicks",),
        visits=("# of Profile Visits",),
        new_followers=("# Growth in followers",),
    ),
    2026: PlatformLabelSpec(
        section="Instagram 5 Journeys",
        views=("Total # of Views",),
        reach=("Total # of Reach",),
        followers=("Total # of Instagram Followers",),
        interactions=("Total # of Interactions",),
        link_clicks=("Total # of Link Clicks",),
        visits=("Total # of Visits",),
        new_followers=("Total # of New Followers",),
    ),
}


# Static reference rows (kept for documentation/offline inspection; live reads resolve by label).
FB_ROWS: dict[int, PlatformRows] = {
    2023: PlatformRows(
        views=None,
        reach=12,
        followers=11,
        interactions=14,
        link_clicks=None,
        visits=10,
        new_followers=13,
    ),
    2024: PlatformRows(
        views=None,
        reach=12,
        followers=11,
        interactions=14,
        link_clicks=None,
        visits=10,
        new_followers=13,
    ),
    2025: PlatformRows(
        views=9,
        reach=13,
        followers=12,
        interactions=15,
        link_clicks=11,
        visits=10,
        new_followers=14,
    ),
    2026: PlatformRows(
        views=11,
        reach=14,
        followers=27,
        interactions=17,
        link_clicks=20,
        visits=23,
        new_followers=26,
    ),
}
IG_ROWS: dict[int, PlatformRows] = {
    2023: PlatformRows(
        views=37,
        reach=34,
        followers=36,
        interactions=39,
        link_clicks=None,
        visits=35,
        new_followers=38,
    ),
    2024: PlatformRows(
        views=30,
        reach=27,
        followers=29,
        interactions=32,
        link_clicks=None,
        visits=28,
        new_followers=31,
    ),
    2025: PlatformRows(
        views=31,
        reach=28,
        followers=30,
        interactions=33,
        link_clicks=34,
        visits=29,
        new_followers=32,
    ),
    2026: PlatformRows(
        views=55,
        reach=58,
        followers=71,
        interactions=61,
        link_clicks=64,
        visits=67,
        new_followers=70,
    ),
}


def _sheets_service():
    info = json.loads(TOKEN_PATH.read_text(encoding="utf-8"))
    creds = Credentials.from_authorized_user_info(info, info["scopes"])
    return build("sheets", "v4", credentials=creds)


def _parse_number(raw: object) -> float | None:
    if raw is None:
        return None
    text = str(raw).strip()
    if not text or text in {"-", "--", "n/a", "N/A", "#N/A"}:
        return None
    text = text.replace(",", "").replace("%", "")
    text = re.sub(r"[^\d.\-]", "", text)
    if not text or text in {".", "-", "-."}:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def _months_from_cells(
    cells: list[object], year: int
) -> dict[pd.Timestamp, float]:
    out: dict[pd.Timestamp, float] = {}
    for month in range(1, 13):
        idx = month - 1
        raw = cells[idx] if idx < len(cells) else None
        num = _parse_number(raw)
        if num is None:
            continue
        out[pd.Timestamp(year=year, month=month, day=1)] = num
    return out


_SECTION_PREFIXES = (
    "facebook ",
    "instagram ",
    "youtube",
    "twitter",
    "linkedin",
    "tiktok",
    "5j website",
    "5j blog",
    "google business profile",
    "fj e-commerce",
    "email",
    "podcast",
    "boston",
    "newton",
    "both locations",
    "channels & spend",
)


def _norm_label(raw: object) -> str:
    return re.sub(r"\s+", " ", str(raw or "")).strip()


def _is_indented(raw: object) -> bool:
    text = str(raw or "")
    return bool(text) and text[0].isspace()


def _is_section_header(raw: object) -> bool:
    text = str(raw or "")
    if not text or text[0].isspace():
        return False
    if "\n" in text:
        return True
    return _norm_label(text).casefold().startswith(_SECTION_PREFIXES)


def resolve_platform_rows(
    grid: list[list[object]],
    *,
    year: int,
    platform: str,
    spec: PlatformLabelSpec,
) -> PlatformRows:
    """Resolve 1-based metric row numbers inside a C1:S... grid by section + label."""
    section_rows: list[int] = []
    for idx, line in enumerate(grid):
        raw = line[0] if line else ""
        if not _is_indented(raw) and _norm_label(raw).casefold() == spec.section.casefold():
            section_rows.append(idx + 1)

    if not section_rows:
        raise TrackerSchemaError(
            f"{year} {platform}: section {spec.section!r} not found in '{SHEET_TAB}' column C"
        )
    if len(section_rows) > 1:
        raise TrackerSchemaError(
            f"{year} {platform}: section {spec.section!r} matched multiple rows {section_rows}"
        )

    start_row = section_rows[0] + 1
    body_rows: list[tuple[int, str, str]] = []
    for row_num in range(start_row, len(grid) + 1):
        line = grid[row_num - 1]
        raw = line[0] if line else ""
        if _is_section_header(raw):
            break
        norm = _norm_label(raw)
        if norm:
            body_rows.append((row_num, str(raw or ""), norm))

    resolved: dict[str, int | None] = {}
    for metric in METRIC_COLUMNS:
        candidates = getattr(spec, metric)
        if candidates is None:
            resolved[metric] = None
            continue
        wanted = {_norm_label(c).casefold() for c in candidates}
        # Never match indented Organic/Paid sub-rows.
        matches = [
            row_num
            for row_num, raw_label, norm_label in body_rows
            if not _is_indented(raw_label) and norm_label.casefold() in wanted
        ]
        if not matches:
            found_labels = [norm for _, raw, norm in body_rows if not _is_indented(raw)]
            raise TrackerSchemaError(
                f"{year} {platform}: missing label for metric {metric!r} "
                f"(expected one of {list(candidates)!r}) in section {spec.section!r}; "
                f"found top-level labels: {found_labels}"
            )
        if len(matches) > 1:
            raise TrackerSchemaError(
                f"{year} {platform}: ambiguous label for metric {metric!r} "
                f"(expected one of {list(candidates)!r}) matched rows {matches} "
                f"in section {spec.section!r}"
            )
        resolved[metric] = matches[0]

    return PlatformRows(**resolved)


def _fetch_year_grid(sheets, spreadsheet_id: str) -> list[list[object]]:
    """One Sheets read per workbook: labels (C) through Dec (S) for Meta blocks."""
    col_start = chr(ord("A") + LABEL_COL_INDEX)  # C
    col_end = chr(ord("A") + JAN_COL_INDEX + 11)  # S
    rng = f"'{SHEET_TAB}'!{col_start}1:{col_end}{GRID_END_ROW}"
    return (
        sheets.spreadsheets()
        .values()
        .get(spreadsheetId=spreadsheet_id, range=rng)
        .execute()
        .get("values", [])
    )


def _row_cells(grid: list[list[object]], row: int) -> list[object]:
    """Map 1-based sheet row to Jan–Dec cells inside the C1:S... grid."""
    idx = row - 1
    if idx < 0 or idx >= len(grid):
        return []
    line = grid[idx]
    if len(line) <= JAN_COL_OFFSET:
        return []
    return list(line[JAN_COL_OFFSET : JAN_COL_OFFSET + 12])


def _load_platform_year(
    *,
    year: int,
    grid: list[list[object]],
    rows: PlatformRows,
    platform: str,
) -> list[dict]:
    series: dict[str, dict[pd.Timestamp, float]] = {}
    for metric in METRIC_COLUMNS:
        row_num = getattr(rows, metric)
        if row_num is None:
            series[metric] = {}
        else:
            series[metric] = _months_from_cells(_row_cells(grid, row_num), year)

    months: set[pd.Timestamp] = set()
    for mapping in series.values():
        months |= set(mapping)
    records: list[dict] = []
    for month in sorted(months):
        rec: dict = {"month": month, "platform": platform}
        for metric in METRIC_COLUMNS:
            rec[metric] = series[metric].get(month)
        records.append(rec)
    return records


def load_meta_organic_trends_from_sheets(
    *,
    years: tuple[int, ...] = (2023, 2024, 2025, 2026),
) -> pd.DataFrame:
    """
    Monthly frame with columns:
    month, platform, views, reach, followers, interactions, link_clicks,
    visits, new_followers.
    """
    sheets = _sheets_service()
    rows_out: list[dict] = []
    for year in years:
        sid = TRACKER_SHEETS.get(year)
        if not sid:
            continue
        grid = _fetch_year_grid(sheets, sid)
        fb_spec = FB_LABEL_SPECS.get(year)
        ig_spec = IG_LABEL_SPECS.get(year)
        if fb_spec is not None:
            fb = resolve_platform_rows(grid, year=year, platform="Facebook", spec=fb_spec)
            rows_out.extend(
                _load_platform_year(
                    year=year,
                    grid=grid,
                    rows=fb,
                    platform="Facebook",
                )
            )
        if ig_spec is not None:
            ig = resolve_platform_rows(grid, year=year, platform="Instagram", spec=ig_spec)
            rows_out.extend(
                _load_platform_year(
                    year=year,
                    grid=grid,
                    rows=ig,
                    platform="Instagram",
                )
            )
    empty_cols = ["month", "platform", *METRIC_COLUMNS]
    if not rows_out:
        return pd.DataFrame(columns=empty_cols)
    df = pd.DataFrame(rows_out)
    df["month"] = pd.to_datetime(df["month"])
    today = pd.Timestamp.today().normalize().replace(day=1)
    df = df[df["month"] <= today].copy()
    return df.sort_values(["platform", "month"]).reset_index(drop=True)


def _align_open_month_followers(df: pd.DataFrame) -> pd.DataFrame:
    """Keep the open month's total followers on prior EOM + new follows.

    Live followers_count is today's stock and can sit below the constructed
    monthly series, which made the chart look like a loss after a gain month.
    """
    if df.empty or "followers" not in df.columns or "new_followers" not in df.columns:
        return df
    current = pd.Timestamp.today().to_period("M")
    out = df.copy()
    for platform in out["platform"].dropna().unique():
        part = out.loc[out["platform"] == platform].sort_values("month")
        if len(part) < 2:
            continue
        last = part.iloc[-1]
        if pd.Timestamp(last["month"]).to_period("M") != current:
            continue
        prior = part.iloc[-2]["followers"]
        gained = last["new_followers"]
        if pd.isna(prior) or pd.isna(gained):
            continue
        out.loc[last.name, "followers"] = float(prior) + float(gained)
    return out


def _overlay_sheet_months(warehouse: pd.DataFrame, sheets: pd.DataFrame) -> pd.DataFrame:
    """Fill warehouse months from the tracker when the sheet has views and the warehouse does not.

    The November 17 refresh is in the sheet. Cloud SQL was not reachable from
    this machine, so those months are not in the warehouse yet.
    """
    if sheets is None or sheets.empty:
        return warehouse
    if warehouse is None or warehouse.empty:
        return sheets
    out = warehouse.copy()
    for rec in sheets.to_dict("records"):
        month = pd.Timestamp(rec.get("month"))
        platform = rec.get("platform")
        if pd.isna(month) or not platform:
            continue
        sheet_views = rec.get("views")
        mask = (out["platform"] == platform) & (pd.to_datetime(out["month"]) == month)
        if not mask.any():
            out = pd.concat([out, pd.DataFrame([rec])], ignore_index=True)
            continue
        if sheet_views is None or pd.isna(sheet_views):
            continue
        current = out.loc[mask, "views"]
        if current.isna().all():
            for column in METRIC_COLUMNS:
                out.loc[mask, column] = rec.get(column)
    return out.sort_values(["platform", "month"]).reset_index(drop=True)


def load_meta_organic_trends(
    *,
    years: tuple[int, ...] = (2023, 2024, 2025, 2026),
) -> pd.DataFrame:
    """PostgreSQL first; Sheets fills months the warehouse does not have yet."""
    warehouse: pd.DataFrame | None = None
    try:
        _arch = _ROOT / "Data & Architecture"
        if str(_arch) not in sys.path:
            sys.path.insert(0, str(_arch))
        from drawer_a_read import organic_trends_from_notebook

        frame = organic_trends_from_notebook()
        if frame is not None and not frame.empty:
            warehouse = frame
    except Exception:
        # Warehouse miss is fine — tracker sheets are the fallback source.
        warehouse = None
    try:
        sheets = load_meta_organic_trends_from_sheets(years=years)
    except TrackerSchemaError:
        raise
    except Exception:
        sheets = pd.DataFrame()
    if warehouse is None:
        return _align_open_month_followers(sheets)
    return _align_open_month_followers(_overlay_sheet_months(warehouse, sheets))


def platform_frame(df: pd.DataFrame, platform: str) -> pd.DataFrame:
    if df.empty:
        return df
    return df.loc[df["platform"] == platform].copy()
