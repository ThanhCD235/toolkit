import tkinter as tk
from tkinter import scrolledtext
import threading
import queue
import asyncio
import os
import subprocess
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import pyautogui
from PIL import Image
import google.generativeai as genai

# --- CONFIGURATION ---
BOT_TOKEN = "8675864798:AAF09bqK5TiET7diS13yvpvd4E2TOeqRDHw"
GEMINI_API_KEY = "AIzaSyCthyrXofpopI2nEOTi5zxQpYMaHGG50cA"

# Sửa thành danh sách (list) các ID được phép, ví dụ: [123456789]
ALLOWED_USER_IDS = [] 

# Cấu hình Gemini API
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-2.0-flash')

SYSTEM_INSTRUCTION = """Bạn là trợ lý ảo điều khiển máy tính Windows thông qua Telegram.
Khi người dùng yêu cầu thực hiện một hành động trên máy tính, bạn hãy phân tích và trả về lệnh tương ứng.
Quy tắc:
1. Nếu yêu cầu là chụp ảnh màn hình, trả về DUY NHẤT: [ACTION] SCREENSHOT
2. Nếu yêu cầu là một lệnh trên máy tính (như mở file, xem thư mục, tắt máy tính, lấy thông tin hệ thống,...), hãy viết ra lệnh CMD hoặc PowerShell. Trả về DUY NHẤT format: [CMD] <câu lệnh>
3. Nếu đó là trò chuyện bình thường (ví dụ chào hỏi, hỏi thông tin chung), hãy giao tiếp thân thiện.
Lưu ý: Chỉ trả về nội dung lệnh trong format [CMD] mà KHÔNG bao gồm markdown block hay giải thích.
Ví dụ nếu hỏi xem ổ C có gì, trả về: [CMD] dir C:\\"""

# --- GUI LOG WINDOW ---
class LogWindow(tk.Tk):
    def __init__(self, log_queue):
        super().__init__()
        self.title("Telegram PC Controller - Log")
        self.geometry("650x500")
        self.log_queue = log_queue
        
        lbl_title = tk.Label(self, text="Hệ thống điều khiển máy tính bằng Telegram (Có AI)", font=("Arial", 14, "bold"))
        lbl_title.pack(pady=10)

        self.log_area = scrolledtext.ScrolledText(self, wrap=tk.WORD, font=("Consolas", 10), bg="black", fg="lightgreen")
        self.log_area.pack(padx=10, pady=(0, 10), fill=tk.BOTH, expand=True)
        self.log_area.config(state=tk.DISABLED)
        
        self.log_message("[SYSTEM] Cửa sổ hệ thống khởi động. Đang khởi tạo bot...")
        self.after(100, self.process_log_queue)

    def log_message(self, msg):
        self.log_area.config(state=tk.NORMAL)
        self.log_area.insert(tk.END, msg + "\n")
        self.log_area.yview(tk.END)
        self.log_area.config(state=tk.DISABLED)

    def process_log_queue(self):
        try:
            while True:
                msg = self.log_queue.get_nowait()
                self.log_message(msg)
        except queue.Empty:
            pass
        finally:
            self.after(100, self.process_log_queue)

log_queue = queue.Queue()

def log(msg):
    log_queue.put(msg)
    try:
        print(msg)
    except UnicodeEncodeError:
        print(msg.encode('ascii', 'ignore').decode('ascii'))

# --- THỰC THI LỆNH TÁCH BIỆT ---
async def execute_cmd_and_reply(command: str, update: Update):
    log(f"[SYSTEM] Đang chạy lệnh: {command}")
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=15)
        output = result.stdout if result.stdout else result.stderr
        if not output:
            output = "Lệnh đã chạy hoàn tất."
    except subprocess.TimeoutExpired:
        output = "Lệnh chạy quá lâu (Timeout 15s)."
        log(f"[ERROR] Timeout cho lệnh: {command}")
    except Exception as e:
        output = str(e)
        log(f"[ERROR] Exec command: {e}")
        
    log(f"[SYSTEM] Lệnh '{command}' hoàn tất. Độ dài output: {len(output)}")
    
    if len(output) > 4000:
        output = output[:4000] + "\n\n...[TRUNCATED]"
    
    html_output = output.replace('<', '&lt;').replace('>', '&gt;')
    await update.message.reply_text(f"Kết quả chạy `{command}`:\n<pre>{html_output}</pre>", parse_mode='HTML')

