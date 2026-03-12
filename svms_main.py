import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import pymysql
import datetime

# MySQL数据库配置（请根据你的实际环境修改）
MYSQL_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "root",  # 替换为你的MySQL密码
    "db": "string_value_db",  # 替换为你的数据库名
    "charset": "utf8mb4"
}


def get_db_connection():
    """获取数据库连接"""
    try:
        conn = pymysql.connect(**MYSQL_CONFIG)
        return conn
    except Exception as e:
        messagebox.showerror("数据库连接失败", f"无法连接到MySQL数据库：{str(e)}")
        return None


class StringValueManager:
    """字符串值管理系统（B端风格，MySQL明文版）"""

    def __init__(self, root):
        self.root = root
        self.root.title("字符串值管理工作台 - B端版")
        self.root.geometry("900x600")

        # 初始化UI
        self.create_ui()
        # 初始化数据列表
        self.refresh_list()

    def create_ui(self):
        """创建UI界面（包含批量操作按钮）"""
        # 顶部操作栏
        top_frame = ttk.Frame(self.root, padding="10")
        top_frame.pack(fill=tk.X)

        ttk.Label(
            top_frame,
            text="字符串值管理工作台（MySQL明文版）",
            font=("Arial", 14, "bold")
        ).pack(side=tk.LEFT)

        # 功能按钮区（新增批量按钮）
        btn_frame = ttk.Frame(top_frame)
        btn_frame.pack(side=tk.RIGHT)

        ttk.Button(btn_frame, text="新建字符串值", command=self.add_value).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="编辑字符串值", command=self.edit_single_value).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="批量编辑", command=self.edit_batch_value).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="批量删除", command=self.delete_value).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="导出选中数据", command=self.export_selected_data).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="导出全部数据", command=self.export_all_data).pack(side=tk.LEFT, padx=5)

        # 查询区域
        search_frame = ttk.Frame(self.root, padding="10")
        search_frame.pack(fill=tk.X)

        ttk.Label(search_frame, text="Key描述查询：", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)

        # 查询输入框
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=50)
        self.search_entry.pack(side=tk.LEFT, padx=5)
        # 按回车触发查询
        self.search_entry.bind("<Return>", lambda event: self.search_value())

        # 查询按钮
        ttk.Button(search_frame, text="执行查询", command=self.search_value).pack(side=tk.LEFT, padx=5)
        # 清空按钮
        ttk.Button(search_frame, text="清空查询", command=self.clear_search).pack(side=tk.LEFT, padx=5)

        # 分割线
        ttk.Separator(self.root, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=5)

        # 数据列表区
        list_frame = ttk.Frame(self.root, padding="10")
        list_frame.pack(fill=tk.BOTH, expand=True)

        # 列表标题
        self.list_title = ttk.Label(
            list_frame,
            text="字符串值列表（共 0 条记录）",
            font=("Arial", 10)
        )
        self.list_title.pack(anchor=tk.W)

        # 滚动列表（明文显示字符串值）
        self.tree = ttk.Treeview(list_frame, columns=("key_desc", "value", "create_time"), show="headings")
        self.tree.heading("key_desc", text="Key 描述")
        self.tree.heading("value", text="字符串值（明文）")
        self.tree.heading("create_time", text="创建时间")
        self.tree.column("key_desc", width=250)
        self.tree.column("value", width=300)
        self.tree.column("create_time", width=200)

        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 底部状态栏
        status_frame = ttk.Frame(self.root, padding="5")
        status_frame.pack(fill=tk.X)

        self.status_label = ttk.Label(
            status_frame,
            text="系统状态：正常 | 数据库连接：已建立 | 最后同步时间：无 | 当前在线：1 | 存储模式：明文"
        )
        self.status_label.pack(anchor=tk.W)

    def refresh_list(self, search_key=None):
        """刷新数据列表（支持查询过滤）"""
        # 清空现有列表
        for item in self.tree.get_children():
            self.tree.delete(item)

        conn = get_db_connection()
        if not conn:
            return

        try:
            cursor = conn.cursor()
            if search_key and search_key.strip():
                # 带查询条件
                cursor.execute(
                    "SELECT key_desc, string_value, create_time FROM string_value_info WHERE key_desc LIKE %s ORDER BY create_time DESC",
                    (f"%{search_key.strip()}%",)
                )
            else:
                # 查全部
                cursor.execute(
                    "SELECT key_desc, string_value, create_time FROM string_value_info ORDER BY create_time DESC")

            rows = cursor.fetchall()
            # 更新列表标题
            self.list_title.config(text=f"字符串值列表（共 {len(rows)} 条记录）")

            # 插入数据
            for row in rows:
                key_desc = row[0]
                string_value = row[1]
                create_time = row[2].strftime("%Y-%m-%d %H:%M:%S")
                self.tree.insert("", tk.END, values=(key_desc, string_value, create_time))

            # 更新状态栏
            self.status_label.config(
                text=f"系统状态：正常 | 数据库连接：已建立 | 最后同步时间：{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | 当前在线：1 | 存储模式：明文"
            )

        except Exception as e:
            messagebox.showerror("数据加载失败", f"错误信息：{str(e)}")
        finally:
            conn.close()

    def add_value(self):
        """新增字符串值"""
        # 弹窗输入Key描述
        key_desc = simpledialog.askstring("新增字符串值", "请输入Key描述：", parent=self.root)
        if not key_desc or key_desc.strip() == "":
            messagebox.showwarning("提示", "Key描述不能为空！")
            return

        # 弹窗输入字符串值
        string_value = simpledialog.askstring(
            "新增字符串值",
            f"Key描述：{key_desc}\n请输入字符串值（明文）：",
            show=None,  # 明文输入
            parent=self.root
        )
        if string_value is None:
            return
        if string_value.strip() == "":
            messagebox.showwarning("提示", "字符串值不能为空！")
            return

        # 插入数据库
        conn = get_db_connection()
        if not conn:
            return

        try:
            cursor = conn.cursor()
            # 检查Key是否已存在
            cursor.execute("SELECT 1 FROM string_value_info WHERE key_desc = %s", (key_desc,))
            if cursor.fetchone():
                messagebox.showwarning("警告", f"Key描述「{key_desc}」已存在！")
                return

            # 插入新记录
            cursor.execute(
                "INSERT INTO string_value_info (key_desc, string_value, create_time) VALUES (%s, %s, %s)",
                (key_desc, string_value, datetime.datetime.now())
            )
            conn.commit()

            messagebox.showinfo(
                "操作成功",
                f"✅ 新增成功！\nKey描述：{key_desc}\n字符串值：{string_value}\n数据已明文同步至MySQL数据库"
            )
            self.refresh_list()

        except Exception as e:
            conn.rollback()
            messagebox.showerror("新增失败", f"错误信息：{str(e)}")
        finally:
            conn.close()

    def edit_single_value(self):
        """编辑单条字符串值"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选择一条字符串值记录！")
            return

        # 只处理第一条选中的记录（单条编辑）
        item = selected[0]
        item_values = self.tree.item(item)["values"]
        key_desc = item_values[0]
        current_value = item_values[1]

        # 输入新值
        new_value = simpledialog.askstring(
            "编辑字符串值",
            f"当前 Key 描述：{key_desc}\n请输入新的字符串值（明文）：",
            show=None,
            initialvalue=current_value,
            parent=self.root
        )
        if new_value is None:
            return

        # 更新数据库
        conn = get_db_connection()
        if not conn:
            return

        try:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE string_value_info SET string_value = %s WHERE key_desc = %s",
                (new_value, key_desc)
            )
            conn.commit()

            if cursor.rowcount > 0:
                messagebox.showinfo(
                    "操作成功",
                    f"✅ 「{key_desc}」的字符串值更新成功！数据已明文同步至MySQL数据库"
                )
                self.refresh_list()
            else:
                messagebox.showwarning("警告", "未找到对应的Key描述，更新失败！")
        except Exception as e:
            conn.rollback()
            messagebox.showerror("数据更新失败", f"错误信息：{str(e)}")
        finally:
            conn.close()

    def edit_batch_value(self):
        """批量编辑字符串值（支持多选，统一修改为新值）"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选择至少一条字符串值记录！")
            return

        # 收集选中的Key描述
        edit_keys = []
        for item in selected:
            key_desc = self.tree.item(item)["values"][0]
            edit_keys.append(key_desc)

        # 提示用户输入新值
        new_value = simpledialog.askstring(
            "批量编辑字符串值",
            f"您将批量修改以下 {len(edit_keys)} 条记录的字符串值：\n{chr(10).join(edit_keys)}\n\n请输入新的字符串值（明文）：",
            show=None,
            parent=self.root
        )
        if new_value is None:  # 用户取消
            return
        if new_value.strip() == "":
            messagebox.showwarning("提示", "字符串值不能为空，请重新输入！")
            return

        # B端风格二次确认
        confirm = messagebox.askyesno(
            "执行批量编辑操作",
            f"确认将以下 {len(edit_keys)} 条记录的字符串值统一修改为「{new_value}」？\n{chr(10).join(edit_keys)}\n\n该操作不可撤销，是否继续？"
        )
        if not confirm:
            return

        # 连接数据库批量更新
        conn = get_db_connection()
        if not conn:
            return

        try:
            cursor = conn.cursor()
            # 批量更新每条记录
            for key in edit_keys:
                cursor.execute(
                    "UPDATE string_value_info SET string_value = %s WHERE key_desc = %s",
                    (new_value, key)
                )
            conn.commit()

            messagebox.showinfo("操作成功", f"✅ 批量编辑成功！共修改 {len(edit_keys)} 条记录的字符串值为「{new_value}」")
            self.refresh_list()

        except Exception as e:
            conn.rollback()
            messagebox.showerror("批量编辑失败", f"错误信息：{str(e)}")
        finally:
            conn.close()

    def delete_value(self):
        """批量删除字符串值（支持多选）"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选择至少一条字符串值记录！")
            return

        # 收集要删除的 key_desc
        delete_keys = []
        for item in selected:
            key_desc = self.tree.item(item)["values"][0]
            delete_keys.append(key_desc)

        # B端风格二次确认
        confirm_msg = f"确认删除以下 {len(delete_keys)} 条字符串值？\n" + "\n".join(delete_keys)
        confirm = messagebox.askyesno("执行批量删除操作", confirm_msg + "\n\n该操作不可撤销，是否继续？")
        if not confirm:
            return

        conn = get_db_connection()
        if not conn:
            return

        try:
            cursor = conn.cursor()
            # 批量删除
            for key in delete_keys:
                cursor.execute("DELETE FROM string_value_info WHERE key_desc = %s", (key,))
            conn.commit()

            messagebox.showinfo("操作成功", f"✅ 批量删除成功！共删除 {len(delete_keys)} 条记录")
            self.refresh_list()

        except Exception as e:
            conn.rollback()
            messagebox.showerror("批量删除失败", str(e))
        finally:
            conn.close()

    def search_value(self):
        """查询字符串值"""
        search_key = self.search_var.get()
        self.refresh_list(search_key)

    def clear_search(self):
        """清空查询条件"""
        self.search_var.set("")
        self.refresh_list()

    def export_selected_data(self):
        """导出选中的字符串值数据（批量导出）"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选择至少一条字符串值记录！")
            return

        # 收集选中的数据
        selected_data = []
        for item in selected:
            values = self.tree.item(item)["values"]
            selected_data.append({
                "key_desc": values[0],
                "string_value": values[1],
                "create_time": values[2]
            })

        # 获取保存路径
        file_path = simpledialog.askstring(
            "导出选中数据报表",
            f"您将导出 {len(selected_data)} 条选中的记录，请输入保存路径（如：./svms_selected_report.txt）：",
            initialvalue="./svms_selected_report.txt",
            parent=self.root
        )
        if not file_path:
            return

        # 写入报表（B端风格）
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write("=" * 80 + "\n")
                f.write("      字符串值管理系统 - MySQL明文版 选中数据导出报表\n")
                f.write(f"      导出时间：{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"      导出记录数：{len(selected_data)}\n")
                f.write(f"      数据库地址：{MYSQL_CONFIG['host']}:{MYSQL_CONFIG['port']}/{MYSQL_CONFIG['db']}\n")
                f.write("      存储模式：明文\n")
                f.write("=" * 80 + "\n\n")

                for idx, data in enumerate(selected_data, 1):
                    f.write(f"【选中记录 {idx}】\n")
                    f.write(f"Key 描述：{data['key_desc']}\n")
                    f.write(f"字符串值：{data['string_value']}\n")
                    f.write(f"创建时间：{data['create_time']}\n\n")

                f.write("=" * 80 + "\n")
                f.write("      选中数据报表导出完成 - 系统版本：V1.0.0-enterprise（MySQL明文版）\n")

            messagebox.showinfo(
                "操作成功",
                f"✅ 选中数据导出成功！\n保存路径：{file_path}\n本次导出 {len(selected_data)} 条记录\n注：报表中字符串值为明文"
            )
        except Exception as e:
            messagebox.showerror("报表导出失败", f"错误信息：{str(e)}")

    def export_all_data(self):
        """导出所有字符串值数据"""
        conn = get_db_connection()
        if not conn:
            return

        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT key_desc, string_value, create_time FROM string_value_info ORDER BY create_time DESC")
            rows = cursor.fetchall()

            if not rows:
                messagebox.showwarning("警告", "暂无数据可导出！")
                return

            # 获取保存路径
            file_path = simpledialog.askstring(
                "导出全部数据报表",
                "请输入保存路径（如：./svms_all_report.txt）：",
                initialvalue="./svms_all_report.txt",
                parent=self.root
            )
            if not file_path:
                return

            # 写入报表（B端风格）
            with open(file_path, "w", encoding="utf-8") as f:
                f.write("=" * 80 + "\n")
                f.write("      字符串值管理系统 - MySQL明文版 全部数据导出报表\n")
                f.write(f"      导出时间：{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"      记录总数：{len(rows)}\n")
                f.write(f"      数据库地址：{MYSQL_CONFIG['host']}:{MYSQL_CONFIG['port']}/{MYSQL_CONFIG['db']}\n")
                f.write("      存储模式：明文\n")
                f.write("=" * 80 + "\n\n")

                for idx, row in enumerate(rows, 1):
                    key_desc = row[0]
                    string_value = row[1]
                    create_time = row[2].strftime("%Y-%m-%d %H:%M:%S")

                    f.write(f"【记录 {idx}】\n")
                    f.write(f"Key 描述：{key_desc}\n")
                    f.write(f"字符串值：{string_value}\n")
                    f.write(f"创建时间：{create_time}\n\n")

                f.write("=" * 80 + "\n")
                f.write("      报表导出完成 - 系统版本：V1.0.0-enterprise（MySQL明文版）\n")

            messagebox.showinfo(
                "操作成功",
                f"✅ 全部数据报表导出成功！\n保存路径：{file_path}\n本次导出 {len(rows)} 条记录\n注：报表中字符串值为明文"
            )
        except Exception as e:
            messagebox.showerror("报表导出失败", f"错误信息：{str(e)}")
        finally:
            conn.close()


# 数据库初始化SQL（首次运行前执行）
def init_database():
    """初始化数据库表结构"""
    try:
        conn = pymysql.connect(
            host=MYSQL_CONFIG["host"],
            port=MYSQL_CONFIG["port"],
            user=MYSQL_CONFIG["user"],
            password=MYSQL_CONFIG["password"],
            charset=MYSQL_CONFIG["charset"]
        )
        cursor = conn.cursor()

        # 创建数据库（如果不存在）
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {MYSQL_CONFIG['db']} DEFAULT CHARACTER SET utf8mb4")
        conn.select_db(MYSQL_CONFIG["db"])

        # 创建表
        create_table_sql = """
                           CREATE TABLE IF NOT EXISTS string_value_info \
                           ( \
                               id \
                               INT \
                               AUTO_INCREMENT \
                               PRIMARY \
                               KEY, \
                               key_desc \
                               VARCHAR \
                           ( \
                               255 \
                           ) NOT NULL UNIQUE COMMENT 'Key描述',
                               string_value TEXT NOT NULL COMMENT '字符串值（明文）',
                               create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                               INDEX idx_key_desc \
                           ( \
                               key_desc \
                           )
                               ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='字符串值信息表'; \
                           """
        cursor.execute(create_table_sql)
        conn.commit()
        conn.close()
        print("数据库初始化成功！")
    except Exception as e:
        messagebox.showerror("数据库初始化失败", f"错误信息：{str(e)}")
        raise


if __name__ == "__main__":
    # 初始化数据库（首次运行需要）
    init_database()

    # 创建主窗口
    root = tk.Tk()
    app = StringValueManager(root)

    # 运行主循环
    root.mainloop()