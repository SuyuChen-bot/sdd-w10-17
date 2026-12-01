"""0C 負責：AI 解讀層（ai_parser.py）的測試。

這一層不呼叫真的 AI：直接把「AI 可能的回覆」交給 parse_reply()，檢查整理出來的欄位。
上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
"""
import pytest

import ai_parser


# ---------------- 範例（老師提供）----------------
def test_parse_standard_reply():
    result = ai_parser.parse_reply("登記|雨傘|圖書館", "我在圖書館撿到一把傘")
    assert result["action"] == "登記"
    assert result["category"] == "雨傘"


@pytest.mark.parametrize("reply, user_text, field, expected", [
    ("", "隨便說說", "action", "未知"),          # AI 沒回覆
])
def test_parse_reply_fields(reply, user_text, field, expected):
    assert ai_parser.parse_reply(reply, user_text)[field] == expected


# ---------------- 第一輪：請從這裡開始加 ----------------

# 案例 1：正常情況，認領 + 編號，四個欄位都要整理對
def test_parse_claim_reply_all_fields():
    result = ai_parser.parse_reply("認領|雨傘|圖書館", "我要認領 2 號")
    assert result["action"] == "認領"
    assert result["category"] == "雨傘"
    assert result["location"] == "圖書館"
    assert result["item_id"] == 2


# 案例 3：找不到。AI 回了不在允許清單的類別與地點，必須當「未知」
def test_parse_reply_values_not_in_allowed_list():
    result = ai_parser.parse_reply("登記|滑板車|月球", "我撿到一台滑板車")
    assert result["action"] == "登記"
    assert result["category"] == "未知"
    assert result["location"] == "未知"


# 案例 4：邊界。AI 回得不完整（欄位不夠）時不當機，缺的欄位是「未知」
@pytest.mark.parametrize("reply, expected_action, expected_category, expected_location", [
    ("登記|雨傘", "登記", "雨傘", "未知"),    # 少一欄（沒有地點）
    ("查詢", "查詢", "未知", "未知"),          # 只有一欄
])
def test_parse_reply_missing_fields(reply, expected_action,
                                    expected_category, expected_location):
    result = ai_parser.parse_reply(reply, "我的傘不見了")
    assert result["action"] == expected_action
    assert result["category"] == expected_category
    assert result["location"] == expected_location


# ---------------- 第二輪：邊界與錯誤情況 ----------------
