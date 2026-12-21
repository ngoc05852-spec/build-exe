import ctypes
from ctypes import wintypes
import os
import random
import sys
import time

# ==================== CẤU HÌNH WIN32 ====================
user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32

WDA_NONE = 0x00000000
WDA_MONITOR = 0x00000001
WDA_EXCLUDEFROMCAPTURE = 0x00000011  # Win10 2004+ / Win11

INPUT_KEYBOARD = 1
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_UNICODE = 0x0004
VK_RETURN = 0x0D
VK_ESCAPE = 0x1B

ULONG_PTR = wintypes.WPARAM


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", wintypes.WORD),
        ("wScan", wintypes.WORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ULONG_PTR),
    ]


class INPUT_UNION(ctypes.Union):
    _fields_ = [("ki", KEYBDINPUT)]


class INPUT(ctypes.Structure):
    _fields_ = [
        ("type", wintypes.DWORD),
        ("union", INPUT_UNION),
    ]


def enable_ansi_colors():
    kernel32 = ctypes.windll.kernel32
    h_out = kernel32.GetStdHandle(-11)  # STD_OUTPUT_HANDLE
    mode = wintypes.DWORD()
    if kernel32.GetConsoleMode(h_out, ctypes.byref(mode)):
        kernel32.SetConsoleMode(h_out, mode.value | 0x0004)  # ENABLE_VIRTUAL_TERMINAL_PROCESSING


def hide_console_from_capture(enabled: bool = True) -> tuple[bool, str]:
    hwnd = kernel32.GetConsoleWindow()
    if not hwnd:
        return False, "Không tìm thấy HWND của console."

    affinity = WDA_EXCLUDEFROMCAPTURE if enabled else WDA_NONE
    ok = user32.SetWindowDisplayAffinity(hwnd, affinity)
    if ok:
        return True, "Đã bật WDA_EXCLUDEFROMCAPTURE (ẩn khỏi share màn hình)."

    # Fallback cho bản Windows cũ hơn hỗ trợ WDA_MONITOR
    if enabled:
        ok_fb = user32.SetWindowDisplayAffinity(hwnd, WDA_MONITOR)
        if ok_fb:
            return True, "Fallback WDA_MONITOR (một số app vẫn thấy khung đen)."
    return False, "Không áp dụng được DisplayAffinity trên bản OS/console này."


def send_unicode_char(char: str):
    code = ord(char)
    down = INPUT(
        type=INPUT_KEYBOARD,
        union=INPUT_UNION(ki=KEYBDINPUT(0, code, KEYEVENTF_UNICODE, 0, 0)),
    )
    up = INPUT(
        type=INPUT_KEYBOARD,
        union=INPUT_UNION(ki=KEYBDINPUT(0, code, KEYEVENTF_UNICODE | KEYEVENTF_KEYUP, 0, 0)),
    )
    arr = (INPUT * 2)(down, up)
    user32.SendInput(2, arr, ctypes.sizeof(INPUT))


def send_vk(vk: int):
    down = INPUT(
        type=INPUT_KEYBOARD,
        union=INPUT_UNION(ki=KEYBDINPUT(vk, 0, 0, 0, 0)),
    )
    up = INPUT(
        type=INPUT_KEYBOARD,
        union=INPUT_UNION(ki=KEYBDINPUT(vk, 0, KEYEVENTF_KEYUP, 0, 0)),
    )
    arr = (INPUT * 2)(down, up)
    user32.SendInput(2, arr, ctypes.sizeof(INPUT))


def esc_pressed() -> bool:
    return bool(user32.GetAsyncKeyState(VK_ESCAPE) & 0x8000)


