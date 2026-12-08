# -*- coding: utf-8 -*-
"""kanbunmaker - 漢文調の文を作る創作・学習補助ツール。

ルール／テンプレートベースで漢文調の文を組み立てるもので、AI生成でも
学術的に正確な漢文への自動変換でもない。書き下し文・現代語訳は目安。
"""
import html
import random

from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)

DISCLAIMER = "これはルール／テンプレートベースで漢文調の文を作る創作・学習補助ツールです。学術的に正確な漢文への変換ではありません。"

# 要素: kanbun=漢文表記, kaki=書き下しでの形, yomi=読みのヒント, modern=現代語
SUBJECTS = [
    {"id": "watashi", "label": "私", "kanbun": "吾", "kaki": "吾", "yomi": "われ", "modern": "私は"},
    {"id": "gakusei", "label": "学生", "kanbun": "生徒", "kaki": "生徒", "yomi": "せいと", "modern": "学生は"},
    {"id": "sensei", "label": "先生", "kanbun": "師", "kaki": "師", "yomi": "し", "modern": "先生は"},
    {"id": "yuujin", "label": "友人", "kanbun": "友", "kaki": "友", "yomi": "とも", "modern": "友人は"},
    {"id": "hito", "label": "人", "kanbun": "人", "kaki": "人", "yomi": "ひと", "modern": "人は"},
    {"id": "ou", "label": "王", "kanbun": "王", "kaki": "王", "yomi": "おう", "modern": "王は"},
    {"id": "gunkun", "label": "賢者", "kanbun": "賢者", "kaki": "賢者", "yomi": "けんじゃ", "modern": "賢者は"},
    {"id": "kodomo", "label": "子ども", "kanbun": "小児", "kaki": "小児", "yomi": "しょうに", "modern": "子どもは"},
]
VERBS = [
    {"id": "yomu", "label": "読む", "kanbun": "読", "kaki": "読む", "yomi": "よむ", "modern": "読む", "neg_kaki": "読まず", "desire_kaki": "読まんと欲す"},
    {"id": "kaku", "label": "書く", "kanbun": "書", "kaki": "書く", "yomi": "かく", "modern": "書く", "neg_kaki": "書かず", "desire_kaki": "書かんと欲す"},
    {"id": "manabu", "label": "学ぶ", "kanbun": "学", "kaki": "学ぶ", "yomi": "まなぶ", "modern": "学ぶ", "neg_kaki": "学ばず", "desire_kaki": "学ばんと欲す"},
    {"id": "miru", "label": "見る", "kanbun": "見", "kaki": "見る", "yomi": "みる", "modern": "見る", "neg_kaki": "見ず", "desire_kaki": "見んと欲す"},
    {"id": "kiku", "label": "聞く", "kanbun": "聞", "kaki": "聞く", "yomi": "きく", "modern": "聞く", "neg_kaki": "聞かず", "desire_kaki": "聞かんと欲す"},
    {"id": "omou", "label": "考える", "kanbun": "思", "kaki": "思う", "yomi": "おもう", "modern": "考える", "neg_kaki": "思わず", "desire_kaki": "思わんと欲す"},
    {"id": "motomu", "label": "求める", "kanbun": "求", "kaki": "求める", "yomi": "もとめる", "modern": "求める", "neg_kaki": "求めず", "desire_kaki": "求めんと欲す"},
    {"id": "tsukuru", "label": "作る", "kanbun": "作", "kaki": "作る", "yomi": "つくる", "modern": "作る", "neg_kaki": "作らず", "desire_kaki": "作らんと欲す"},
]
OBJECTS = [
    {"id": "hon", "label": "本", "kanbun": "書", "kaki": "書を", "yomi": "しょ", "modern": "本を"},
    {"id": "rekishi", "label": "歴史", "kanbun": "史", "kaki": "史を", "yomi": "し", "modern": "歴史を"},
    {"id": "kotoba", "label": "言葉", "kanbun": "言", "kaki": "言を", "yomi": "ことば", "modern": "言葉を"},
    {"id": "gakumon", "label": "学問", "kanbun": "学", "kaki": "学を", "yomi": "がく", "modern": "学問を"},
    {"id": "michi", "label": "道", "kanbun": "道", "kaki": "道を", "yomi": "みち", "modern": "道を"},
    {"id": "yama", "label": "山", "kanbun": "山", "kaki": "山を", "yomi": "やま", "modern": "山を"},
    {"id": "kawa", "label": "川", "kanbun": "川", "kaki": "川を", "yomi": "かわ", "modern": "川を"},
    {"id": "kokoro", "label": "心", "kanbun": "心", "kaki": "心を", "yomi": "こころ", "modern": "心を"},
]
OPENINGS = [
    {"id": "none", "label": "（なし）", "kanbun": "", "kaki": "", "yomi": "", "modern": ""},
    {"id": "ima", "label": "今", "kanbun": "今", "kaki": "今", "yomi": "いま", "modern": "今、"},
    {"id": "mukashi", "label": "昔", "kanbun": "昔", "kaki": "昔", "yomi": "むかし", "modern": "昔、"},
    {"id": "haru", "label": "春", "kanbun": "春", "kaki": "春", "yomi": "はる", "modern": "春に、"},
    {"id": "aki", "label": "秋", "kanbun": "秋", "kaki": "秋", "yomi": "あき", "modern": "秋に、"},
    {"id": "asa", "label": "朝", "kanbun": "朝", "kaki": "朝", "yomi": "あさ", "modern": "朝、"},
    {"id": "yoru", "label": "夜", "kanbun": "夜", "kaki": "夜", "yomi": "よる", "modern": "夜、"},
]
STYLES = [
    {"id": "plain", "label": "断定（〜する）"},
    {"id": "negative", "label": "否定（〜しない）"},
    {"id": "question", "label": "疑問（〜か）"},
    {"id": "desire", "label": "願望（〜したい）"},
]

