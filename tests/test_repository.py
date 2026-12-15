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
# 情境：sample_db 沒有學生證，統計表仍要列出「學生證」，三個數字都是 0（抓 LEFT JOIN 被改成 JOIN）
def test_category_stats_lists_category_without_items_with_zero_counts(sample_db):
    stats = repository.category_stats(sample_db)
    row = next((r for r in stats if r["類別"] == "學生證"), None)
    assert row == {"類別": "學生證", "總件數": 0, "待認領": 0, "已認領": 0}


# 情境：1 號雨傘被認領後，find_items 不能再回傳它（抓查詢不再排除已認領物品）
def test_find_items_excludes_claimed_item(sample_db):
    repository.mark_claimed(sample_db, 1, "小明")
    ids = [item["id"] for item in repository.find_items(sample_db)]
    assert 1 not in ids


# 情境：同一件物品被第二個人再認領，要回傳 False（抓已認領物品還能再被標記）
def test_mark_claimed_twice_returns_false_on_second_call(sample_db):
    assert repository.mark_claimed(sample_db, 1, "小明") is True
    assert repository.mark_claimed(sample_db, 1, "小華") is False

# 情境：只給類別、只給地點、兩個都給、都不給，結果與順序要正確（抓條件被忽略或排序被拿掉）
@pytest.mark.parametrize("category, location, expected_ids", [
    (None, None, [1, 2, 3]),
    ("雨傘", None, [1, 3]),
    (None, "餐廳", [2]),
    ("雨傘", "教室", [3]),
])
def test_find_items_filters_by_given_conditions(sample_db, category, location, expected_ids):
    result = repository.find_items(sample_db, category=category, location=location)
    assert [item["id"] for item in result] == expected_ids


# 情境：小明認領 2 件、小華 1 件、小美沒認領，各人的件數要分開算（抓不分人全部一起算）
@pytest.mark.parametrize("claimer, expected_count", [
    ("小明", 2),
    ("小華", 1),
    ("小美", 0),
])
def test_count_claimed_by_counts_each_person_separately(sample_db, claimer, expected_count):
    repository.mark_claimed(sample_db, 1, "小明")
    repository.mark_claimed(sample_db, 3, "小明")
    repository.mark_claimed(sample_db, 2, "小華")
    assert repository.count_claimed_by(sample_db, claimer) == expected_count

# ---------------- W12 第⼀輪 ----------------
def test_w12_category_stats_after_claim(sample_db):
    repository.mark_claimed(sample_db, 1, "小明")
    stats = {s["類別"]: s for s in repository.category_stats(sample_db)}
    assert stats["雨傘"]["總件數"] == 2
    assert stats["雨傘"]["已認領"] == 1
    assert stats["雨傘"]["待認領"] == 1

# ---------------- W12 第二輪 ----------------
@pytest.mark.parametrize("location, expected_ids", [
    ("圖書館", [1]),
    ("教室", [3]),
    ("操場", []),
])
def test_w12_find_items_by_location(sample_db, location, expected_ids):
    items = repository.find_items(sample_db, None, location)
    assert [it["id"] for it in items] == expected_ids

# ---------------- W14 第一輪 ----------------
def test_w14_stats_has_raincoat(sample_db):
    names = [s["類別"] for s in repository.category_stats(sample_db)]
    assert "雨衣" in names

