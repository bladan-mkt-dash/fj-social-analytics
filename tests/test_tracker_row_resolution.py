"""Tests for label-based Monthly Tracker row resolution (Meta organic trends)."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest import mock

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

import meta_organic_trends_data as meta_data  # noqa: E402


def _build_live_2026_col_c() -> list[str]:
    """Exact post-split Column C labels from the 2026 Monthly Tracker (rows 1..275)."""
    rows: dict[int, str] = {
        2: "--  FIVE JOURNEYS & W. Trubow  --",
        3: "MONTHLY STATS TRACKER",
        7: "Facebook\n5 Journeys",
        8: "Total Contents Published",
        9: "Total Posts and Stories",
        10: "Total Reels",
        11: "Total # of Views",
        12: "    Organic Views",
        13: "    Paid Views",
        14: "Total # of Viewers",
        15: "    Organic Viewers",
        16: "    Paid Viewers",
        17: "Total # of Interactions",
        18: "    Organic Interactions",
        19: "    Paid Interactions",
        20: "Total # of Link Clicks",
        21: "    Organic Link Clicks",
        22: "    Paid Link Clicks",
        23: "Total # of Visits",
        24: "    Organic Visits",
        25: "    Paid Visits",
        26: "Total # of New Followers",
        27: "Total # of Facebook Followers",
        29: "Facebook\nW. Trubow",
        51: "Instagram\n5 Journeys",
        52: "Total Contents Published",
        53: "Total Posts and Stories",
        54: "Total Reels",
        55: "Total # of Views",
        56: "    Organic Views",
        57: "    Paid Views",
        58: "Total # of Reach",
        59: "    Organic Reach",
        60: "    Paid Reach",
        61: "Total # of Interactions",
        62: "    Organic Interactions",
        63: "    Paid Interactions",
        64: "Total # of Link Clicks",
        65: "    Organic Link Clicks",
        66: "    Paid Link Clicks",
        67: "Total # of Visits",
        68: "    Organic Visits",
        69: "    Paid Visits",
        70: "Total # of New Followers",
        71: "Total # of Instagram Followers",
        73: "Instagram\nW. Trubow",
        74: "Total Contents Published",
        75: "Total Posts and Stories",
        76: "Total Reels",
        77: "Total # of Views",
        78: "    Organic Views",
        79: "    Paid Views",
        80: "Total # of Reach",
        81: "    Organic Reach",
        82: "    Paid Reach",
        83: "Total # of Interactions",
        84: "    Organic Interactions",
        85: "    Paid Interactions",
        86: "Total # of Link Clicks",
        87: "    Organic Link Clicks",
        88: "    Paid Link Clicks",
        89: "Total # of Visits",
        90: "    Organic Visits",
        91: "    Paid Visits",
        92: "Total # of New Followers",
        93: "Total # of Instagram Followers",
        95: "Youtube - FJ\nShare knowledge and be domain expert.",
        96: "# of Video Published",
        97: "Total # of Views",
        98: "Total # of Engaged Views",
        99: "Total # of Likes",
        100: "# New Subscriber",
        122: "5J Website\n",
        123: "# Unique Pageviews",
        124: "# Users",
        125: "# Sessions",
        126: "# Sessions per user",
        127: "# Views per session",
        128: "# Scrolled users",
        129: "Average Session Duration",
        130: "Bounce Rate",
        131: "Traffic Sources (sessions):",
        132: "    - Organic Search",
        133: "    - Direct",
        134: "    - Display",
        135: "    - Cross-network",
        136: "    - Email",
        137: "    - Referral (off-site SEO)",
        138: "    - Paid Social",
        139: "    - Organic Social",
        140: "    - Paid Search",
        141: "    - Paid & Organic Other",
        147: "5J Blog\n",
        148: "# of Blogs Published",
        149: "# Pageviews",
        150: "# Users",
        151: "# Sessions",
        152: "# Views per user",
        153: "Average Session Duration",
        154: "Bounce Rate (%)",
        186: "FJ E-Commerce (Supplements)\n",
        187: "# 5J eShop Home Page Views",
        188: "# 5J eShop Home Unique Users",
        189: "# 5J Check Out Views",
        190: "# 5J Check Out Users",
        191: "Average Time On Page",
        192: "Bounce Rate",
        193: "Gross Sales",
        194: "# Items purchased",
        195: "# of Orders",
        196: "# Net Sales",
        197: "Average net order vale",
        198: "# Items per order",
        199: "# Orders refunded",
        200: "Refunded amount",
        224: "Boston",
        225: "New Standard Members",
        226: "New Silver Members",
        227: "New Gold Members",
        228: "New Platinum Members",
        229: "TOTAL New Members (Boston)",
        230: "Average per week (Boston)",
        232: "Newton",
        233: "New Standard Members",
        234: "New Silver Members",
        235: "New Gold Members",
        236: "New Platinum Members",
        237: "Total New Members (Newton)",
        238: "Average per weeek (Newton)",
        241: "Both Locations",
        242: "New Standard Members",
        243: "New Silver Members",
        244: "New Gold Members",
        245: "New Platinum Members",
        247: "GRAND TOTAL New Members",
        257: "Channels & Spend",
        271: "Google Business Profile",
        272: "Boston calls",
        273: "Boston directions",
        274: "Newton calls",
        275: "Newton directions",
    }
    max_r = max(rows)
    return [rows.get(i, "") for i in range(1, max_r + 1)]


def _col_c_to_c_s_grid(
    col_c: list[str], jan_values: dict[int, str] | None = None
) -> list[list[object]]:
    """Build a C1:S... grid where index 0 is Col C and index 5 is Col H (Jan)."""
    jan_values = jan_values or {}
    grid: list[list[object]] = []
    for row_num, label in enumerate(col_c, start=1):
        row: list[object] = [label, "", "", "", "", jan_values.get(row_num, "")]
        grid.append(row)
    return grid


class TestMetaOrganicRowResolution(unittest.TestCase):
    def test_2026_exact_fb_and_ig_rows_with_organic_paid_subrows(self) -> None:
        col_c = _build_live_2026_col_c()
        grid = _col_c_to_c_s_grid(col_c)

        fb = meta_data.resolve_platform_rows(
            grid, year=2026, platform="Facebook", spec=meta_data.FB_LABEL_SPECS[2026]
        )
        ig = meta_data.resolve_platform_rows(
            grid, year=2026, platform="Instagram", spec=meta_data.IG_LABEL_SPECS[2026]
        )

        self.assertEqual(
            fb,
            meta_data.PlatformRows(
                views=11,
                reach=14,
                followers=27,
                interactions=17,
                link_clicks=20,
                visits=23,
                new_followers=26,
            ),
        )
        self.assertEqual(
            ig,
            meta_data.PlatformRows(
                views=55,
                reach=58,
                followers=71,
                interactions=61,
                link_clicks=64,
                visits=67,
                new_followers=70,
            ),
        )

    def test_load_platform_year_reads_total_rows_not_organic_paid_subrows(self) -> None:
        col_c = _build_live_2026_col_c()
        jan_vals = {
            11: "1000",
            12: "999999",  # Organic Views decoy
            13: "888888",  # Paid Views decoy
            14: "500",
            17: "40",
            20: "10",
            23: "25",
            26: "5",
            27: "2000",
            55: "3000",
            56: "777777",  # Organic Views decoy
            58: "1500",
            61: "90",
            64: "12",
            67: "60",
            70: "15",
            71: "4000",
        }
        grid = _col_c_to_c_s_grid(col_c, jan_vals)

        fb_rows = meta_data.resolve_platform_rows(
            grid, year=2026, platform="Facebook", spec=meta_data.FB_LABEL_SPECS[2026]
        )
        ig_rows = meta_data.resolve_platform_rows(
            grid, year=2026, platform="Instagram", spec=meta_data.IG_LABEL_SPECS[2026]
        )
        fb_recs = meta_data._load_platform_year(
            year=2026, grid=grid, rows=fb_rows, platform="Facebook"
        )
        ig_recs = meta_data._load_platform_year(
            year=2026, grid=grid, rows=ig_rows, platform="Instagram"
        )

        self.assertEqual(len(fb_recs), 1)
        self.assertEqual(fb_recs[0]["views"], 1000.0)
        self.assertEqual(fb_recs[0]["reach"], 500.0)
        self.assertEqual(fb_recs[0]["followers"], 2000.0)
        self.assertEqual(len(ig_recs), 1)
        self.assertEqual(ig_recs[0]["views"], 3000.0)
        self.assertEqual(ig_recs[0]["reach"], 1500.0)
        self.assertEqual(ig_recs[0]["followers"], 4000.0)

    def test_2023_2024_2025_resolution(self) -> None:
        col_c_2025 = [""] * 40
        col_c_2025[6] = "Facebook\n5 Journeys"
        col_c_2025[8] = "# of Views"
        col_c_2025[9] = "# of 5J FB Page Visits"
        col_c_2025[10] = "# of Link Clicks"
        col_c_2025[11] = "# of Page Followers"
        col_c_2025[12] = "# of People Reached"
        col_c_2025[13] = "# New followers"
        col_c_2025[14] = "# Content Interactions"
        col_c_2025[25] = "Instagram\n5 Journeys"
        col_c_2025[27] = "# Reach"
        col_c_2025[28] = "# of Profile Visits"
        col_c_2025[29] = "# of Followers"
        col_c_2025[30] = "# of views"
        col_c_2025[31] = "# Growth in followers"
        col_c_2025[32] = "# Content Interactions"
        col_c_2025[33] = "# Link Clicks"

        grid_2025 = _col_c_to_c_s_grid(col_c_2025)
        self.assertEqual(
            meta_data.resolve_platform_rows(
                grid_2025, year=2025, platform="Facebook", spec=meta_data.FB_LABEL_SPECS[2025]
            ),
            meta_data.FB_ROWS[2025],
        )
        self.assertEqual(
            meta_data.resolve_platform_rows(
                grid_2025, year=2025, platform="Instagram", spec=meta_data.IG_LABEL_SPECS[2025]
            ),
            meta_data.IG_ROWS[2025],
        )

    def test_survives_arbitrary_inserted_rows(self) -> None:
        col_c = _build_live_2026_col_c()
        # Insert 5 rows before FB 5J and 11 rows before IG 5J.
        shifted = ([""] * 5) + col_c[:40] + (["    Extra Subrow"] * 11) + col_c[40:]
        grid = _col_c_to_c_s_grid(shifted)

        fb = meta_data.resolve_platform_rows(
            grid, year=2026, platform="Facebook", spec=meta_data.FB_LABEL_SPECS[2026]
        )
        ig = meta_data.resolve_platform_rows(
            grid, year=2026, platform="Instagram", spec=meta_data.IG_LABEL_SPECS[2026]
        )

        self.assertEqual(fb.views, 16)
        self.assertEqual(fb.followers, 32)
        self.assertEqual(ig.views, 71)
        self.assertEqual(ig.followers, 87)

    def test_rejects_indented_subrow_when_top_level_missing(self) -> None:
        col_c = _build_live_2026_col_c()
        # Replace top-level 'Total # of Views' with an indented 'Total # of Views'
        col_c[10] = "    Total # of Views"
        grid = _col_c_to_c_s_grid(col_c)
        with self.assertRaises(meta_data.TrackerSchemaError):
            meta_data.resolve_platform_rows(
                grid, year=2026, platform="Facebook", spec=meta_data.FB_LABEL_SPECS[2026]
            )

    def test_load_meta_organic_trends_propagates_schema_error(self) -> None:
        with mock.patch.object(
            meta_data,
            "load_meta_organic_trends_from_sheets",
            side_effect=meta_data.TrackerSchemaError("missing Total # of Views"),
        ):
            with self.assertRaises(meta_data.TrackerSchemaError):
                meta_data.load_meta_organic_trends(years=(2026,))


    def test_fails_loudly_when_section_missing(self) -> None:
        col_c = [lbl for lbl in _build_live_2026_col_c()]
        col_c[6] = ""  # blank the "Facebook\n5 Journeys" header
        grid = _col_c_to_c_s_grid(col_c)
        with self.assertRaises(meta_data.TrackerSchemaError):
            meta_data.resolve_platform_rows(
                grid, year=2026, platform="Facebook", spec=meta_data.FB_LABEL_SPECS[2026]
            )

    def test_fails_loudly_on_ambiguous_label(self) -> None:
        col_c = _build_live_2026_col_c()
        col_c[12] = "Total # of Views"  # duplicate top-level label inside FB 5J block
        grid = _col_c_to_c_s_grid(col_c)
        with self.assertRaises(meta_data.TrackerSchemaError):
            meta_data.resolve_platform_rows(
                grid, year=2026, platform="Facebook", spec=meta_data.FB_LABEL_SPECS[2026]
            )

    def test_fetch_year_grid_reads_expanded_c1_s200_range(self) -> None:
        sheets = mock.MagicMock()
        values = sheets.spreadsheets.return_value.values.return_value
        values.get.return_value.execute.return_value = {"values": [["x"]]}
        out = meta_data._fetch_year_grid(sheets, "sheet-id")
        self.assertEqual(out, [["x"]])
        values.get.assert_called_once_with(
            spreadsheetId="sheet-id", range="'Monthly Tracker'!C1:S200"
        )
