"""0B 負責：商業規則層 (service.py) 的測試。

上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
提示：service 的每個函式都回傳 {"ok": ..., "message": ..., "data": ...},大多只要檢查 ["ok"]。
"""
import pytest

import service


# ---------------- 範例（老師提供） ----------------
def test_report_found_normal(db):
    assert service.report_found(db, "雨傘", "圖書館")["ok"] is True


@pytest.mark.parametrize("item_id, claimer, expected_ok", [
    (1, "王小明", True),     # 正常：認領 1 號
    (99, "王小明", False),   # 錯誤：沒有 99 號
])
def test_claim(sample_db, item_id, claimer, expected_ok):
    assert service.claim(sample_db, item_id, claimer)["ok"] is expected_ok


# ---------------- 第一輪：請從這裡開始加 ----------------
@pytest.mark.parametrize("category, location, expected_ok", [
    ("雨傘", "圖書館", True),     # 正常登記成功
    ("飛機", "圖書館", False),    # 類別「飛機」失敗
    ("雨傘", None, False),        # 沒有地點（None）失敗
    ("雨傘", "月球", False),      # 地點「月球」失敗
])
def test_report_found_round1(db, category, location, expected_ok):
    assert service.report_found(db, category, location)["ok"] is expected_ok


def test_claim_without_item_id_round1(sample_db):
    assert service.claim(sample_db, None, "王小明")["ok"] is False


def test_search_umbrella_round1(sample_db):
    result = service.search(sample_db, "雨傘", None)
    assert result["ok"] is True
    assert len(result["data"]["items"]) == 2


# ---------------- 第二輪：邊界與錯誤情況 ----------------
def test_report_found_description_length_round2(db):
    assert service.report_found(db, "雨傘", "圖書館", "藍" * 50)["ok"] is True
    assert service.report_found(db, "雨傘", "圖書館", "藍" * 51)["ok"] is False
    assert service.report_found(db, "雨傘", "圖書館", "藍" * 60)["ok"] is False


def test_claim_per_person_limit_round2(db):
    ids = []
    for i in range(1, 5):
        created = service.report_found(db, "雨傘", "圖書館", f"第{i}把傘")
        assert created["ok"] is True
        ids.append(created["data"]["id"])

    assert service.claim(db, ids[0], "王小明")["ok"] is True
    assert service.claim(db, ids[1], "王小明")["ok"] is True
    assert service.claim(db, ids[2], "王小明")["ok"] is False


def test_claim_invalid_claimer_round2(sample_db):
    assert service.claim(sample_db, 1, None)["ok"] is False
    assert service.claim(sample_db, 1, "")["ok"] is False
    assert service.claim(sample_db, 1, "   ")["ok"] is False


def test_search_without_conditions_round2(sample_db):
    assert service.search(sample_db, None, None)["ok"] is False
