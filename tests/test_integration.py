"""0D（加分題 A）：整合測試。從「一句話」經過假 AI，一路測到資料庫。

上面是老師的範例；請加上你的測試。
"""
import pytest

import service


# ---------------- 範例（老師提供）----------------
def test_register_by_sentence(db, fake_ai):
    ask = fake_ai({"我在餐廳撿到一張學生證": "登記|學生證|餐廳"})
    result = service.handle_message(db, "我在餐廳撿到一張學生證", "", ask)
    assert result["ok"] is True


# ---------------- 請從這裡開始加 ----------------


# 一句話登記後，再用一句話查詢，找得到剛登記的東西
def test_register_then_search(db, fake_ai):
    ask = fake_ai({
        "我在操場撿到一把鑰匙": "登記|鑰匙|操場",
        "有人在操場撿到鑰匙嗎": "查詢|鑰匙|操場",
    })
    reg = service.handle_message(db, "我在操場撿到一把鑰匙", "", ask)
    assert reg["ok"] is True
    found = service.handle_message(db, "有人在操場撿到鑰匙嗎", "", ask)
    assert found["ok"] is True
    items = found["data"]["items"]
    assert [it["id"] for it in items] == [reg["data"]["id"]]
    assert items[0]["category"] == "鑰匙"


# 一句話認領 2 號成功；另一個人用同一句話認領就失敗
def test_claim_by_sentence_then_second_person_fails(sample_db, fake_ai):
    ask = fake_ai({"我要認領 2 號": "認領|未知|未知"})
    first = service.handle_message(sample_db, "我要認領 2 號", "王小明", ask)
    assert first["ok"] is True
    second = service.handle_message(sample_db, "我要認領 2 號", "李小華", ask)
    assert second["ok"] is False


# 認領後，該物品不會再出現在查詢結果
def test_claimed_item_not_in_search(sample_db, fake_ai):
    ask = fake_ai({
        "我要認領 2 號": "認領|未知|未知",
        "我的水壺掉在餐廳": "查詢|水壺|餐廳",
    })
    assert service.handle_message(sample_db, "我要認領 2 號", "王小明", ask)["ok"] is True
    result = service.handle_message(sample_db, "我的水壺掉在餐廳", "", ask)
    assert result["data"]["items"] == []


# 與系統無關的話：AI 回覆未知，系統不做任何事
def test_unrelated_sentence(sample_db, fake_ai):
    ask = fake_ai({"幫我推薦晚餐": "未知|未知|未知"})
    assert service.handle_message(sample_db, "幫我推薦晚餐", "", ask)["ok"] is False


# AI 沒有回覆（假 AI 的表上沒有這句話）
def test_ai_no_reply(sample_db, fake_ai):
    ask = fake_ai({})
    assert service.handle_message(sample_db, "我在餐廳撿到一張學生證", "", ask)["ok"] is False


# 使用者什麼都沒打（空字串、只有空白）
@pytest.mark.parametrize("text", ["", "   ", "\n\t"])
def test_blank_input(sample_db, fake_ai, text):
    assert service.handle_message(sample_db, text, "", fake_ai({}))["ok"] is False