# ==================== MENU MÀU ANSI ====================
class C:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    CYAN = "\033[96m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    MAGENTA = "\033[95m"
    WHITE = "\033[97m"


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def load_lines(path: str) -> list[str]:
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        return [line.rstrip("\r\n") for line in f if line.strip()]


def print_banner(stealth_status: str, file_path: str, line_count: int, cfg: dict):
    print(f"{C.CYAN}{C.BOLD}╔══════════════════════════════════════════════════════╗")
    print(f"║        AUTO TYPE CMD - UNICODE STEALTH TOOL          ║")
    print(f"╚══════════════════════════════════════════════════════╝{C.RESET}")
    print(f"  {C.DIM}Stealth :{C.RESET} {C.GREEN}{stealth_status}{C.RESET}")
    print(f"  {C.DIM}File    :{C.RESET} {C.WHITE}{file_path}{C.RESET} ({C.YELLOW}{line_count} dòng{C.RESET})")
    print(
        f"  {C.DIM}Delay   :{C.RESET} char {cfg['min_delay']:.3f}-{cfg['max_delay']:.3f}s | "
        f"start {cfg['start_delay']:.1f}s | line {cfg['line_delay']:.1f}s"
    )
    print(f"  {C.DIM}Enter   :{C.RESET} {'BẬT' if cfg['press_enter'] else 'TẮT'}  |  "
          f"{C.DIM}Loop:{C.RESET} {'BẬT' if cfg['loop'] else 'TẮT'}")
    print(f"{C.CYAN}────────────────────────────────────────────────────────{C.RESET}")


def run_typing(lines: list[str], cfg: dict):
    if not lines:
        print(f"{C.RED}[!] File nhay.txt trống hoặc không tồn tại.{C.RESET}")
        return

    print(f"{C.YELLOW}[i] Chuyển con trỏ vào ô nhập/CMD đích. Đếm ngược {cfg['start_delay']:.1f}s... (Nhấn ESC để dừng){C.RESET}")
    end_countdown = time.monotonic() + cfg["start_delay"]
    while time.monotonic() < end_countdown:
        if esc_pressed():
            print(f"\n{C.RED}[!] Đã hủy bởi ESC.{C.RESET}")
            return
        time.sleep(0.05)

    round_num = 0
    try:
        while True:
            round_num += 1
            print(f"\n{C.MAGENTA}=== Vòng #{round_num} ==={C.RESET}")
            for idx, text in enumerate(lines, 1):
                if esc_pressed():
                    print(f"\n{C.RED}[!] Phát hiện ESC - dừng ngay.{C.RESET}")
                    return

                print(f"{C.GREEN}[{idx}/{len(lines)}]{C.RESET} Đang gõ: {C.WHITE}{text}{C.RESET}")
                for ch in text:
                    if esc_pressed():
                        print(f"\n{C.RED}[!] Phát hiện ESC - dừng ngay.{C.RESET}")
                        return

                    send_unicode_char(ch)
                    delay = random.uniform(cfg["min_delay"], cfg["max_delay"])
                    # Nghỉ lâu hơn nhẹ sau dấu câu để giống người thật
                    if ch in ".!?,;:":
                        delay += random.uniform(0.06, 0.18)
                    time.sleep(delay)

                if cfg["press_enter"]:
                    time.sleep(random.uniform(0.05, 0.14))
                    send_vk(VK_RETURN)

                time.sleep(cfg["line_delay"])

            if not cfg["loop"]:
                break
    except KeyboardInterrupt:
        print(f"\n{C.YELLOW}[i] Đã dừng bằng Ctrl+C.{C.RESET}")

    print(f"{C.CYAN}[✓] Hoàn tất.{C.RESET}")


def main():
    if os.name != "nt":
        print("Tool này chỉ hỗ trợ Windows (Win32 API).")
        sys.exit(1)

    enable_ansi_colors()
    ok, stealth_msg = hide_console_from_capture(True)

    base_dir = os.path.dirname(
        sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__)
    )
    file_path = os.path.join(base_dir, "nhay.txt")
    cfg = {
        "start_delay": 3.0,   # Delay trước khi bắt đầu gõ ở console
        "min_delay": 0.035,   # Delay tối thiểu giữa 2 ký tự
        "max_delay": 0.11,    # Delay tối đa giữa 2 ký tự
        "line_delay": 0.6,    # Delay giữa các dòng
        "press_enter": True,
        "loop": False,
    }

    while True:
        clear_screen()
        lines = load_lines(file_path)
        print_banner(stealth_msg if ok else f"Cảnh báo: {stealth_msg}", file_path, len(lines), cfg)

        print(f"  {C.BOLD}[1]{C.RESET} Bắt đầu tự động nhập từ nhay.txt")
        print(f"  {C.BOLD}[2]{C.RESET} Chỉnh delay (start / min-max ký tự / giữa dòng)")
        print(f"  {C.BOLD}[3]{C.RESET} Bật/Tắt tự động nhấn Enter")
        print(f"  {C.BOLD}[4]{C.RESET} Bật/Tắt lặp lại (Loop)")
        print(f"  {C.BOLD}[5]{C.RESET} Bật/Tắt ẩn cửa sổ khi share màn hình")
        print(f"  {C.BOLD}[0]{C.RESET} Thoát")

        choice = input(f"\n{C.CYAN}Chọn chức năng: {C.RESET}").strip()

        if choice == "1":
            run_typing(lines, cfg)
            input(f"\n{C.DIM}Nhấn Enter để quay lại menu...{C.RESET}")
        elif choice == "2":
            try:
                cfg["start_delay"] = float(input("Delay chờ trước khi gõ (giây): ").strip())
                cfg["min_delay"] = float(input("Delay min mỗi ký tự (VD 0.03): ").strip())
                cfg["max_delay"] = float(input("Delay max mỗi ký tự (VD 0.12): ").strip())
                if cfg["max_delay"] < cfg["min_delay"]:
                    cfg["max_delay"] = cfg["min_delay"]
                cfg["line_delay"] = float(input("Delay giữa các dòng (giây): ").strip())
            except ValueError:
                print(f"{C.RED}[!] Nhập số không hợp lệ.{C.RESET}")
                time.sleep(1.2)
        elif choice == "3":
            cfg["press_enter"] = not cfg["press_enter"]
        elif choice == "4":
            cfg["loop"] = not cfg["loop"]
        elif choice == "5":
            ok = not ok
            applied, msg = hide_console_from_capture(ok)
            stealth_msg = msg if applied else f"Lỗi: {msg}"
        elif choice == "0":
            break


if __name__ == "__main__":
    main()
