#!/usr/bin/env python3
"""把已完成的背词记录和对应词表整理成可交给 Chat 的出题提示。"""

import argparse
import json
from pathlib import Path


def build_prompt(session, completed_day, next_day):
    results = session["results"]
    if session.get("kind") or len(results) != session["totalWords"]:
        raise ValueError("需要完整的日常背词导出")

    notes = {(entry["word"], entry["path"]): entry for entry in completed_day}
    answered = {(entry["word"], entry["path"]): entry for entry in results}
    if not notes or len(notes) != len(completed_day) or len(answered) != len(results) or notes.keys() != answered.keys():
        raise ValueError("导出的单词与当天实际练习的词表不一致")

    content = [
        f"# {session['date']} 六级词汇复习出题",
        "",
        "请根据下列已完成词汇给我出一轮约 15 分钟的复习题，难度以六级为准，重点练词义、搭配和主动运用。",
        "",
        "- 语法填空 6 题。给英文语境和括号里的原词，考词性、词形、时态或语法搭配。如果有多个自然答案，批改时都接受。",
        "- 中译英 3 题。每题指定一个目标词，句子自然简洁。",
        "- 自主造句 2 题。给目标词和情境，由我自己写英文句子。",
        "- 短写作 1 题。给一个具体情境，写 60–80 词，并用至少 3 个目标词。",
        "",
        "优先覆盖下方标记的词，其余词分散到各题型。题目用不同的语境。先只给题目，等我作答后再批改，并指出词义、搭配或语法问题。",
        "",
        f"下一批安排在 {next_day}，本轮出题范围仅为下方已完成的词。",
        "",
        "## 已完成词汇",
        "",
    ]
    for key in sorted(notes, key=lambda key: key[0].casefold()):
        note, result = notes[key], answered[key]
        cloze = result.get("cloze") or {}
        flags = []
        if result.get("wrongCount", 0) > 0:
            flags.append("卡片答错过")
        if cloze.get("triggered") and cloze.get("correct") is False:
            flags.append("挖空答错")
        meaning = " ".join(note["meaning"].split())
        suffix = "（优先复习：" + "、".join(flags) + "）" if flags else ""
        content.append(f"- {note['word']} — {meaning}{suffix}")
    return "\n".join(content) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--session", type=Path, required=True, help="已完成的 session JSON")
    parser.add_argument("--day", type=Path, required=True, help="本次实际练习对应的 day JSON")
    parser.add_argument("--next-day", required=True, help="下一批词表日期")
    parser.add_argument("--output", type=Path, required=True, help="Chat 提示文件路径")
    args = parser.parse_args()
    session = json.loads(args.session.read_text(encoding="utf-8"))
    completed_day = json.loads(args.day.read_text(encoding="utf-8"))
    prompt = build_prompt(session, completed_day, args.next_day)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(prompt, encoding="utf-8")
    print(args.output)


if __name__ == "__main__":
    main()
