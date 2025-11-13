# 간단한 윈도우용 지뢰찾기 (tkinter)
# 사용법: 이 파일을 minesweeper_windows.py로 저장한 뒤, Python 3으로 실행하세요.
# 예: python minesweeper_windows.py
#
# 특징:
# - 왼쪽 클릭: 칸 열기
# - 오른쪽 클릭: 깃발(플래그) 토글
# - 난이도 선택(초급/중급/고급/사용자 정의)
# - 타이머 및 남은 지뢰 수 표시
# - 승리/패배 처리 및 재시작 버튼
#
# 작성: ChatGPT (한국어 도움말 포함)
# Windows의 기본 Python 설치(tkinter 포함)에서 동작합니다.

import tkinter as tk
from tkinter import simpledialog, messagebox
import random
import time
import sys

# 셀 상태를 저장하는 간단한 클래스
class Cell:
    def __init__(self):
        self.is_mine = False
        self.adjacent = 0
        self.revealed = False
        self.flagged = False

class MinesweeperGUI:
    def __init__(self, master):
        self.master = master
        master.title("지뢰찾기 (Minesweeper)")

        # 기본 난이도: 초급
        self.rows = 9
        self.cols = 9
        self.mines = 10

        # GUI 상태
        self.buttons = []
        self.grid = []
        self.start_time = None
        self.timer_job = None
        self.game_over_flag = False

        # 상단 프레임: 상태 표시 및 버튼
        top_frame = tk.Frame(master)
        top_frame.pack(padx=5, pady=5, anchor="n")

        self.mine_label = tk.Label(top_frame, text=f"지뢰: {self.mines}", width=10, font=("Helvetica", 12))
        self.mine_label.pack(side="left", padx=5)

        self.timer_label = tk.Label(top_frame, text="시간: 00:00", width=12, font=("Helvetica", 12))
        self.timer_label.pack(side="left", padx=5)

        restart_btn = tk.Button(top_frame, text="다시시작", command=self.reset_game)
        restart_btn.pack(side="left", padx=5)

        diff_btn = tk.Menubutton(top_frame, text="난이도 ▼", relief="raised")
        diff_menu = tk.Menu(diff_btn, tearoff=False)
        diff_menu.add_command(label="초급 (9x9, 10)", command=lambda: self.set_difficulty(9,9,10))
        diff_menu.add_command(label="중급 (16x16, 40)", command=lambda: self.set_difficulty(16,16,40))
        diff_menu.add_command(label="고급 (16x30, 99)", command=lambda: self.set_difficulty(16,30,99))
        diff_menu.add_separator()
        diff_menu.add_command(label="사용자 정의...", command=self.custom_difficulty)
        diff_btn.config(menu=diff_menu)
        diff_btn.pack(side="left", padx=5)

        # 보드 프레임
        self.board_frame = tk.Frame(master)
        self.board_frame.pack(padx=5, pady=5)

        # 초기 게임 생성
        self.create_board()

    def set_difficulty(self, r, c, m):
        self.rows = r
        self.cols = c
        self.mines = m
        self.reset_game()

    def custom_difficulty(self):
        # 사용자에게 행/열/지뢰 수를 물음
        try:
            r = simpledialog.askinteger("행 수", "행 수를 입력하세요 (5-40):", parent=self.master, minvalue=5, maxvalue=40)
            if r is None:
                return
            c = simpledialog.askinteger("열 수", "열 수를 입력하세요 (5-60):", parent=self.master, minvalue=5, maxvalue=60)
            if c is None:
                return
            max_mines = r * c - 1
            m = simpledialog.askinteger("지뢰 수", f"지뢰 수를 입력하세요 (1-{max_mines}):", parent=self.master, minvalue=1, maxvalue=max_mines)
            if m is None:
                return
            self.rows, self.cols, self.mines = r, c, m
            self.reset_game()
        except Exception as e:
            messagebox.showerror("오류", str(e))

    def create_board(self):
        # 기존 보드 제거
        for widget in self.board_frame.winfo_children():
            widget.destroy()

        self.buttons = [[None for _ in range(self.cols)] for _ in range(self.rows)]
        self.grid = [[Cell() for _ in range(self.cols)] for _ in range(self.rows)]
        self.game_over_flag = False

        # 셀 크기 자동 조절(너무 클 경우 작게)
        # 기본 폰트 사이즈를 줄여 큰 보드에서도 들어가게 함
        if self.rows * self.cols > 400:
            btn_width = 2
            btn_height = 1
            font_size = 8
        elif self.rows * self.cols > 200:
            btn_width = 3
            btn_height = 1
            font_size = 9
        else:
            btn_width = 3
            btn_height = 1
            font_size = 11

        for r in range(self.rows):
            for c in range(self.cols):
                b = tk.Button(self.board_frame, width=btn_width, height=btn_height, font=("Helvetica", font_size),
                              relief="raised")
                b.grid(row=r, column=c)
                # 바인딩: 왼쪽 클릭과 오른쪽 클릭
                b.bind("<Button-1>", lambda e, rr=r, cc=c: self.on_left_click(rr, cc))
                b.bind("<Button-3>", lambda e, rr=r, cc=c: self.on_right_click(rr, cc))
                # Windows에서 트랙패드나 다른 환경에서 우클릭을 못하는 경우를 대비해 Shift+왼쪽 클릭으로도 플래그
                b.bind("<Shift-Button-1>", lambda e, rr=r, cc=c: self.on_right_click(rr, cc))
                self.buttons[r][c] = b

        # 타이머 초기화
        self.start_time = None
        self.update_timer_label(0)
        if self.timer_job:
            self.master.after_cancel(self.timer_job)
            self.timer_job = None

        # 지뢰 레이블 업데이트
        self.update_mine_label()

    def reset_game(self):
        # 게임 재설정: 보드 재생성 및 초기화
        self.create_board()
        # 지뢰는 첫 클릭까지 배치하지 않는 전통적 동작을 구현 (첫 클릭 안전)
        # 여기서는 배치 지연 로직을 사용. place_mines는 첫 클릭 좌표를 받아야 함.
        # 이를 위해 처음 클릭 전까지는 지뢰 미배치 상태로 둔다.
        self.mines_placed = False

    def place_mines(self, safe_r, safe_c):
        # safe_r, safe_c 위치와 그 인접 칸들에는 지뢰를 놓지 않음
        positions = [(r, c) for r in range(self.rows) for c in range(self.cols)]
        forbidden = set()
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                rr = safe_r + dr
                cc = safe_c + dc
                if 0 <= rr < self.rows and 0 <= cc < self.cols:
                    forbidden.add((rr, cc))
        available = [p for p in positions if p not in forbidden]
        chosen = random.sample(available, self.mines)
        for (r, c) in chosen:
            self.grid[r][c].is_mine = True

        # 인접 지뢰 수 계산
        for r in range(self.rows):
            for c in range(self.cols):
                if self.grid[r][c].is_mine:
                    continue
                cnt = 0
                for dr in (-1, 0, 1):
                    for dc in (-1, 0, 1):
                        if dr == 0 and dc == 0:
                            continue
                        rr = r + dr
                        cc = c + dc
                        if 0 <= rr < self.rows and 0 <= cc < self.cols:
                            if self.grid[rr][cc].is_mine:
                                cnt += 1
                self.grid[r][c].adjacent = cnt

        self.mines_placed = True

    def on_left_click(self, r, c):
        if self.game_over_flag:
            return
        # 첫 클릭이면 지뢰 배치 (첫 클릭 안전 보장)
        if not getattr(self, "mines_placed", False):
            self.place_mines(r, c)
            self.start_timer()

        cell = self.grid[r][c]
        if cell.flagged or cell.revealed:
            return

        if cell.is_mine:
            # 폭발: 게임 오버
            self.reveal_all_mines(trigger_r=r, trigger_c=c)
            self.game_over(False)
        else:
            self.reveal_cell(r, c)
            if self.check_win():
                self.game_over(True)

    def on_right_click(self, r, c):
        if self.game_over_flag:
            return
        cell = self.grid[r][c]
        if cell.revealed:
            return
        cell.flagged = not cell.flagged
        self.update_button(r, c)
        self.update_mine_label()
        if self.check_win():
            self.game_over(True)

    def reveal_cell(self, r, c):
        cell = self.grid[r][c]
        if cell.revealed or cell.flagged:
            return
        cell.revealed = True
        self.update_button(r, c)
        # 0이면 주변 자동 개방 (flood fill)
        if cell.adjacent == 0:
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    rr = r + dr
                    cc = c + dc
                    if 0 <= rr < self.rows and 0 <= cc < self.cols:
                        if not self.grid[rr][cc].revealed:
                            self.reveal_cell(rr, cc)

    def reveal_all_mines(self, trigger_r=None, trigger_c=None):
        for r in range(self.rows):
            for c in range(self.cols):
                cell = self.grid[r][c]
                if cell.is_mine:
                    # 폭발 칸은 강조
                    b = self.buttons[r][c]
                    try:
                        if r == trigger_r and c == trigger_c:
                            b.config(text="💥", bg="red", disabledforeground="black")
                        else:
                            b.config(text="💣", disabledforeground="black")
                    except tk.TclError:
                        # 이모지가 깨질 경우 대체 문자
                        if r == trigger_r and c == trigger_c:
                            b.config(text="X", bg="red", disabledforeground="black")
                        else:
                            b.config(text="*", disabledforeground="black")
                    b.config(state="disabled", relief="sunken")
                else:
                    # 지뢰가 아닌데 깃발이 잘못 꽂힌 경우 표시
                    if self.grid[r][c].flagged and not self.grid[r][c].is_mine:
                        b = self.buttons[r][c]
                        b.config(text="✖", fg="orange")

    def update_button(self, r, c):
        cell = self.grid[r][c]
        b = self.buttons[r][c]
        if cell.revealed:
            b.config(relief="sunken", state="disabled", bg="#d9d9d9")
            if cell.is_mine:
                try:
                    b.config(text="💣")
                except tk.TclError:
                    b.config(text="*")
            else:
                if cell.adjacent > 0:
                    color = self.get_number_color(cell.adjacent)
                    b.config(text=str(cell.adjacent), fg=color, font=("Helvetica", 11, "bold"))
                else:
                    b.config(text="")
        else:
            # 미개방
            if cell.flagged:
                try:
                    b.config(text="🚩", fg="red")
                except tk.TclError:
                    b.config(text="F", fg="red")
            else:
                b.config(text="", fg="black", state="normal", relief="raised", bg="SystemButtonFace")

    def get_number_color(self, n):
        # 숫자 색상 (전통적인 지뢰찾기 색감 일부 재현)
        colors = {
            1: "blue",
            2: "green",
            3: "red",
            4: "darkblue",
            5: "darkred",
            6: "teal",
            7: "black",
            8: "grey",
        }
        return colors.get(n, "black")

    def update_mine_label(self):
        # 남은 지뢰 수 = 전체 지뢰 수 - 현재 깃발 수
        flags = sum(1 for r in range(self.rows) for c in range(self.cols) if self.grid[r][c].flagged)
        remaining = self.mines - flags
        if remaining < 0:
            remaining = 0
        self.mine_label.config(text=f"지뢰: {remaining}")

    def check_win(self):
        # 모든 비지뢰 칸이 열렸는지 확인
        for r in range(self.rows):
            for c in range(self.cols):
                cell = self.grid[r][c]
                if not cell.is_mine and not cell.revealed:
                    return False
        return True

    def game_over(self, won):
        self.game_over_flag = True
        self.stop_timer()
        if won:
            elapsed = int(time.time() - self.start_time) if self.start_time else 0
            messagebox.showinfo("승리!", f"축하합니다! 모든 지뢰를 찾았습니다.\n시간: {elapsed}초")
            # 모든 지뢰에 깃발을 세팅(선택적)
            for r in range(self.rows):
                for c in range(self.cols):
                    if self.grid[r][c].is_mine:
                        self.grid[r][c].flagged = True
                        self.update_button(r, c)
            self.update_mine_label()
        else:
            messagebox.showerror("패배", "지뢰를 밟았습니다! 게임 오버.")
            # 모든 칸을 비활성화
            for r in range(self.rows):
                for c in range(self.cols):
                    self.buttons[r][c].config(state="disabled")

    def start_timer(self):
        if self.start_time is None:
            self.start_time = time.time()
            self.schedule_timer()

    def schedule_timer(self):
        if self.start_time is None:
            return
        elapsed = int(time.time() - self.start_time)
        self.update_timer_label(elapsed)
        self.timer_job = self.master.after(1000, self.schedule_timer)

    def stop_timer(self):
        if self.timer_job:
            self.master.after_cancel(self.timer_job)
            self.timer_job = None

    def update_timer_label(self, seconds):
        m = seconds // 60
        s = seconds % 60
        self.timer_label.config(text=f"시간: {m:02d}:{s:02d}")

def main():
    root = tk.Tk()
    # 윈도우 크기 자동 조절을 위해 최소 크기 설정 (너무 큰 보드는 스크롤을 사용하지 않음)
    app = MinesweeperGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