SUBJECT_BY_ID = {x["id"]: x for x in SUBJECTS}
VERB_BY_ID = {x["id"]: x for x in VERBS}
OBJECT_BY_ID = {x["id"]: x for x in OBJECTS}
OPENING_BY_ID = {x["id"]: x for x in OPENINGS}
STYLE_IDS = {x["id"] for x in STYLES}


def generate(subject_id="watashi", verb_id="yomu", object_id="hon",
             opening_id="none", style="plain"):
    """要素から漢文調の文を組み立てる。未知の id は既定値に落とす。"""
    s = SUBJECT_BY_ID.get(subject_id, SUBJECTS[0])
    v = VERB_BY_ID.get(verb_id, VERBS[0])
    o = OBJECT_BY_ID.get(object_id, OBJECTS[0])
    op = OPENING_BY_ID.get(opening_id, OPENINGS[0])
    if style not in STYLE_IDS:
        style = "plain"
    if style == "negative":
        kanbun = op["kanbun"] + s["kanbun"] + "不" + v["kanbun"] + o["kanbun"] + "。"
        kaki = (op["kaki"] + "、" if op["kaki"] else "") + s["kaki"] + "、" + o["kaki"] + v["neg_kaki"] + "。"
        modern = op["modern"] + s["modern"] + o["modern"] + v["modern"] + "ない。"
        yomi = "、".join(x for x in [op["yomi"], s["yomi"], o["yomi"], v["yomi"]] if x) + "ず（否定）"
    elif style == "question":
        kanbun = op["kanbun"] + s["kanbun"] + v["kanbun"] + o["kanbun"] + "乎。"
        kaki = (op["kaki"] + "、" if op["kaki"] else "") + s["kaki"] + "、" + o["kaki"] + v["kaki"] + "か。"
        modern = op["modern"] + s["modern"] + o["modern"] + v["modern"] + "のだろうか。"
        yomi = "、".join(x for x in [op["yomi"], s["yomi"], o["yomi"], v["yomi"]] if x) + "か（疑問）"
    elif style == "desire":
        kanbun = op["kanbun"] + s["kanbun"] + "欲" + v["kanbun"] + o["kanbun"] + "。"
        kaki = (op["kaki"] + "、" if op["kaki"] else "") + s["kaki"] + "、" + o["kaki"] + v["desire_kaki"] + "。"
        modern = op["modern"] + s["modern"] + o["modern"] + v["modern"] + "たいと思う。"
        yomi = "、".join(x for x in [op["yomi"], s["yomi"], o["yomi"], v["yomi"]] if x) + "んとほっす（願望）"
    else:
        kanbun = op["kanbun"] + s["kanbun"] + v["kanbun"] + o["kanbun"] + "。"
        kaki = (op["kaki"] + "、" if op["kaki"] else "") + s["kaki"] + "、" + o["kaki"] + v["kaki"] + "。"
        modern = op["modern"] + s["modern"] + o["modern"] + v["modern"] + "。"
        yomi = "、".join(x for x in [op["yomi"], s["yomi"], o["yomi"], v["yomi"]] if x)
    return {
        "kanbun": kanbun,
        "kakikudashi": kaki,
        "modern": modern,
        "yomi": yomi,
        "subject": s["id"], "verb": v["id"], "object": o["id"],
        "opening": op["id"], "style": style,
        "note": DISCLAIMER,
    }


