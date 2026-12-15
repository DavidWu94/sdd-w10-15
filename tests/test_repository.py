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
def test_get_item_returns_expected_fields(sample_db):
    item = repository.get_item(sample_db, 2)
    assert item["category"] == "水壺"
    assert item["location"] == "餐廳"
    assert item["status"] == "待認領"
    assert item["claimer"] is None


def test_find_items_by_category(sample_db):
    items = repository.find_items(sample_db, category="雨傘")
    assert [it["id"] for it in items] == [1, 3]


def test_mark_claimed_updates_status(sample_db):
    assert repository.mark_claimed(sample_db, 1, "王小明") is True
    item = repository.get_item(sample_db, 1)
    assert item["status"] == "已認領"
    assert item["claimer"] == "王小明"


# ---------------- 第二輪：邊界與錯誤情況 ----------------
def test_add_item_increments_id_and_saves_description(db):
    first_id = repository.add_item(db, "雨傘", "圖書館", "黑傘")
    second_id = repository.add_item(db, "水壺", "餐廳", "藍色保溫瓶")
    assert first_id == 1
    assert second_id == 2

    item = repository.get_item(db, second_id)
    assert item == {
        "id": 2,
        "category": "水壺",
        "location": "餐廳",
        "description": "藍色保溫瓶",
        "status": "待認領",
        "claimer": None,
    }


def test_find_items_excludes_claimed_items(sample_db):
    repository.mark_claimed(sample_db, 1, "王小明")

    assert [it["id"] for it in repository.find_items(sample_db)] == [2, 3]
    assert [it["id"] for it in repository.find_items(sample_db, category="雨傘")] == [3]


@pytest.mark.parametrize(
    "category, location, expected_ids",
    [
        (None, None, [1, 2, 3]),      # 不限條件
        (None, "餐廳", [2]),          # 只限地點
        ("雨傘", "教室", [3]),        # 同時給類別與地點（有符合）
        ("雨傘", "餐廳", []),         # 類別與地點各自存在但不同筆（專抓 AND 改 OR）
        ("鑰匙", None, []),           # 沒有物品的類別
    ],
)
def test_find_items_filter_combinations(sample_db, category, location, expected_ids):
    items = repository.find_items(sample_db, category=category, location=location)
    assert [it["id"] for it in items] == expected_ids


def test_find_items_returns_expected_dict_fields(sample_db):
    assert repository.find_items(sample_db, location="餐廳") == [
        {"id": 2, "category": "水壺", "location": "餐廳"}
    ]


def test_mark_claimed_twice_fails_and_keeps_original_claimer(sample_db):
    assert repository.mark_claimed(sample_db, 1, "王小明") is True
    assert repository.mark_claimed(sample_db, 1, "李小華") is False

    item1 = repository.get_item(sample_db, 1)
    assert item1["status"] == "已認領"
    assert item1["claimer"] == "王小明"

    # 確認沒有誤改到其他待認領的物品（防 WHERE id = ? 被拔掉）
    item2 = repository.get_item(sample_db, 2)
    assert item2["status"] == "待認領"
    assert item2["claimer"] is None


def test_mark_claimed_nonexistent_item_returns_false(sample_db):
    assert repository.mark_claimed(sample_db, 99, "王小明") is False


def test_count_claimed_by_claimed_and_unclaimed_users(sample_db):
    repository.mark_claimed(sample_db, 1, "王小明")
    repository.mark_claimed(sample_db, 3, "王小明")
    repository.mark_claimed(sample_db, 2, "李小華")

    assert repository.count_claimed_by(sample_db, "王小明") == 2
    assert repository.count_claimed_by(sample_db, "李小華") == 1
    assert repository.count_claimed_by(sample_db, "沒認領過的人") == 0


def test_category_stats_includes_empty_categories_and_splits_status(sample_db):
    repository.mark_claimed(sample_db, 1, "王小明")

    stats = {row["類別"]: row for row in repository.category_stats(sample_db)}

    # 沒物品的類別要列出且全部為 0（防 INNER JOIN 與 COUNT(*)）
    assert "鑰匙" in stats
    assert stats["鑰匙"] == {"類別": "鑰匙", "總件數": 0, "待認領": 0, "已認領": 0}

    # 雨傘 2 件中 1 件已認領、1 件待認領（防待認領/已認領誤算成總件數）
    assert stats["雨傘"] == {"類別": "雨傘", "總件數": 2, "待認領": 1, "已認領": 1}

    # 水壺 1 件待認領、0 件已認領（防待認領與已認領欄位對調）
    assert stats["水壺"] == {"類別": "水壺", "總件數": 1, "待認領": 1, "已認領": 0}

# ---------------- W12 第一輪 ----------------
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