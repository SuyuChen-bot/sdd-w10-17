"""0A 負責：資料存取層（repository.py）的測試。

上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
提示：sample_db 裡有 1 號雨傘（圖書館）、2 號水壺（餐廳）、3 號雨傘（教室）。
"""
import pytest

import repository


# ---------------- 範例（老師提供）----------------
def test_add_item_returns_new_id(db):
    assert repository.add_item(db, "雨傘", "圖書館", "黑傘") == 1


def test_get_item_not_found_returns_none(db):
    assert repository.get_item(db, 99) is None


# ---------------- 第一輪：請從這裡開始加 ----------------
def test_add_item_ids_increment_and_data_can_be_read_back(db):
    # 案例 1：編號會遞增，寫進去的資料能完整讀回，預設狀態是待認領。
    first_id = repository.add_item(db, "雨傘", "圖書館", "黑傘")
    second_id = repository.add_item(db, "雨傘", "圖書館", "黑傘")

    assert first_id == 1
    assert second_id == 2

    item = repository.get_item(db, second_id)
    assert item == {
        "id": 2,
        "category": "雨傘",
        "location": "圖書館",
        "description": "黑傘",
        "status": "待認領",
        "claimer": None,
    }


def test_add_item_allows_empty_description(db):
    # 案例 2：description 是 None（沒填描述）也能新增，並且讀回來還是 None。
    item_id = repository.add_item(db, "雨傘", "圖書館", None)

    assert item_id == 1
    item = repository.get_item(db, item_id)
    assert item is not None
    assert item["description"] is None


def test_find_items_by_category_and_location(sample_db):
    # 案例 3：兩個條件同時成立時，回傳符合的項目。
    results = repository.find_items(sample_db, category="雨傘", location="圖書館")

    assert len(results) == 1
    assert results[0]["id"] == 1
    assert results[0]["category"] == "雨傘"
    assert results[0]["location"] == "圖書館"


def test_find_items_no_match_returns_empty_list(sample_db):
    # 案例 4：兩個條件要同時成立；水壺只在餐廳，所以查不到，回傳空 list。
    result = repository.find_items(sample_db, category="水壺", location="圖書館")

    assert result == []
# ---------------- 第二輪：邊界與錯誤情況 ----------------