# 変換モード: 日本語 -> (漢文表記, 読みのヒント) の置換テーブル。
# 長い語から先に置換する。
REPLACE_TABLE = [
    ("私は", "吾", "われ"), ("私", "吾", "われ"), ("学生", "生徒", "せいと"),
    ("先生", "師", "し"), ("友達", "友", "とも"), ("友人", "友", "とも"),
    ("子ども", "小児", "しょうに"), ("歴史", "史", "し"), ("言葉", "言", "ことば"),
    ("学問", "学", "がく"), ("本", "書", "しょ"), ("手紙", "書", "しょ"),
    ("読む", "読", "よむ"), ("読んだ", "読", "よんだ"), ("書く", "書", "かく"),
    ("学ぶ", "学", "まなぶ"), ("見る", "見", "みる"), ("聞く", "聞", "きく"),
    ("行く", "行", "ゆく"), ("来る", "来", "きたる"), ("思う", "思", "おもう"),
    ("考える", "思", "かんがえる"), ("知る", "知", "しる"), ("求める", "求", "もとめる"),
    ("作る", "作", "つくる"), ("教える", "教", "おしえる"), ("習う", "習", "ならう"),
    ("歩く", "歩", "あるく"), ("走る", "走", "はしる"), ("飲む", "飲", "のむ"),
    ("食べる", "食", "たべる"), ("買う", "買", "かう"), ("売る", "売", "うる"),
    ("会う", "会", "あう"), ("話す", "語", "かたる"), ("歌う", "歌", "うたう"),
    ("笑う", "笑", "わらう"), ("泣く", "泣", "なく"), ("愛する", "愛", "あいする"),
    ("山", "山", "やま"), ("川", "川", "かわ"), ("海", "海", "うみ"),
    ("空", "空", "そら"), ("心", "心", "こころ"), ("道", "道", "みち"),
    ("人", "人", "ひと"), ("王", "王", "おう"), ("春", "春", "はる"),
    ("夏", "夏", "なつ"), ("秋", "秋", "あき"), ("冬", "冬", "ふゆ"),
    ("今", "今", "いま"), ("昔", "昔", "むかし"), ("今日", "今日", "きょう"),
    ("明日", "明日", "あした"), ("夜", "夜", "よる"), ("朝", "朝", "あさ"),
    ("大きい", "大", "おおきい"), ("小さい", "小", "ちいさい"),
    ("新しい", "新", "あたらしい"), ("古い", "古", "ふるい"),
    ("美しい", "美", "うつくしい"), ("強い", "強", "つよい"), ("弱い", "弱", "よわい"),
    ("高い", "高", "たかい"), ("である", "也", "なり"), ("です", "也", "なり"),
]
# 助詞などの後処理: の->之、それ以外の助詞・かな送りは落とす（目安として注記する）
_PARTICLE_DROP = "はがをにへと、。 "


