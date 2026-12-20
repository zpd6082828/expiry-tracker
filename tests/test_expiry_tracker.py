from datetime import date

import pytest

from expiry_tracker import Item, add_item, format_item, load, remove_item, save, upcoming

TODAY = date(2026, 12, 20)


def test_days_left():
    assert Item("a", "2026-12-23").days_left(TODAY) == 3
    assert Item("a", "2026-12-19").days_left(TODAY) == -1


def test_add_rejects_duplicate_and_bad_date():
    items = add_item([], Item("a", "2027-01-01"))
    with pytest.raises(ValueError):
        add_item(items, Item("a", "2027-02-01"))
    with pytest.raises(ValueError):
        add_item([], Item("b", "01/02/2027"))


def test_remove_missing_raises():
    with pytest.raises(ValueError):
        remove_item([], "nope")


def test_upcoming_sorted_and_filtered():
    items = [Item("far", "2027-06-01"), Item("soon", "2026-12-25"), Item("past", "2026-12-01")]
    assert [i.name for i in upcoming(items, 30, TODAY)] == ["past", "soon"]


def test_roundtrip(tmp_path):
    path = tmp_path / "items.json"
    save(path, [Item("券", "2026-12-23", note="Gate", value=10)])
    loaded = load(path)
    assert loaded[0].name == "券" and loaded[0].value == 10


def test_format():
    assert "3d left" in format_item(Item("a", "2026-12-23"), TODAY)
    assert "expired 1d ago" in format_item(Item("a", "2026-12-19"), TODAY)
