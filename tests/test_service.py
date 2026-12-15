"""0B 鞎�鞎穿�����璆剛�����撅歹��service.py嚗����皜祈岫���

銝���Ｗ�拙����航��撣怎��蝭�靘�嚗�隢���具��蝚砌��頛芥�����蝚砌��頛芥��銝���Ｗ��銝�雿����皜祈岫���
���蝷綽��service ���瘥������賢����賢����� {"ok": ..., "message": ..., "data": ...}嚗�憭批����芾��瑼Ｘ�� ["ok"]���
"""
import pytest

import service


# ---------------- 蝭�靘�嚗����撣急��靘�嚗�----------------
def test_report_found_normal(db):
    assert service.report_found(db, "��典��", "�����賊尹")["ok"] is True


@pytest.mark.parametrize("item_id, claimer, expected_ok", [
    (1, "���撠����", True),      # 甇�撣賂��隤���� 1 ���
    (99, "���撠����", False),    # ��航炊嚗�瘝���� 99 ���
])
def test_claim(sample_db, item_id, claimer, expected_ok):
    assert service.claim(sample_db, item_id, claimer)["ok"] is expected_ok


# ---------------- 蝚砌��頛迎��隢�敺����鋆⊿��憪���� ----------------
@pytest.mark.parametrize("category, location, expected_ok", [
    ("��典��", "�����賊尹", True),    # 甇�撣貊�餉��������
    ("憌�璈�", "�����賊尹", False),   # 憿���乓��憌�璈����銝���冽�����
    ("��典��", None, False),       # 瘝������圈��
    ("��典��", "������", False),     # ��圈��������������銝���冽�����
])
def test_report_found_validation(db, category, location, expected_ok):
    assert service.report_found(db, category, location)["ok"] is expected_ok


def test_claim_without_item_id_fails(sample_db):
    assert service.claim(sample_db, None, "���撠����")["ok"] is False


def test_search_umbrella_finds_two(sample_db):
    result = service.search(sample_db, "��典��", None)
    assert result["ok"] is True
    assert len(result["data"]["items"]) == 2


# ---------------- 蝚砌��頛迎�������������航炊���瘜� ----------------
# ���餈啣��憟� 50 摮���臭誑��餉��嚗�51 摮����敺�憭�摮���賢仃���
@pytest.mark.parametrize("length, expected_ok", [
    (50, True),
    (51, False),
    (200, False),
])
def test_report_found_description_limit(db, length, expected_ok):
    assert service.report_found(db, "��典��", "�����賊尹", "���" * length)["ok"] is expected_ok


# ���銝�鈭箏歇隤���� MAX 隞嗅��嚗����隤����蝚� 3 隞嗉��憭望��
def test_claim_per_person_limit(sample_db):
    assert service.claim(sample_db, 1, "���撠����")["ok"] is True
    assert service.claim(sample_db, 2, "���撠����")["ok"] is True
    assert service.claim(sample_db, 3, "���撠����")["ok"] is False


# ��虫�����鈭箔�������乩犖���隤����銝����敶梢��
def test_claim_limit_is_per_person(sample_db):
    service.claim(sample_db, 1, "���撠����")
    service.claim(sample_db, 2, "���撠����")
    assert service.claim(sample_db, 3, "���撠����")["ok"] is True


# 撌脩��鋡怨����������梯正嚗�銝���質◤��乩犖���隤����
def test_claim_already_claimed_fails(sample_db):
    assert service.claim(sample_db, 1, "���撠����")["ok"] is True
    assert service.claim(sample_db, 1, "���撠����")["ok"] is False


# 隤����鈭箸�舐征摮�銝脯����芣��蝛箇�賬��None ��賢仃���
@pytest.mark.parametrize("claimer", ["", "   ", None])
def test_claim_blank_claimer_fails(sample_db, claimer):
    assert service.claim(sample_db, 1, claimer)["ok"] is False


# 隞�暻潭��隞園�賭��蝯血停��亥岷嚗�閬�憭望��
def test_search_without_conditions_fails(sample_db):
    assert service.search(sample_db, None, None)["ok"] is False


# AI ��芸����圈�����嚗�handle_message 閬���曉����� 2 ���嚗�擗�撱喟��瘞游ㄩ嚗�
def test_handle_message_location_only(sample_db, fake_ai):
    text = "���鈭箏�券��撱單�踹�唳�梯正���"
    ask = fake_ai({text: "��亥岷|��芰�四擗�撱�"})
    result = service.handle_message(sample_db, text, "", ask)
    assert result["ok"] is True
    assert [it["id"] for it in result["data"]["items"]] == [2]

# ---------------- W12 第一輪 ----------------
def test_w12_count_waiting(sample_db):
    assert service.count_waiting(sample_db) == 3