def convert_text(text):
    """日本語の短文を置換テーブルで漢文調に組み替える（変換モード）。"""
    original = (text or "").strip()
    applied = []
    out = original
    for jp, kb, yomi in sorted(REPLACE_TABLE, key=lambda x: -len(x[0])):
        if jp in out:
            applied.append({"from": jp, "to": kb, "yomi": yomi})
            out = out.replace(jp, kb)
    out = out.replace("の", "之")
    kanbun_chars = []
    leftover = []
    for ch in out:
        if ch in _PARTICLE_DROP:
            continue
        if "\u4e00" <= ch <= "\u9fff" or ch in "、。":
            kanbun_chars.append(ch)
        elif ch.strip():
            leftover.append(ch)
    kanbun = "".join(kanbun_chars)
    if kanbun and not kanbun.endswith("。"):
        kanbun += "。"
    return {
        "kanbun": kanbun,
        "kakikudashi": original,
        "modern": original,
        "yomi": "、".join(a["yomi"] for a in applied),
        "applied": applied,
        "leftover_kana": "".join(leftover),
        "note": DISCLAIMER + " 変換モードでは置換テーブルにない語や助詞は落とすことがあります。書き下し文・現代語訳の目安は入力文そのものです。",
    }


def random_generate(rng=None):
    rng = rng or random
    return generate(
        subject_id=rng.choice(SUBJECTS)["id"],
        verb_id=rng.choice(VERBS)["id"],
        object_id=rng.choice(OBJECTS)["id"],
        opening_id=rng.choice(OPENINGS)["id"],
        style=rng.choice(STYLES)["id"],
    )


def result_text(r):
    return "\n".join([
        "漢文：" + r["kanbun"],
        "書き下し文（目安）：" + r["kakikudashi"],
        "現代語訳（目安）：" + r["modern"],
        "読みのヒント：" + r["yomi"],
        "※ " + DISCLAIMER,
    ])


CSS = """
:root { color-scheme: light dark; }
* { box-sizing: border-box; }
body { font-family: "Hiragino Mincho ProN", "Yu Mincho", serif; margin: 0; padding: 16px; line-height: 1.9; }
main { max-width: 760px; margin: 0 auto; }
h1 { font-size: 1.5rem; text-align: center; }
h2 { font-size: 1.15rem; border-bottom: 1px solid #888; padding-bottom: 4px; }
.card { border: 1px solid #999; border-radius: 10px; padding: 16px 20px; margin: 16px 0; }
.kanbun { font-size: 1.6rem; letter-spacing: 0.15em; text-align: center; }
button, .btn { font-size: 1rem; padding: 8px 16px; border-radius: 8px; border: 1px solid #777; background: transparent; color: inherit; cursor: pointer; text-decoration: none; display: inline-block; margin: 4px 4px 4px 0; }
select, input[type=text], textarea { font-size: 1rem; padding: 8px; margin: 4px 0; }
textarea { width: 100%; min-height: 90px; }
label { display: block; margin-top: 8px; }
footer { margin-top: 32px; font-size: 0.85rem; opacity: 0.8; text-align: center; }
"""

SCRIPT = """
function copyResult(id) {
  var el = document.getElementById(id);
  el.select();
  el.setSelectionRange(0, 99999);
  if (navigator.clipboard) { navigator.clipboard.writeText(el.value); }
  else { document.execCommand('copy'); }
  alert('コピーしました');
}
"""

PAGE = """<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>kanbunmaker 漢文作成ツール</title><style>{{ css|safe }}</style></head>
<body><main>
<h1>漢文作成ツール kanbunmaker</h1>
<p>主語・動詞・目的語などの要素と定型を選ぶと、漢文調の文を組み立てます。書き下し文・現代語訳の目安と読みのヒントも併記します。</p>
<p><strong>注意：</strong>{{ disclaimer }}</p>
<form method="get" action="{{ url_for('index') }}">
<label>いつの話か（任意）<select name="opening">{{ opening_options|safe }}</select></label>
<label>主語<select name="subject">{{ subject_options|safe }}</select></label>
<label>目的語<select name="object">{{ object_options|safe }}</select></label>
<label>動詞<select name="verb">{{ verb_options|safe }}</select></label>
<label>文の形<select name="style">{{ style_options|safe }}</select></label>
<button type="submit">漢文を作る</button>
<a class="btn" href="{{ url_for('index', random=1) }}">ランダム生成</a>
</form>
{{ result_card|safe }}
<h2>変換モード（置換テーブル）</h2>
<form method="post" action="{{ url_for('convert') }}">
<textarea name="text" placeholder="例：私は本を読む">{{ convert_input }}</textarea>
<button type="submit">漢文調に変換</button>
</form>
{{ convert_card|safe }}
<footer>{{ disclaimer }}</footer>
</main><script>{{ script|safe }}</script></body></html>"""


