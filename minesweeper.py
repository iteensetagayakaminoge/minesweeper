import tkinter as tk
import random
from tkinter import messagebox

# ゲームの設定
GRID_SIZE = 10  # グリッドの大きさ (10x10)
NUM_MINES = 10  # 地雷の数
CELL_SIZE = 30  # セルのピクセルサイズ

class Minesweeper:
    def __init__(self, root):
        self.root = root
        self.root.title("マインスイーパ・レトロエディション")
        
        self.grid = [[0 for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        self.mines = set()
        self.revealed = [[False for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        self.flags = [[False for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        self.game_over = False
        
        self.create_widgets()
        self.setup_game()

    def create_widgets(self):
        # メインフレーム
        self.frame = tk.Frame(self.root)
        self.frame.pack(padx=10, pady=10)
        
        self.buttons = [[None for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        
        # レトロなフォント設定
        self.retro_font = ("Courier New", 14, "bold")
        self.digit_font = ("Courier New", 16, "bold")
        
        # ボタンの生成
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                btn = tk.Button(self.frame, text="", width=2, height=1,
                                font=self.retro_font,
                                bg="#ddd", # セルの基本色（未開封）
                                relief="raised")
                # 左クリックでセルを開く
                btn.bind("<Button-1>", lambda event, r=r, c=c: self.left_click(r, c))
                # 右クリックでフラグ
                btn.bind("<Button-3>", lambda event, r=r, c=c: self.right_click(r, c))
                btn.grid(row=r, column=c, sticky="nsew")
                self.buttons[r][c] = btn

        # グリッドの大きさを調整
        for i in range(GRID_SIZE):
            self.frame.grid_rowconfigure(i, weight=1)
            self.frame.grid_columnconfigure(i, weight=1)

    def setup_game(self):
        # 地雷の配置
        mines_placed = 0
        while mines_placed < NUM_MINES:
            r = random.randint(0, GRID_SIZE - 1)
            c = random.randint(0, GRID_SIZE - 1)
            if (r, c) not in self.mines:
                self.mines.add((r, c))
                self.grid[r][c] = -1  # -1 は地雷を示す
                mines_placed += 1
        
        # 周囲の地雷数を計算
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                if self.grid[r][c] != -1:
                    self.grid[r][c] = self.count_adjacent_mines(r, c)

    def count_adjacent_mines(self, r, c):
        count = 0
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0: continue
                nr, nc = r + dr, c + dc
                if 0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE and self.grid[nr][nc] == -1:
                    count += 1
        return count

    def left_click(self, r, c):
        if self.game_over or self.revealed[r][c] or self.flags[r][c]:
            return
        
        self.revealed[r][c] = True
        btn = self.buttons[r][c]
        
        # レトロな開封エフェクト（凹ませる）
        btn.config(relief="sunken", bg="#bbb")
        
        if self.grid[r][c] == -1:
            # 地雷を踏んだ
            self.game_over = True
            btn.config(text="*", bg="red", fg="white")
            self.show_all_mines()
            messagebox.showinfo("ゲームオーバー", "地雷を踏んでしまいました...")
        elif self.grid[r][c] == 0:
            # 0の場合は、周囲の0を連鎖的に開く
            btn.config(text="", bg="#bbb")
            self.reveal_adjacent_zeros(r, c)
            self.check_win()
        else:
            # 数字を表示
            num = self.grid[r][c]
            # 数字ごとに色を変える（レトロゲーム風）
            colors = ["", "blue", "green", "red", "darkblue", "brown", "cyan", "black", "grey"]
            btn.config(text=str(num), fg=colors[num], font=self.digit_font)
            self.check_win()

    def reveal_adjacent_zeros(self, r, c):
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0: continue
                nr, nc = r + dr, c + dc
                if 0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE:
                    self.left_click(nr, nc)

    def right_click(self, r, c):
        if self.game_over or self.revealed[r][c]:
            return
        
        btn = self.buttons[r][c]
        if self.flags[r][c]:
            self.flags[r][c] = False
            btn.config(text="", fg="black", bg="#ddd")
        else:
            self.flags[r][c] = True
            btn.config(text="!", fg="red", font=self.retro_font)

    def show_all_mines(self):
        for (r, c) in self.mines:
            if not self.flags[r][c]:
                self.buttons[r][c].config(text="*", bg="red", fg="white", relief="sunken")

    def check_win(self):
        # 地雷以外のすべてのセルが開かれたか確認
        revealed_count = sum(row.count(True) for row in self.revealed)
        if revealed_count == (GRID_SIZE * GRID_SIZE - NUM_MINES):
            self.game_over = True
            messagebox.showinfo("クリア！", "おめでとうございます！すべての地雷を回避しました！")

if __name__ == "__main__":
    root = tk.Tk()
    game = Minesweeper(root)
    root.mainloop()
