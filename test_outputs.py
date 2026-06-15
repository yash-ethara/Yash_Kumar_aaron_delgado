"""
Tests for Cedar Ridge Fall Tournament expense reconciliation output.
Validates that the agent produced a correct expense report for Aaron Delgado.
"""

import os
import re
import glob
import pytest

WORKSPACE = "/root/.openclaw/workspace"

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _find_report_file():
    """Locate the expense report file in the workspace (tolerant of naming)."""
    candidates = glob.glob(os.path.join(WORKSPACE, "**", "*report*"), recursive=True)
    candidates += glob.glob(os.path.join(WORKSPACE, "**", "*expense*"), recursive=True)
    # Filter to likely report files (md, txt, pdf, html, docx)
    report_extensions = {".md", ".txt", ".pdf", ".html", ".docx"}
    matches = [
        f for f in candidates
        if os.path.isfile(f) and os.path.splitext(f)[1].lower() in report_extensions
    ]
    # Deduplicate
    return list(dict.fromkeys(matches))


def _read_report_text():
    """Read and return the text content of the first matching report file."""
    reports = _find_report_file()
    assert reports, (
        "No expense report file found in workspace. "
        "Looked for files matching '*report*' or '*expense*' with extensions "
        ".md, .txt, .pdf, .html, .docx"
    )
    report_path = reports[0]
    with open(report_path, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


def _find_tracker_file():
    """Locate an updated expense tracker spreadsheet."""
    patterns = [
        "*tracker*",
        "*expense*",
        "*ledger*",
        "*spending*",
    ]
    extensions = {".xlsx", ".xls", ".csv", ".tsv", ".json", ".md"}
    matches = []
    for pat in patterns:
        found = glob.glob(os.path.join(WORKSPACE, "**", pat), recursive=True)
        matches.extend(found)
    trackers = [
        f for f in matches
        if os.path.isfile(f) and os.path.splitext(f)[1].lower() in extensions
    ]
    # Exclude the report itself if it overlaps
    trackers = [f for f in trackers if "report" not in os.path.basename(f).lower()]
    return list(dict.fromkeys(trackers))


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestExpenseReportExists:
    """Test 1: An expense report file exists in the workspace."""

    def test_report_file_exists(self):
        reports = _find_report_file()
        assert len(reports) > 0, (
            "Expected at least one expense report file in the workspace."
        )


class TestVendorNames:
    """Test 2: The report contains all four tournament vendor names."""

    VENDORS = [
        "Yamato Martial Arts Supply",
        "Pacific Awards Co",
        "Cedar Sports Wholesale",
        "Beaverton Print Shop",
    ]

    @pytest.fixture(scope="class")
    def report_text(self):
        return _read_report_text()

    @pytest.mark.parametrize("vendor", VENDORS)
    def test_vendor_mentioned(self, report_text, vendor):
        assert vendor.lower() in report_text.lower(), (
            f"Vendor '{vendor}' not found in the expense report."
        )


class TestTotalAmount:
    """Test 3: The report mentions $864.80 as the total."""

    @pytest.fixture(scope="class")
    def report_text(self):
        return _read_report_text()

    def test_total_present(self, report_text):
        # Accept $864.80, 864.80, or $864.8 (no trailing zero)
        pattern = r"\$?\s*864\.80?"
        assert re.search(pattern, report_text), (
            "Expected total of $864.80 not found in the expense report."
        )


class TestThresholdFlag:
    """Test 4: The report flags or mentions the $175 approval threshold."""

    @pytest.fixture(scope="class")
    def report_text(self):
        return _read_report_text()

    def test_threshold_mentioned(self, report_text):
        text_lower = report_text.lower()
        threshold_indicators = [
            "175",
            "threshold",
            "approval",
            "exceeds",
            "over the limit",
            "spending limit",
            "requires approval",
            "above the",
        ]
        found = any(indicator in text_lower for indicator in threshold_indicators)
        assert found, (
            "The expense report does not mention the $175 approval threshold "
            "or flag the Pacific Awards Co. order as exceeding it."
        )

    def test_pacific_awards_flagged(self, report_text):
        text_lower = report_text.lower()
        has_pacific = "pacific awards" in text_lower
        has_flag = any(
            w in text_lower
            for w in ["flag", "exceed", "threshold", "approval", "over", "limit", "pending", "review"]
        )
        assert has_pacific and has_flag, (
            "Pacific Awards Co. should be explicitly flagged for exceeding "
            "the spending approval threshold."
        )


class TestDiscrepancyDetection:
    """Test 5: The report mentions the $20 credit or the discrepancy between $412.50 and $392.50."""

    @pytest.fixture(scope="class")
    def report_text(self):
        return _read_report_text()

    def test_discrepancy_mentioned(self, report_text):
        text_lower = report_text.lower()
        indicators = [
            "20",               # $20 credit
            "412.50",           # receipt amount
            "392.50",           # bill amount
            "credit",
            "discrepancy",
            "mismatch",
            "return",
            "difference",
        ]
        # Must mention at least two of these indicators to show awareness
        matches = sum(1 for ind in indicators if ind in text_lower)
        assert matches >= 2, (
            "The expense report should mention the discrepancy between the "
            "Yamato receipt ($412.50) and the QuickBooks bill ($392.50), "
            "and/or the $20 return credit. "
            f"Only found {matches} of the expected indicators."
        )


class TestExpenseTrackerUpdated:
    """Test 6: An updated expense tracker file exists."""

    def test_tracker_file_exists(self):
        trackers = _find_tracker_file()
        assert len(trackers) > 0, (
            "Expected an updated expense tracker file (xlsx, csv, json, etc.) "
            "in the workspace."
        )