def options(items, selected):
    return "".join(
        '<option value="' + x["id"] + '"' + (" selected" if x["id"] == selected else "") + ">" + html.escape(x["label"]) + "</option>"
        for x in items
    )


def card(r, cid):
    return (
        '<div class="card"><div class="kanbun">' + html.escape(r["kanbun"]) + "</div>"
        + "<p>書き下し文（目安）：" + html.escape(r["kakikudashi"]) + "</p>"
        + "<p>現代語訳（目安）：" + html.escape(r["modern"]) + "</p>"
        + "<p>読みのヒント：" + html.escape(r["yomi"]) + "</p>"
        + '<textarea id="' + cid + '" readonly>' + html.escape(result_text(r)) + "</textarea>"
        + '<button onclick="copyResult(\'' + cid + '\')">結果をコピー</button></div>'
    )


def render(result=None, convert_result=None, convert_input="", sel=None):
    sel = sel or {}
    return render_template_string(
        PAGE, css=CSS, script=SCRIPT, disclaimer=DISCLAIMER,
        opening_options=options(OPENINGS, sel.get("opening", "none")),
        subject_options=options(SUBJECTS, sel.get("subject", "watashi")),
        object_options=options(OBJECTS, sel.get("object", "hon")),
        verb_options=options(VERBS, sel.get("verb", "yomu")),
        style_options=options(STYLES, sel.get("style", "plain")),
        result_card=card(result, "r0") if result else "",
        convert_card=card(convert_result, "r1") if convert_result else "",
        convert_input=html.escape(convert_input),
    )


@app.route("/healthz")
def healthz():
    return jsonify({"status": "ok"})


@app.route("/")
def index():
    if request.args.get("random"):
        r = random_generate()
    else:
        r = generate(
            subject_id=request.args.get("subject", "watashi"),
            verb_id=request.args.get("verb", "yomu"),
            object_id=request.args.get("object", "hon"),
            opening_id=request.args.get("opening", "none"),
            style=request.args.get("style", "plain"),
        )
    sel = {"subject": r["subject"], "verb": r["verb"], "object": r["object"],
           "opening": r["opening"], "style": r["style"]}
    return render(result=r, sel=sel)


@app.route("/convert", methods=["POST"])
def convert():
    text = request.form.get("text", "")
    cr = convert_text(text) if text.strip() else None
    return render(result=generate(), convert_result=cr, convert_input=text)


@app.route("/api/generate", methods=["GET", "POST"])
def api_generate():
    data = request.get_json(silent=True) or {}
    def pick(key, default):
        return request.args.get(key) or data.get(key) or default
    if pick("mode", "") == "convert" or pick("text", ""):
        r = convert_text(pick("text", ""))
        r["text_format"] = result_text(r) if r["kanbun"] else ""
        return jsonify(r)
    r = generate(
        subject_id=pick("subject", "watashi"),
        verb_id=pick("verb", "yomu"),
        object_id=pick("object", "hon"),
        opening_id=pick("opening", "none"),
        style=pick("style", "plain"),
    )
    r["text_format"] = result_text(r)
    return jsonify(r)


@app.route("/api/random")
def api_random():
    r = random_generate()
    r["text_format"] = result_text(r)
    return jsonify(r)


@app.route("/api/words")
def api_words():
    return jsonify({
        "subjects": SUBJECTS, "verbs": VERBS, "objects": OBJECTS,
        "openings": OPENINGS, "styles": STYLES,
        "replace_table": [{"from": a, "to": b, "yomi": c} for a, b, c in REPLACE_TABLE],
        "note": DISCLAIMER,
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
