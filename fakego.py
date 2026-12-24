import pyautogui
import time
import sys
import os

# ----- Cấu hình -----
DELAY_BEFORE_START = 5      # giây chờ trước khi bắt đầu gõ (để chuyển qua cửa sổ đích)
CHAR_INTERVAL = 0.05        # khoảng cách giữa các ký tự (giây) - chỉnh để gõ nhanh/chậm
FILE_NAME = "nhay.txt"


def get_script_dir() -> str:
    """Trả về thư mục chứa script, hoạt động cả khi đóng gói .exe"""
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def read_content(file_path: str) -> str:
    if not os.path.isfile(file_path):
        print(f"[LOI] Khong tim thay file: {file_path}")
        sys.exit(1)
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def countdown(seconds: int):
    print(f"Chuan bi go trong {seconds} giay... Hay click vao cua so can go.")
    for i in range(seconds, 0, -1):
        print(f"  {i}...")
        time.sleep(1)
    print("Bat dau go!")


def type_content(content: str, interval: float):
    """Gõ từng ký tự một, giữ nguyên xuống dòng."""
    for line in content.splitlines(keepends=False):
        if line.strip() == "" and line == "":
            continue
        pyautogui.typewrite(line, interval=interval)
        pyautogui.press("enter")


def main():
    script_dir = get_script_dir()
    file_path = os.path.join(script_dir, FILE_NAME)

    content = read_content(file_path)
    if not content.strip():
        print("[LOI] File rong, khong co gi de go.")
        sys.exit(1)

    countdown(DELAY_BEFORE_START)
    type_content(content, CHAR_INTERVAL)
    print("Da go xong toan bo noi dung.")


if __name__ == "__main__":
    main()