# --- TELEGRAM BOT HANDLERS ---
def check_permission(user_id):
    if ALLOWED_USER_IDS and user_id not in ALLOWED_USER_IDS:
        return False
    return True

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    log(f"[BOT] Nhận lệnh /start từ {user.first_name} (ID: {user.id})")
    
    if not check_permission(user.id):
        await update.message.reply_text("Bạn không có quyền truy cập bot này.")
        return
        
    await update.message.reply_text(
        "👋 Xin chào! Tôi là Bot AI điều khiển máy tính.\n"
        "Bạn có thể nhắn yêu cầu tự nhiên (VD: 'chụp màn hình cho tôi', 'ổ đĩa D có gì', 'mở xem mạng').\n"
        "Tôi sẽ dùng não AI hiểu lệnh và điều khiển PC của bạn! 🚀"
    )

async def auto_screenshot(update: Update):
    user = update.effective_user
    log(f"[BOT] Nhận diện hành động Chụp ảnh màn hình từ {user.first_name}.")
    try:
        screenshot_path = "screenshot.png"
        pyautogui.screenshot(screenshot_path)
        log("[BOT] Thu thập ảnh xong, đang gửi qua tin nhắn...")
        
        with open(screenshot_path, 'rb') as photo:
            await update.message.reply_photo(photo=photo, caption="Ảnh màn hình hiện tại của bạn")
        os.remove(screenshot_path)
        log("[BOT] Tiến trình chụp màn hình hoàn tất.")
    except Exception as e:
        log(f"[ERROR] Lỗi module chụp ảnh: {e}")
        await update.message.reply_text(f"Không thể chụp màn hình: {e}")

async def screenshot_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not check_permission(update.effective_user.id): return
    await auto_screenshot(update)

async def run_cmd_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not check_permission(user.id): return
    
    command = " ".join(context.args)
    if not command:
        await update.message.reply_text("Vui lòng nhập lệnh. Ví dụ: /cmd dir")
        return
    await execute_cmd_and_reply(command, update)

# MODULE NATURAL LANGUAGE (GEMINI AI)
async def handle_natural_language(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    text = update.message.text
    if not check_permission(user.id): return
    
    log(f"\n[AI] Người dùng hỏi: {text}")
    await update.message.reply_chat_action("typing")
    
    try:
        prompt = f"{SYSTEM_INSTRUCTION}\n\n[USER]: {text}"
        response = model.generate_content(prompt)
        ai_text = response.text.strip()
        
        if "[ACTION] SCREENSHOT" in ai_text:
            log("[AI] Suy luận ra kết quả: Y/C Chụp ảnh màn hình.")
            await auto_screenshot(update)
        elif "[CMD]" in ai_text:
            cmd_line = ai_text.split("[CMD]")[1].strip()
            # Xóa bỏ syntax markdown (nếu AI cố tình format code)
            cmd_line = cmd_line.replace("```bat", "").replace("```cmd", "").replace("```", "").strip()
            log(f"[AI] Suy luận ra kết quả: Y/C Chạy lệnh CMD/PowerShell -> `{cmd_line}`")
            await execute_cmd_and_reply(cmd_line, update)
        else:
            log("[AI] Suy luận ra kết quả: Phản hồi ngôn ngữ tự nhiên.")
            await update.message.reply_text(ai_text)
            
    except Exception as e:
        log(f"[ERROR] Lỗi gọi Gemini API: {e}")
        await update.message.reply_text("Không thể kết nối module AI. Lỗi: " + str(e))

# --- MAIN SYSTEM ---
def start_bot_worker():
    log("[SYSTEM] Đang cài đặt Application Token Telegram...")
    try:
        app = Application.builder().token(BOT_TOKEN).build()
        
        app.add_handler(CommandHandler("start", start))
        app.add_handler(CommandHandler("screenshot", screenshot_cmd))
        app.add_handler(CommandHandler("cmd", run_cmd_command))
        
        # Listener bắt tin nhắn chữ text thông thường đưa cho AI phân tích
        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_natural_language))
        
        log("[SYSTEM] Nền tảng Bot & AI Agent kết nối thành công! Bắt đầu lấy dữ liệu (Polling)...")
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        app.run_polling(close_loop=False)
    except Exception as e:
        log(f"[CRITICAL ERR] Lỗi luồng background bot: {e}")

def main():
    bot_thread = threading.Thread(target=start_bot_worker, daemon=True)
    bot_thread.start()
    
    app = LogWindow(log_queue)
    app.mainloop()

if __name__ == "__main__":
    main()
