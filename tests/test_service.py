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
from config import MAX_CLAIMS_PER_PERSON


# P-S1：同一人認領到「剛好等於上限」的最後一件，仍應成功（>= 寫成 > 或上限少算一件都會被抓到）
def test_claim_exactly_at_limit_still_allowed(db):
    import repository
    ids = [repository.add_item(db, "雨傘", "圖書館", f"傘{i}")
           for i in range(MAX_CLAIMS_PER_PERSON + 1)]

    # 前面 MAX 件都應成功，包含「剛好第 MAX 件」
    for item_id in ids[:MAX_CLAIMS_PER_PERSON]:
        res = service.claim(db, item_id, "王小明")
        assert res["ok"] is True

    # 第 MAX+1 件才應被擋下
    res = service.claim(db, ids[MAX_CLAIMS_PER_PERSON], "王小明")
    assert res["ok"] is False


# P-S3：類別合法但地點不在 LOCATIONS 清單內，登記應失敗，且不能寫入資料庫
def test_report_found_invalid_location(db):
    res = service.report_found(db, "雨傘", "月球", "黑色")
    assert res["ok"] is False
    # 確認沒有偷偷寫進資料庫
    assert service.search(db, "雨傘", None)["data"]["items"] == []

# 描述 51 字：應拒絕（邊界外側，可抓到上限被放寬成 60）
def test_report_found_description_51(db):
    res = service.report_found(db, "雨傘", "圖書館", "藍" * 51)
    assert res["ok"] is False

    # ---------------- W12 第⼀輪 ----------------
def test_w12_count_waiting(sample_db):
    assert service.count_waiting(sample_db) == 3

# ---------------- W12 第二輪 ----------------
@pytest.mark.parametrize("claim_ids, expected", [
    ([], 3),
    ([1], 2),
    ([1, 2], 1),
])
def test_w12_count_waiting_after_claims(sample_db, claim_ids, expected):
    for item_id in claim_ids:
        service.claim(sample_db, item_id, "小明")
    assert service.count_waiting(sample_db) == expected

# -------------- W14 第一輪 --------------
def test_w14_report_message_has_office_hours(db):
    result = service.report_found(db, "雨傘", "圖書館")
    assert result["ok"] is True
    assert "9:00" in result["message"]
