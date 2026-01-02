import tkinter as tk
import random
from tkinter import messagebox

# --- CẤU HÌNH ---
WIDTH = 10
HEIGHT = 10
NUM_MINES = 15

# Màu sắc
COLOR_PLAYER = "blue"
COLOR_TREASURE = "gold"
COLOR_MINE = "lightsalmon"  # Màu mìn (để bạn dễ test, muốn ẩn thì đổi thành lightgray)
COLOR_EMPTY = "lightgray"
COLOR_TEXT = "black"

class ReplayableGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Treasure Hunt - Có thể chơi lại")
        
        # Tạo giao diện lưới (chỉ tạo 1 lần duy nhất)
        self.cells = []
        self.create_board_ui()
        
        # Bắt đầu ván game đầu tiên
        self.start_new_game()
        
        # Lắng nghe phím
        self.root.bind("<Key>", self.handle_keypress)

    def start_new_game(self):
        """Hàm này dùng để reset toàn bộ dữ liệu game về ban đầu"""
        self.player_pos = [0, 0]
        self.treasure_pos = [WIDTH - 1, HEIGHT - 1]
        self.game_over = False
        
        # 1. Tính toán lại đường đi an toàn mới
        self.safe_path_cells = self.generate_guaranteed_path()
        
        # 2. Rải lại mìn ngẫu nhiên mới
        self.mines = self.generate_mines_avoiding_path()
        
        # 3. Cập nhật lại màu sắc màn hình
        self.update_ui()

    def generate_guaranteed_path(self):
        """Tạo đường đi an toàn (Thuật toán Random Walk)"""
        path = set()
        cx, cy = 0, 0
        tx, ty = WIDTH - 1, HEIGHT - 1
        path.add((cx, cy))

        while (cx, cy) != (tx, ty):
            moves = []
            if cx < tx: moves.append((1, 0)) # Sang phải
            if cy < ty: moves.append((0, 1)) # Xuống dưới
            
            dx, dy = random.choice(moves)
            cx += dx
            cy += dy
            path.add((cx, cy))
        return path

    def generate_mines_avoiding_path(self):
        """Tạo mìn tránh đường an toàn"""
        mines = set()
        while len(mines) < NUM_MINES:
            mx = random.randint(0, WIDTH - 1)
            my = random.randint(0, HEIGHT - 1)
            pos = (mx, my)
            
            if (pos not in self.safe_path_cells) and (pos not in mines):
                mines.add(pos)
        return mines

    def create_board_ui(self):
        """Chỉ vẽ khung ô vuông 1 lần lúc mở app"""
        for y in range(HEIGHT):
            row_cells = []
            for x in range(WIDTH):
                lbl = tk.Label(self.root, width=4, height=2, 
                               bg=COLOR_EMPTY, relief="raised", 
                               font=("Arial", 10, "bold"))
                lbl.grid(row=y, column=x, padx=1, pady=1)
                row_cells.append(lbl)
            self.cells.append(row_cells)

    def update_ui(self):
        """Quét lại toàn bộ màu sắc dựa trên dữ liệu mới"""
        for y in range(HEIGHT):
            for x in range(WIDTH):
                cell_ui = self.cells[y][x]
                pos = (x, y)
                
                # Mặc định reset về ô trống
                color = COLOR_EMPTY
                text = ""
                fg_color = "black"

                # Logic vẽ (Thứ tự quan trọng: Mìn < Đích < Người chơi)
                if pos in self.mines:
                    color = COLOR_MINE
                    text = "X"
                    fg_color = "red"
                
                if pos == tuple(self.treasure_pos):
                    color = COLOR_TREASURE
                    text = "O"
                    fg_color = "white"

                if pos == tuple(self.player_pos):
                    color = COLOR_PLAYER
                    text = "A"
                    fg_color = "white"

                cell_ui.config(bg=color, text=text, fg=fg_color)

    def handle_keypress(self, event):
        if self.game_over: return
        px, py = self.player_pos
        
        if event.keysym == 'Up': py -= 1
        elif event.keysym == 'Down': py += 1
        elif event.keysym == 'Left': px -= 1
        elif event.keysym == 'Right': px += 1
        else: return

        if 0 <= px < WIDTH and 0 <= py < HEIGHT:
            self.player_pos = [px, py]
            self.check_game_state()
            self.update_ui()

    def check_game_state(self):
        current = tuple(self.player_pos)
        is_win = (current == tuple(self.treasure_pos))
        is_lose = (current in self.mines)

        if is_win or is_lose:
            self.game_over = True
            
            # Xử lý thông báo thắng/thua
            if is_lose:
                self.cells[current[1]][current[0]].config(bg="red") # Đánh dấu nơi chết
                title = "Thua cuộc"
                msg = "Bạn đã đạp phải mìn!\nBạn có muốn chơi lại không?"
            else:
                title = "Chiến thắng"
                msg = "Chúc mừng bạn đã tìm thấy kho báu!\nBạn có muốn chơi lại không?"

            # Hộp thoại hỏi chơi lại
            answer = messagebox.askyesno(title, msg)
            
            if answer: 
                # Nếu chọn Yes -> Reset game
                self.start_new_game()
            else:
                # Nếu chọn No -> Thoát
                self.root.quit()

if __name__ == "__main__":
    root = tk.Tk()
    game = ReplayableGame(root)
    root.mainloop()