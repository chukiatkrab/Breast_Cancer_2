import os
from dotenv import load_dotenv
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse

from linebot import LineBotApi, WebhookHandler
from linebot.models import MessageEvent, TextMessage, TextSendMessage
from linebot.exceptions import InvalidSignatureError

# --- Load env ---
load_dotenv()
LINE_CHANNEL_ACCESS_TOKEN = os.getenv("LINE_CHANNEL_ACCESS_TOKEN", "")
LINE_CHANNEL_SECRET = os.getenv("LINE_CHANNEL_SECRET", "")

if not LINE_CHANNEL_ACCESS_TOKEN or not LINE_CHANNEL_SECRET:
    raise RuntimeError("Please set LINE_CHANNEL_ACCESS_TOKEN and LINE_CHANNEL_SECRET in .env")

# --- App / LINE clients ---
app = FastAPI()
line_bot_api = LineBotApi(LINE_CHANNEL_ACCESS_TOKEN)
handler = WebhookHandler(LINE_CHANNEL_SECRET)

# --- Health check (ทดสอบเว็บ) ---
@app.get("/")
def root():
    return {"message": "LINE bot is ready"}

@app.get("/health")
def health():
    return JSONResponse({"status": "ok"})

# --- LINE Webhook endpoint ---
@app.post("/callback")
async def callback(request: Request):
    # LINE จะส่ง header นี้มาเพื่อยืนยันตัวตน
    signature = request.headers.get("X-Line-Signature", "")
    body = await request.text()

    try:
        handler.handle(body, signature)
    except InvalidSignatureError:
        # เซ็นผิด (เช่น secret ไม่ตรง)
        raise HTTPException(status_code=400, detail="Invalid signature")

    return "OK"

# --- เมื่อมีข้อความเข้า (Echo กลับ) ---
@handler.add(MessageEvent, message=TextMessage)
def handle_text_message(event):
    user_text = event.message.text.strip()

    # ตัวอย่างโต้ตอบเบื้องต้น
    if user_text in ["เมนู", "menu", "rich menu"]:
        reply = "เมนูหลัก: 1) เลือกสินค้าตามภาค 2) โปรพิเศษ 3) วิธีสั่งซื้อ 4) ติดต่อเรา"
    else:
        reply = f"คุณพิมพ์ว่า: {user_text}\n(นี่คือบอททดสอบ — เดี๋ยวเราจะอัปเกรดให้ฉลาดขึ้น)"

    line_bot_api.reply_message(event.reply_token, TextSendMessage(text=reply))
