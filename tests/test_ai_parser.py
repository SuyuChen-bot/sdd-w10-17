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

# P-A2：AI 的回覆裡同時出現兩個類別時，要取「最早出現」的那一個
# （兩種順序都測，這樣不管程式改成取清單第一個還是最後出現的，都會有一個 FAIL）
@pytest.mark.parametrize("reply, expected_category", [
    ("登記|雨傘水壺|圖書館", "雨傘"),
    ("登記|水壺雨傘|圖書館", "水壺"),
])
def test_parse_reply_two_categories_takes_earliest(reply, expected_category):
    result = ai_parser.parse_reply(reply, "我在圖書館撿到東西")
    assert result["category"] == expected_category


# ---- 以下是自己想的邊界案例 ----

# 地點欄位同時出現兩個地點時，也要取最早出現的那一個
@pytest.mark.parametrize("reply, expected_location", [
    ("登記|雨傘|餐廳圖書館", "餐廳"),
    ("登記|雨傘|圖書館餐廳", "圖書館"),
])
def test_parse_reply_two_locations_takes_earliest(reply, expected_location):
    result = ai_parser.parse_reply(reply, "我撿到雨傘")
    assert result["location"] == expected_location


# 編號是多位數時要整個抓下來（12 不能只抓成 1）
def test_item_id_multiple_digits():
    result = ai_parser.parse_reply("認領|雨傘|圖書館", "我要認領 12 號")
    assert result["item_id"] == 12


# 原話裡有兩個數字時，取第一個出現的
def test_item_id_takes_first_number():
    result = ai_parser.parse_reply("認領|雨傘|圖書館", "我要認領 3 號，不是 5 號")
    assert result["item_id"] == 3


# 原話沒有數字時，編號是 None（而且其他欄位照常整理）
def test_item_id_none_when_no_number():
    result = ai_parser.parse_reply("查詢|雨傘|教室", "我的傘不見了")
    assert result["item_id"] is None
    assert result["action"] == "查詢"


# AI 完全沒回覆（空字串或 None）時，三個欄位都是「未知」
@pytest.mark.parametrize("reply", ["", None])
def test_empty_reply_all_unknown(reply):
    result = ai_parser.parse_reply(reply, "隨便說說")
    assert result["action"] == "未知"
    assert result["category"] == "未知"
    assert result["location"] == "未知"


# AI 回覆的欄位比 3 個多時，多出來的部分不影響前三欄
def test_extra_fields_are_ignored():
    result = ai_parser.parse_reply("登記|雨傘|圖書館|99|多餘", "我撿到雨傘")
    assert result["action"] == "登記"
    assert result["category"] == "雨傘"
    assert result["location"] == "圖書館"


# 允許清單的最後一個值（其他、操場）也要認得，避免清單尾端漏掉
def test_last_items_of_allowed_lists_are_recognized():
    result = ai_parser.parse_reply("登記|其他|操場", "我撿到東西")
    assert result["category"] == "其他"
    assert result["location"] == "操場"


# 關鍵字假 AI：同樣含「撿到」，「有人撿到」是查詢、「我撿到」是登記，「認領」優先
@pytest.mark.parametrize("text, expected_action", [
    ("有人撿到我的雨傘嗎", "查詢"),
    ("我在圖書館撿到一把雨傘", "登記"),
    ("我要認領你們撿到的雨傘", "認領"),
    ("今天天氣真好", "未知"),
])
def test_keyword_ask_action(text, expected_action):
    reply = ai_parser.make_keyword_ask()(text)
    assert ai_parser.parse_reply(reply, text)["action"] == expected_action


# 關鍵字假 AI：整句都有關鍵字時，三個欄位都要找對
def test_keyword_ask_full_sentence():
    text = "我在操場撿到耳機"
    reply = ai_parser.make_keyword_ask()(text)
    assert reply == "登記|耳機|操場"


# 整條流程：表上有的句子問兩次結果相同；表上沒有的句子回「未知」，編號仍從原話抓
def test_parse_message_with_fake_ai(fake_ai):
    ask = fake_ai({"我在餐廳撿到一張學生證": "登記|學生證|餐廳"})
    first = ai_parser.parse_message("我在餐廳撿到一張學生證", ask)
    second = ai_parser.parse_message("我在餐廳撿到一張學生證", ask)
    assert first == second
    assert first["category"] == "學生證"

    unknown = ai_parser.parse_message("我找 5 號", ask)
    assert unknown["action"] == "未知"
    assert unknown["category"] == "未知"
    assert unknown["location"] == "未知"
    assert unknown["item_id"] == 5


# ---- 對照任務卡「0C 想一想」補上的案例 ----

# 國字編號「三號」不是阿拉伯數字：編號是 None，不能抓出別的數字，動作仍照常整理
def test_item_id_chinese_numeral_is_none():
    result = ai_parser.parse_reply("認領|雨傘|圖書館", "我要認領三號")
    assert result["action"] == "認領"
    assert result["item_id"] is None


# AI 少回一欄（只回「查詢|耳機」）：動作和類別照常，地點是「未知」
def test_reply_with_only_two_fields():
    result = ai_parser.parse_reply("查詢|耳機", "我掉了耳機")
    assert result["action"] == "查詢"
    assert result["category"] == "耳機"
    assert result["location"] == "未知"


# 關鍵字假 AI：「有人撿到學生證嗎」是查詢，「我在操場撿到一個水壺」是登記
@pytest.mark.parametrize("text, expected_reply", [
    ("有人撿到學生證嗎", "查詢|學生證|未知"),
    ("我在操場撿到一個水壺", "登記|水壺|操場"),
])
def test_keyword_ask_task_card_sentences(text, expected_reply):
    assert ai_parser.make_keyword_ask()(text) == expected_reply

# W12 第一輪
@pytest.mark.parametrize("text, expected", [
    ("我要認領３號", "我要認領3號"),
    ("認領１２號", "認領12號"),
    ("沒有數字", "沒有數字"),
])
def test_w12_to_halfwidth_digits(text, expected):
    assert ai_parser.to_halfwidth_digits(text) == expected

    # W12 第二輪
@pytest.mark.parametrize("text, expected", [
    ("０", "0"),
    ("2026年", "2026年"),
    ("abc", "abc"),
])
def test_w12_to_halfwidth_more(text, expected):
    assert ai_parser.to_halfwidth_digits(text) == expected

# W14 第一輪
@pytest.mark.parametrize("text, expected", [
    ("我在圖書館撿到一把傘", "登記|雨傘|圖書館"),
    ("有人撿到學生卡嗎", "查詢|學生證|未知"),
    ("我在餐廳撿到一把雨傘", "登記|雨傘|餐廳"),
])
def test_w14_keyword_alias(text, expected):
    assert ai_parser.make_keyword_ask()(text) == expected