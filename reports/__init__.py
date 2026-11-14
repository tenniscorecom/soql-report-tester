"""reports/ の .py を全部 import して、管理番号（KEY）からレポートを引けるようにする。"""

import sys

from comken.core.discovery import find_subclasses

from src.reports.base import SoqlReport


def _module_path(report: type[SoqlReport]) -> str:
    """レポート定義のファイルのパスを返す（例: reports/xxx.py）。"""
    return report.__module__.replace(".", "/") + ".py"


def _check_key_not_empty(reports: list[type[SoqlReport]]) -> None:
    """KEY が空のレポートがあれば、ValueError で止める。"""
    empty = [report for report in reports if not report.KEY.strip()]
    if not empty:
        return
    lines = "\n".join(f"  {report.__name__}（{_module_path(report)}）" for report in empty)
    raise ValueError(
        f"KEY が空のレポートが {len(empty)} 件ある。\n{lines}\n"
        "対処: 各レポートの KEY に管理番号を設定してください。"
    )


def _check_key_duplicated(reports: list[type[SoqlReport]]) -> None:
    """KEY が重複したレポートがあれば、ValueError で止める。"""
    grouped: dict[str, list[type[SoqlReport]]] = {}
    for report in reports:
        grouped.setdefault(report.KEY, []).append(report)
    duplicated = {key: items for key, items in grouped.items() if len(items) > 1}
    if not duplicated:
        return
    lines = "\n".join(
        f"  {key}: " + "、".join(f"{item.__name__}（{_module_path(item)}）" for item in items)
        for key, items in duplicated.items()
    )
    raise ValueError(
        f"KEY が重複したレポートがある。\n{lines}\n"
        "対処: 重複した KEY のどれかを、違う管理番号に直してください。"
    )


def _build_reports_by_key() -> dict[str, type[SoqlReport]]:
    """reports/ にあるレポートを、管理番号（KEY）で引ける辞書にして返す。"""
    reports = list(find_subclasses(sys.modules[__name__], SoqlReport))
    _check_key_not_empty(reports)
    _check_key_duplicated(reports)
    return {report.KEY: report for report in reports}


REPORTS_BY_KEY: dict[str, type[SoqlReport]] = _build_reports_by_key()
