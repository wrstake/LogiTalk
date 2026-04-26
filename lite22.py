import threading
from socket import *
from customtkinter import *


class MainWindow(CTk):
    def __init__(self):
        super().__init__()
        self.geometry('400x300')

        # =====================
        # 🎨 ТЕМА
        # =====================
        self.dark_mode = True
        self.apply_theme()

        self.label = None

        # menu frame
        self.menu_frame = CTkFrame(self, width=30, height=300)
        self.menu_frame.pack_propagate(False)
        self.menu_frame.place(x=0, y=0)

        self.is_show_menu = False

        # menu button
        self.btn = CTkButton(
            self,
            text='▶️',
            width=30,
            fg_color="#00ff66",
            text_color="black",
            command=self.toggle_show_menu
        )
        self.btn.place(x=0, y=0)

        # theme button
        self.theme_btn = CTkButton(
            self,
            text="🌙/☀️",
            width=40,
            fg_color="#00ff66",
            text_color="black",
            command=self.toggle_theme
        )
        self.theme_btn.place(x=35, y=0)

        # chat
        self.chat_field = CTkTextbox(
            self,
            font=('Arial', 14, 'bold'),
            state='disabled'
        )
        self.chat_field.place(x=0, y=0)

        self.message_entry = CTkEntry(
            self,
            placeholder_text='Введіть повідомлення:',
            height=40
        )
        self.message_entry.place(x=0, y=0)

        self.send_button = CTkButton(
            self,
            text='>',
            width=50,
            height=40,
            fg_color="#00ff66",
            text_color="black",
            command=self.send_message
        )
        self.send_button.place(x=0, y=0)

        # username
        self.username = self.load_username()

        # socket
        try:
            self.sock = socket(AF_INET, SOCK_STREAM)
            self.sock.connect(('localhost', 1111))

            hello = f"TEXT@{self.username}@[SYSTEM] {self.username} приєднався(лась) до чату!\n"
            self.sock.send(hello.encode('utf-8'))

            threading.Thread(target=self.recv_message, daemon=True).start()
        except Exception as e:
            self.add_message(f"[ERROR] {e}")

        self.adaptive_ui()

    # =====================
    # 🎨 ТЕМА (FIX)
    # =====================
    def apply_theme(self):
        if self.dark_mode:
            # 🖤 hacker mode
            self.bg = "#000000"
            self.text = "#00ff66"
            self.box = "#000000"
            self.entry_bg = "#0a0a0a"
        else:
            # 🤍 light mode
            self.bg = "#ffffff"
            self.text = "#000000"
            self.box = "#f2f2f2"
            self.entry_bg = "#e0e0e0"

        self.configure(fg_color=self.bg)

        # update widgets
        if hasattr(self, "chat_field"):
            self.chat_field.configure(fg_color=self.box, text_color=self.text)

        if hasattr(self, "message_entry"):
            self.message_entry.configure(fg_color=self.entry_bg, text_color=self.text)

        if hasattr(self, "menu_frame"):
            self.menu_frame.configure(fg_color=self.box)

    def toggle_theme(self):
        self.dark_mode = not self.dark_mode
        self.apply_theme()

    # =====================
    # username
    # =====================
    def save_username(self, username):
        with open("username.txt", "w", encoding="utf-8") as f:
            f.write(username)

    def load_username(self):
        try:
            with open("username.txt", "r", encoding="utf-8") as f:
                return f.read().strip()
        except:
            return "User"

    def change_username(self):
        new_name = self.entry.get()
        if new_name:
            self.username = new_name
            self.save_username(new_name)
            self.add_message(f"[SYSTEM] Ім'я змінено на {new_name}")

    # =====================
    # menu
    # =====================
    def toggle_show_menu(self):
        self.is_show_menu = not self.is_show_menu
        self.show_menu()

        if self.is_show_menu:
            self.label = CTkLabel(self.menu_frame, text='Імʼя', text_color=self.text)
            self.label.pack(pady=30)

            self.entry = CTkEntry(self.menu_frame)
            self.entry.insert(0, self.username)
            self.entry.pack()

            self.save_btn = CTkButton(
                self.menu_frame,
                text="Зберегти",
                fg_color="#00ff66",
                text_color="black",
                command=self.change_username
            )
            self.save_btn.pack(pady=10)

    def show_menu(self):
        target = 200 if self.is_show_menu else 40
        new_w = self.menu_frame.winfo_width() + (5 if self.is_show_menu else -5)

        self.menu_frame.configure(width=new_w)

        if (self.is_show_menu and new_w < target) or (not self.is_show_menu and new_w > target):
            self.after(10, self.show_menu)
        else:
            if not self.is_show_menu:
                for w in self.menu_frame.winfo_children():
                    w.destroy()

    # =====================
    # UI
    # =====================
    def adaptive_ui(self):
        self.menu_frame.configure(height=self.winfo_height())

        self.chat_field.place(x=self.menu_frame.winfo_width())
        self.chat_field.configure(
            width=self.winfo_width() - self.menu_frame.winfo_width(),
            height=self.winfo_height() - 40
        )

        self.send_button.place(x=self.winfo_width() - 50, y=self.winfo_height() - 40)

        self.message_entry.place(x=self.menu_frame.winfo_width(), y=self.send_button.winfo_y())
        self.message_entry.configure(
            width=self.winfo_width() - self.menu_frame.winfo_width() - self.send_button.winfo_width()
        )

        self.after(50, self.adaptive_ui)

    # =====================
    # chat
    # =====================
    def add_message(self, text):
        self.chat_field.configure(state='normal')
        self.chat_field.insert(END, text + '\n')
        self.chat_field.configure(state='disabled')
        self.chat_field.see(END)

    def send_message(self):
        message = self.message_entry.get()

        if message:
            self.add_message(f"{self.username}: {message}")
            try:
                self.sock.sendall(f"TEXT@{self.username}@{message}\n".encode())
            except:
                pass

        self.message_entry.delete(0, END)

    def recv_message(self):
        buffer = ""

        while True:
            try:
                chunk = self.sock.recv(4096)
                if not chunk:
                    break

                buffer += chunk.decode()

                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    self.handle_line(line.strip())

            except:
                break

        self.sock.close()

    def handle_line(self, line):
        parts = line.split("@", 3)

        if parts[0] == "TEXT" and len(parts) >= 3:
            self.add_message(f"{parts[1]}: {parts[2]}")
        else:
            self.add_message(line)


win = MainWindow()
win.mainloop()