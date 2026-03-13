import os
import openai
import asyncio
from quart import Quart, request
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# 获取 Telegram Token 和 OpenAI API 密钥
TOKEN = os.getenv("BOT_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# 初始化 OpenAI
openai.api_key = OPENAI_API_KEY

# 初始化 Quart 应用（支持异步）
app = Quart(__name__)

# 定义 /start 命令
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("你好！发送红包监控或者消息给我，我会帮你生成 ChatGPT 的回答 🤖")

# 定义聊天功能
async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_message = update.message.text  # 获取用户输入

    # 调用 OpenAI API 获取回答
    response = openai.Completion.create(
        model="gpt-3.5-turbo",  # 或者使用 gpt-4 需要不同模型名称
        prompt=user_message,
        max_tokens=150,
        temperature=0.7
    )

    bot_reply = response.choices[0].text.strip()  # 获取 ChatGPT 的回复
    await update.message.reply_text(bot_reply)  # 发送回复给用户

# 监听红包
async def monitor_red_packet(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # 检查是否包含监控的关键词，如 "hb" 或 "HB" 后面加空格
    if update.message.text and any(keyword in update.message.text.lower() for keyword in ["hb ", "hb", "红包"]):
        # 监控到红包信息时，自动回复
        await update.message.reply_text("发现红包，快抢！🎉💰")
    else:
        await chat(update, context)

# 创建 Telegram 应用
application = ApplicationBuilder().token(TOKEN).build()

# 添加命令处理器
application.add_handler(CommandHandler("start", start))
application.add_handler(CommandHandler("chat", chat))  # 新增聊天命令
application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, monitor_red_packet))  # 监听红包消息

# 设置 Webhook
@app.route("/", methods=["GET"])
async def home():
    return "Bot is running!"

@app.route("/webhook", methods=["POST"])
async def webhook():
    data = await request.get_json(force=True)
    update = Update.de_json(data, application.bot)
    await application.process_update(update)
    return "ok"

# 使用 asyncio 运行 Quart 应用
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)