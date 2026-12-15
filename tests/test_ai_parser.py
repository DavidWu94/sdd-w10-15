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
@pytest.mark.parametrize("reply, user_text, field, expected", [
    ("【登記】|【雨傘】|圖書館。", "我在圖書館撿到一把雨傘", "action", "登記"),   # AI 多了符號
    ("認領|未知|未知", "我要認領 3 號", "item_id", 3),                             # 編號從原話抓
    ("查詢|耳機|教室", "我在教室掉了耳機", "category", "耳機"),                   # 正常的類別
    ("查詢|耳機|月球", "我在月球掉了耳機", "location", "未知"),                   # 地點不在清單
])
def test_parse_reply_round1(reply, user_text, field, expected):
    assert ai_parser.parse_reply(reply, user_text)[field] == expected


# ---------------- 第二輪：邊界與錯誤情況 ----------------
# 類別欄出現兩個類別時，必須取最早出現的那一個（而非後出現或照清單順序）
@pytest.mark.parametrize("reply, expected_category", [
    ("登記|雨傘水壺|圖書館", "雨傘"),
    ("登記|水壺雨傘|圖書館", "水壺"),
])
def test_parse_reply_multiple_categories_picks_earliest(reply, expected_category):
    assert ai_parser.parse_reply(reply, "我撿到東西")["category"] == expected_category


# 物品編號解析：兩位數、國字編號，以及只採信原話數字、忽略 AI 回覆數字
@pytest.mark.parametrize("reply, user_text, expected_id", [
    ("認領|未知|未知", "認領 12 號", 12),
    ("認領|未知|未知", "認領三號", None),
    ("認領|99|未知", "我要認領 5 號", 5),
    ("認領|99|未知", "我要認領物品", None),
])
def test_parse_reply_item_id_edge_cases(reply, user_text, expected_id):
    assert ai_parser.parse_reply(reply, user_text)["item_id"] == expected_id


# AI 少回欄位、完全沒回覆或值不在允許清單時，各欄位應正確回傳預設值
@pytest.mark.parametrize("reply, user_text, expected", [
    ("查詢|耳機", "找耳機", {"action": "查詢", "category": "耳機", "location": "未知", "item_id": None}),
    ("", "隨便說說", {"action": "未知", "category": "未知", "location": "未知", "item_id": None}),
    ("刪除|飛碟|火星", "隨便說說", {"action": "未知", "category": "未知", "location": "未知", "item_id": None}),
])
def test_parse_reply_missing_or_invalid_fields(reply, user_text, expected):
    assert ai_parser.parse_reply(reply, user_text) == expected


# 關鍵字版假 AI（make_keyword_ask）搭配 parse_message 的動作與欄位判斷
@pytest.mark.parametrize("user_text, action, category, location", [
    ("有人撿到學生證嗎", "查詢", "學生證", "未知"),
    ("我在操場撿到一個水壺", "登記", "水壺", "操場"),
    ("我要認領 2 號", "認領", "未知", "未知"),
    ("今天天氣真好", "未知", "未知", "未知"),
])
def test_keyword_ask_parse_message(user_text, action, category, location):
    ask = ai_parser.make_keyword_ask()
    result = ai_parser.parse_message(user_text, ask)
    assert result["action"] == action
    assert result["category"] == category
    assert result["location"] == location


# ---------------- W12 第一輪 ----------------
@pytest.mark.parametrize("text, expected", [
    ("我要認領３號", "我要認領3號"),
    ("認領１２號", "認領12號"),
    ("沒有數字", "沒有數字"),
])
def test_w12_to_halfwidth_digits(text, expected):
    assert ai_parser.to_halfwidth_digits(text) == expected


# ---------------- W12 第二輪 ----------------
@pytest.mark.parametrize("text, expected", [
    ("０", "0"),
    ("２０２６年", "2026年"),
    ("abc", "abc"),
])
def test_w12_to_halfwidth_more(text, expected):
    assert ai_parser.to_halfwidth_digits(text) == expected


# ---------------- W14 第一輪 ----------------
@pytest.mark.parametrize("text, expected", [
    ("我在圖書館撿到一把傘", "登記|雨傘|圖書館"),
    ("有人撿到學生卡嗎", "查詢|學生證|未知"),
    ("我在餐廳撿到一把雨傘", "登記|雨傘|餐廳"),
])
def test_w14_keyword_alias(text, expected):
    assert ai_parser.make_keyword_ask()(text) == expected
