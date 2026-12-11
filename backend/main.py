from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from pypinyin import lazy_pinyin, Style
from snownlp import SnowNLP
from storage import init_db,save_record, get_history
from datetime import datetime, timezone


init_db()  # 初始化数据库（如果不存在就创建）

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    # 本地开发用正则放行 localhost / 127.0.0.1 的任意端口：
    # Next 发现 3000 被占用时会自动跳到 3001、3002……，写死端口每次都要回来改白名单，
    # 而且 localhost 和 127.0.0.1 在浏览器眼里本来就是两个不同的 Origin。
    # 上线时把这段换成写死的域名，别把整条正则带上去。
    allow_origin_regex=r"^http://(localhost|127\.0\.0\.1):\d+$",
    allow_methods=["GET", "POST"],
)



profile = {
    "heroTitle": "关于我",
    "heroSubtitle": "项目，创意，灵感，心得，我的作品",
    "featuredWork": {
        "kicker": "作品",
        "title": "文字实验室",
        "copy": "拼音和情绪，挖掘中文里的细节",
        "linkLabel": "打开作品",
    },
    "identity": {
        "motto": "已识乾坤大，尤怜草木青",
        "learning": "零到全栈",
    },
}
class AnalyzeRequest(BaseModel):
    text: str


@app.get("/api/profile")
def get_profile():
    return profile
def score_label(score):
    if score >= 0.6:
        return "偏积极"
    elif score <= 0.4:
        return "偏消极"
    else:
        return "中性"

@app.post("/api/analyze")
def analyze(req: AnalyzeRequest):
    text = req.text
    score = round(SnowNLP(text).sentiments, 2)
    result = {
        "text": text,
        "score": score,
        "label": score_label(score),
        "pinyin": " ".join(lazy_pinyin(text, style=Style.TONE)),
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),  # ← 新增
    }
    save_record(result)                                                          # ← 存档到文件
    return result

@app.get("/api/history")
def history():
    return get_history(limit=2)  # 只返回最近的 2 条记录