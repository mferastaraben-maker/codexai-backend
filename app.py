#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CodexAI Money Platform v2.0"""

import json, random, string, os, hashlib, re, uuid, urllib.parse, base64
from datetime import datetime
from flask import Flask, render_template, request, jsonify, Response

app = Flask(__name__)

SITE_URL = os.environ.get("SITE_URL", "http://localhost:5000")
SITE_NAME = "CodexAI Tools"
SITE_DESC = "ادوات ذكية ومجانية لمساعدتك في حياتك اليومية"

TOOLS = [
    {"id": "password", "name": "مولد كلمات السر", "icon": "\U0001f510", "desc": "توليد كلمات سر قوية وآمنة", "color": "#ff6b6b"},
    {"id": "qr", "name": "مولد QR Code", "icon": "\U0001f4f1", "desc": "إنشاء رموز QR لروابط ونصوص", "color": "#4ecdc4"},
    {"id": "seo", "name": "مدقق SEO", "icon": "\U0001f4ca", "desc": "تحليل وتحسين مقالاتك لمحركات البحث", "color": "#45b7d1"},
    {"id": "counter", "name": "عداد النصوص", "icon": "\U0001f4dd", "desc": "عدد الكلمات والحروف والجمل", "color": "#96ceb4"},
    {"id": "quote", "name": "اقتباسات ملهمة", "icon": "\U0001f4ad", "desc": "اقتباسات تحفيزية وحكم يوميا", "color": "#f7dc6f"},
    {"id": "color", "name": "منتقي الالوان", "icon": "\U0001f3a8", "desc": "اكتشف رموز الالوان الاحترافية", "color": "#bb8fce"},
    {"id": "text_diff", "name": "مقارنة النصوص", "icon": "\U0001f50d", "desc": "قارن بين نصين واكتشف الفروقات", "color": "#85c1e9"},
    {"id": "hash", "name": "تشفير النصوص", "icon": "\U0001f512", "desc": "تشفير نصوصك بمعايير MD5/SHA", "color": "#f1948a"},
    {"id": "text_slugs", "name": "رابط صديق", "icon": "\U0001f517", "desc": "تحويل النصوص لروابط صديقة", "color": "#a3e4d7"},
    {"id": "random_number", "name": "مولد ارقام", "icon": "\U0001f3b2", "desc": "توليد ارقام عشوائية", "color": "#f5b7b1"},
    {"id": "base64", "name": "ترميز Base64", "icon": "\U0001f521", "desc": "ترميز وفك ترميز النصوص", "color": "#aed6f1"},
    {"id": "json_format", "name": "تنسيق JSON", "icon": "\U0001f4cb", "desc": "تنسيق وتصحيح اكواد JSON", "color": "#f9e79f"},
]

QUOTES = [
    "النجاح ليس غياب الفشل بل هو الاصرار على تحقيق الهدف",
    "الاستثمار في نفسك هو افضل استثمار يمكنك القيام به",
    "لا تنتظر الفرصة بل اصنعها بنفسك",
    "كل يوم هو فرصة جديدة لتبدا من جديد",
    "التعلم المستمر هو مفتاح النجاح في العصر الرقمي",
    "الربح من الانترنت يبدا بخطوة واحدة ابدا اليوم",
    "المعرفة قوة لكن تطبيقها هو الثروة الحقيقية",
    "الصبر مفتاح النجاح والاستمرارية هي السر",
    "الطريق الى الالف ميل يبدا بخطوة واحدة",
]

def generate_password(length=20):
    chars = string.ascii_letters + string.digits + "!@#$%^&*()-_=+"
    return "".join(random.choice(chars) for _ in range(length))

@app.route("/")
def index():
    return render_template("index.html", site_name=SITE_NAME, site_desc=SITE_DESC, tools=TOOLS)

@app.route("/tool/<tool_id>")
def tool_page(tool_id):
    tool = next((t for t in TOOLS if t["id"] == tool_id), None)
    if not tool:
        return index()
    return render_template("tool.html", site_name=SITE_NAME, site_desc=SITE_DESC, tool=tool)

@app.route("/api/<tool_id>", methods=["POST"])
def api_tool(tool_id):
    data = request.get_json(silent=True) or {}
    if tool_id == "password":
        return jsonify({"result": generate_password()})
    elif tool_id == "quote":
        return jsonify({"result": random.choice(QUOTES)})
    elif tool_id == "counter":
        text = data.get("text", "")
        return jsonify({"chars": len(text), "words": len(text.split()) if text.strip() else 0})
    elif tool_id == "seo":
        title = data.get("title", "")
        content = data.get("content", "")
        score = min(100, len(title) * 3 + len(content.split()))
        return jsonify({"score": score})
    elif tool_id == "text_diff":
        t1 = set(data.get("text1", "").split())
        t2 = set(data.get("text2", "").split())
        sim = round(len(t1 & t2) / max(len(t1 | t2), 1) * 100, 1)
        return jsonify({"similarity": sim})
    elif tool_id == "hash":
        text = data.get("text", "")
        return jsonify({"md5": hashlib.md5(text.encode()).hexdigest(), "sha256": hashlib.sha256(text.encode()).hexdigest()})
    elif tool_id == "text_slugs":
        text = data.get("text", "")
        slug = re.sub(r"[^\w\s-]", "", text.lower().strip())
        slug = re.sub(r"[\s_]+", "-", slug)
        return jsonify({"slug": slug[:80]})
    elif tool_id == "random_number":
        return jsonify({"number": random.randint(int(data.get("min", 1)), int(data.get("max", 1000)))})
    elif tool_id == "base64":
        text = data.get("text", "")
        try:
            return jsonify({"decoded": base64.b64decode(text).decode()})
        except:
            return jsonify({"encoded": base64.b64encode(text.encode()).decode()})
    elif tool_id == "json_format":
        try:
            return jsonify({"formatted": json.dumps(json.loads(data.get("text", "{}")), ensure_ascii=False, indent=2), "valid": True})
        except Exception as e:
            return jsonify({"error": str(e), "valid": False})
    elif tool_id == "qr":
        qr_text = data.get("text", "")
        return jsonify({"qr_url": f"https://api.qrserver.com/v1/create-qr-code/?size=300x300&data={urllib.parse.quote(qr_text)}"})
    elif tool_id == "color":
        h = data.get("hex", "3498db").lstrip("#")
        try:
            r, g, b = int(h[:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        except:
            r, g, b = 52, 152, 219
        return jsonify({"hex": f"#{h}", "rgb": f"rgb({r},{g},{b})"})
    return jsonify({"error": "unknown tool"})

@app.route("/sitemap.xml")
def sitemap():
    urls = ["/"] + [f"/tool/{t['id']}" for t in TOOLS]
    xml = "<?xml version='1.0' encoding='UTF-8'?><urlset xmlns='http://www.sitemaps.org/schemas/sitemap/0.9'>"
    for url in urls:
        xml += f"<url><loc>{SITE_URL}{url}</loc><changefreq>weekly</changefreq><priority>0.8</priority></url>"
    return Response(xml + "</urlset>", mimetype="application/xml")

if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("CodexAI Money Platform v2.0")
    print(f"{len(TOOLS)} tools loaded - Server: http://0.0.0.0:5000")
    print("=" * 50 + "\n")
    app.run(host="0.0.0.0", port=5000, debug=True)
