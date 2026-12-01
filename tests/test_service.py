"""0B 負責：商業規則層（service.py）的測試。

上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
提示：service 的每個函式都回傳 {"ok": ..., "message": ..., "data": ...}，大多只要檢查 ["ok"]。
"""
import pytest

import service


# ---------------- 範例（老師提供）----------------
def test_report_found_normal(db):
    assert service.report_found(db, "雨傘", "圖書館")["ok"] is True


@pytest.mark.parametrize("item_id, claimer, expected_ok", [
    (1, "王小明", True),      # 正常：認領 1 號
    (99, "王小明", False),    # 錯誤：沒有 99 號
])
def test_claim(sample_db, item_id, claimer, expected_ok):
    assert service.claim(sample_db, item_id, claimer)["ok"] is expected_ok


# ---------------- 第一輪：請從這裡開始加 ----------------

def test_report_found_description_too_long(db):
    """案例 2：描述 51 字，超過 50 字上限，應拒絕登記。"""
    res = service.report_found(db, "雨傘", "圖書館", "a" * 51)
    assert res["ok"] is False


def test_report_found_invalid_category(db):
    """案例 3：類別 "手機" 不在 CATEGORIES 內，應拒絕登記。"""
    res = service.report_found(db, "手機", "圖書館", "黑色")
    assert res["ok"] is False


def test_search_no_matching_items(db):
    """案例 5：空資料庫查不到東西，不算錯誤，回傳空清單。"""
    res = service.search(db, "鑰匙", "操場")
    assert res["ok"] is True
    assert res["data"]["items"] == []
# ---------------- 第二輪：邊界與錯誤情況 ----------------
