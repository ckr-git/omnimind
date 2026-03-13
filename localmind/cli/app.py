"""LocalMind 命令行界面"""

import sys
from pathlib import Path
from datetime import datetime

# 添加父目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from localmind.core.note import NoteManager, Note


class LocalMindCLI:
    """命令行界面"""

    def __init__(self, data_dir: str = "./data"):
        self.manager = NoteManager(data_dir)
        self.commands = {
            "add": self.cmd_add,
            "a": self.cmd_add,
            "search": self.cmd_search,
            "s": self.cmd_search,
            "list": self.cmd_list,
            "ls": self.cmd_list,
            "show": self.cmd_show,
            "edit": self.cmd_edit,
            "delete": self.cmd_delete,
            "del": self.cmd_delete,
            "related": self.cmd_related,
            "tags": self.cmd_tags,
            "stats": self.cmd_stats,
            "review": self.cmd_review,
            "analyze": self.cmd_analyze,
            "help": self.cmd_help,
            "h": self.cmd_help,
        }

    def run(self):
        """运行交互式界面"""
        self._print_banner()

        while True:
            try:
                user_input = input("\n> ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\n再见!")
                break

            if not user_input:
                continue

            if user_input.lower() in ["quit", "exit", "q"]:
                print("再见!")
                break

            self._execute(user_input)

    def _execute(self, user_input: str):
        """执行命令"""
        parts = user_input.split(maxsplit=1)
        cmd = parts[0].lower()
        args = parts[1] if len(parts) > 1 else ""

        if cmd in self.commands:
            self.commands[cmd](args)
        else:
            # 默认当作快速添加
            self.cmd_add(user_input)

    def cmd_add(self, args: str):
        """添加笔记"""
        if not args:
            print("用法: add <内容>")
            return

        note = self.manager.add(args)
        print(f"已保存 [{note.id}] {note.title}")

        # 显示相关笔记
        related = self.manager.related(note.id, top_k=3)
        if related:
            print("\n相关笔记:")
            for r_note, score in related:
                print(f"  [{r_note.id}] {r_note.title} ({score:.2f})")

    def cmd_search(self, args: str):
        """语义搜索"""
        if not args:
            print("用法: search <查询>")
            return

        results = self.manager.search(args, top_k=10)
        if not results:
            print("未找到相关笔记")
            return

        print(f"找到 {len(results)} 条相关笔记:\n")
        for note, score in results:
            self._print_note_brief(note, score)

    def cmd_list(self, args: str):
        """列出笔记"""
        # 解析参数
        today = "--today" in args
        tag = None
        if "--tag=" in args:
            for part in args.split():
                if part.startswith("--tag="):
                    tag = part.split("=")[1]

        notes = self.manager.list(limit=20, today=today, tag=tag)
        if not notes:
            print("暂无笔记")
            return

        print(f"共 {self.manager.count()} 条笔记:\n")
        for note in notes:
            self._print_note_brief(note)

    def cmd_show(self, args: str):
        """显示笔记详情"""
        if not args:
            print("用法: show <id>")
            return

        note = self.manager.get(args.strip())
        if not note:
            print(f"未找到笔记: {args}")
            return

        self._print_note_detail(note)

    def cmd_edit(self, args: str):
        """编辑笔记"""
        if not args:
            print("用法: edit <id> <新内容>")
            return

        parts = args.split(maxsplit=1)
        if len(parts) < 2:
            print("用法: edit <id> <新内容>")
            return

        note_id, new_content = parts
        if self.manager.update(note_id, content=new_content):
            print(f"已更新 [{note_id}]")
        else:
            print(f"更新失败: {note_id}")

    def cmd_delete(self, args: str):
        """删除笔记"""
        if not args:
            print("用法: delete <id>")
            return

        note_id = args.strip()
        if self.manager.delete(note_id):
            print(f"已删除 [{note_id}]")
        else:
            print(f"删除失败: {note_id}")

    def cmd_related(self, args: str):
        """查找相关笔记"""
        if not args:
            print("用法: related <id>")
            return

        results = self.manager.related(args.strip(), top_k=5)
        if not results:
            print("未找到相关笔记")
            return

        print(f"相关笔记:\n")
        for note, score in results:
            self._print_note_brief(note, score)

    def cmd_tags(self, args: str):
        """显示所有标签"""
        tags = self.manager.get_tags()
        if not tags:
            print("暂无标签")
            return
        print("标签列表:")
        print("  " + ", ".join(tags))

    def cmd_stats(self, args: str):
        """显示统计信息"""
        count = self.manager.count()
        tags = self.manager.get_tags()
        categories = self.manager.get_categories()

        print(f"笔记总数: {count}")
        print(f"标签数量: {len(tags)}")
        print(f"分类数量: {len(categories)}")

    def cmd_review(self, args: str):
        """每日回顾"""
        review = self.manager.get_daily_review()
        print(f"今日笔记: {review['note_count']} 条")
        print(f"生产力: {review['productivity']}")
        print(f"建议: {review['suggestion']}")

    def cmd_analyze(self, args: str):
        """分析笔记"""
        if not args:
            print("用法: analyze <id>")
            return

        analysis = self.manager.analyze(args.strip())
        if not analysis:
            print(f"未找到笔记: {args}")
            return

        print(f"摘要: {analysis['summary']}")
        if analysis['entities']:
            print(f"实体: {', '.join(analysis['entities'])}")
        if analysis['relations']:
            print("关系:")
            for s, r, o in analysis['relations']:
                print(f"  {s} {r} {o}")

    def cmd_help(self, args: str):
        """显示帮助"""
        print("""
命令列表:
  add, a <内容>      添加笔记
  search, s <查询>   语义搜索
  list, ls           列出笔记
    --today          只显示今天
    --tag=<标签>     按标签筛选
  show <id>          查看详情
  edit <id> <内容>   编辑笔记
  delete, del <id>   删除笔记
  related <id>       查找相关
  tags               显示标签
  stats              统计信息
  review             每日回顾
  analyze <id>       分析笔记
  help, h            显示帮助
  quit, q            退出
""")

    def _print_banner(self):
        """打印横幅"""
        print("=" * 50)
        print("  LocalMind - 本地隐私助手")
        print("=" * 50)
        print(f"  笔记数量: {self.manager.count()}")
        print("  输入 help 查看命令")
        print("=" * 50)

    def _print_note_brief(self, note: Note, score: float = None):
        """打印笔记简要信息"""
        score_str = f" ({score:.2f})" if score else ""
        tags_str = f" [{', '.join(note.tags)}]" if note.tags else ""
        date_str = note.created_at.strftime("%m-%d %H:%M")
        print(f"[{note.id}] {note.title}{tags_str}{score_str}")
        print(f"       {date_str}")

    def _print_note_detail(self, note: Note):
        """打印笔记详情"""
        print("-" * 40)
        print(f"ID: {note.id}")
        print(f"标题: {note.title}")
        print(f"标签: {', '.join(note.tags) if note.tags else '无'}")
        print(f"分类: {note.category or '无'}")
        print(f"创建: {note.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"更新: {note.updated_at.strftime('%Y-%m-%d %H:%M:%S')}")
        print("-" * 40)
        print(note.content)
        print("-" * 40)


def main():
    """主入口"""
    import argparse
    parser = argparse.ArgumentParser(description="LocalMind 本地隐私助手")
    parser.add_argument("--data", default="./data", help="数据目录")
    args = parser.parse_args()

    cli = LocalMindCLI(data_dir=args.data)
    cli.run()


if __name__ == "__main__":
    main()
