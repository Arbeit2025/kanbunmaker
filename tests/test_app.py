# -*- coding: utf-8 -*-
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import app as kb


def test_generate_plain():
    r = kb.generate("watashi", "yomu", "hon")
    assert r["kanbun"] == "吾読書。"
    assert "書を読む" in r["kakikudashi"]
    assert "本を読む" in r["modern"]
    assert "われ" in r["yomi"]


def test_generate_styles():
    neg = kb.generate("gakusei", "manabu", "gakumon", style="negative")
    assert neg["kanbun"] == "生徒不学学。"
    assert "学ばず" in neg["kakikudashi"]
    q = kb.generate("watashi", "miru", "yama", style="question")
    assert q["kanbun"].endswith("乎。")
    d = kb.generate("watashi", "kaku", "hon", style="desire")
    assert d["kanbun"] == "吾欲書書。"
    assert "欲" in d["kanbun"]


def test_generate_opening_and_unknown_ids():
    r = kb.generate("hito", "kiku", "kotoba", opening_id="haru")
    assert r["kanbun"].startswith("春")
    fallback = kb.generate("nope", "nope", "nope", opening_id="nope", style="nope")
    assert fallback["kanbun"] == "吾読書。"


def test_convert():
    r = kb.convert_text("私は本を読む")
    assert "吾" in r["kanbun"] and "書" in r["kanbun"] and "読" in r["kanbun"]
    assert "は" not in r["kanbun"]
    assert r["applied"]
    r2 = kb.convert_text("学生は歴史を学ぶ")
    assert "生徒" in r2["kanbun"] and "史" in r2["kanbun"]
    assert kb.convert_text("")["kanbun"] == ""


def test_data_tables():
    assert len(kb.SUBJECTS) >= 8 and len(kb.VERBS) >= 8 and len(kb.OBJECTS) >= 8
    assert len(kb.REPLACE_TABLE) >= 40
    ids = [x["id"] for x in kb.SUBJECTS]
    assert len(ids) == len(set(ids))


def test_pages():
    c = kb.app.test_client()
    assert c.get("/healthz").get_json() == {"status": "ok"}
    body = c.get("/").get_data(as_text=True)
    assert c.get("/").status_code == 200
    assert "吾読書" in body
    assert "テンプレート" in body  # ルール/テンプレートベースの明記
    assert c.get("/?random=1").status_code == 200
    conv = c.post("/convert", data={"text": "私は本を読む"})
    assert conv.status_code == 200
    assert "吾" in conv.get_data(as_text=True)


def test_api():
    c = kb.app.test_client()
    data = c.get("/api/generate", query_string={"subject": "ou", "verb": "motomu", "object": "michi"}).get_json()
    assert data["kanbun"] == "王求道。"
    assert "text_format" in data
    conv = c.get("/api/generate", query_string={"mode": "convert", "text": "私は山を見る"}).get_json()
    assert "山" in conv["kanbun"] and "見" in conv["kanbun"]
    rnd = c.get("/api/random").get_json()
    assert rnd["kanbun"].endswith("。")
    words = c.get("/api/words").get_json()
    assert words["subjects"] and words["replace_table"]


def test_script_not_escaped():
    c = kb.app.test_client()
    body = c.get("/").get_data(as_text=True)
    assert "execCommand('copy')" in body
    assert "&#39;" not in body.split("<script>")[1].split("</script>")[0]
