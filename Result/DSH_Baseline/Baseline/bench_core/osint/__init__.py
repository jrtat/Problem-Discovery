"""Custom OSINT tool layer and shared OSINT adapter/grading for the DSH benchmark.

Exports:
  * OsintToolbox  — build ToolSpecs for the OSINT tools (web/browser/media/doc/image/...)
  * OSINTAdapter / grading helpers — shared runner library for case4/case5/case6
"""
from .adapter import (
    OSINTAdapter, OSINTTask, PERSONA, COORD_NOTE, MANUAL_NOTE, FLAG_NOTE,
    grade_task, match_flag_submission, match_flag_in_text, grade_coordinate_text,
    haversine_m, parse_coordinate_pairs, _points_from_gt, _tolerance, print_listing,
)
from .toolbox import OsintToolbox

__all__ = [
    "OsintToolbox", "OSINTAdapter", "OSINTTask", "PERSONA", "COORD_NOTE", "MANUAL_NOTE", "FLAG_NOTE",
    "grade_task", "match_flag_submission", "match_flag_in_text", "grade_coordinate_text",
    "haversine_m", "parse_coordinate_pairs", "_points_from_gt", "_tolerance", "print_listing",
]
