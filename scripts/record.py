#!/usr/bin/env python3
"""문제 하나의 풀이 결과를 question.md ## Record 표에 한 줄 적고, 진행 표를 다시 채운다.

    python3 scripts/record.py <회차> <문항> <걸린 분> <점수> [메모] [--date YYYY-MM-DD]

    python3 scripts/record.py d 10 6 5
    python3 scripts/record.py a 03 9 3 "sidecar restartPolicy 빠뜨림" --date 2026-12-12

날짜를 빼면 오늘 날짜를 적는다. 표의 빈 줄이 남아 있으면 그 줄을 채우고, 아니면 맨 아래에 한 줄을
덧붙인다(첫 줄이 모의고사 점수, 그 아래는 복습). 적은 뒤 update_progress.py 를 실행한다.
"""
import argparse
import datetime
import glob
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import update_progress  # noqa: E402

ROOT = update_progress.ROOT


def find_question(exam, num):
    pattern = os.path.join(ROOT, f'mock_exam_{exam}', f'q{int(num):02d}_*', 'question.md')
    found = glob.glob(pattern)
    if len(found) != 1:
        sys.exit(f'문제를 찾지 못했습니다: {pattern}')
    return found[0]


def add_row(path, new_row, points):
    lines = open(path, encoding='utf-8').read().split('\n')
    try:
        start = next(i for i, l in enumerate(lines) if l.strip() == '## Record')
    except StopIteration:
        sys.exit(f'## Record 절이 없습니다: {path}')
    header = next(i for i in range(start, len(lines)) if lines[i].startswith('| Date'))
    last = header + 1  # |---| 줄
    while last + 1 < len(lines) and lines[last + 1].startswith('|'):
        last += 1
    for i in range(header + 2, last + 1):
        if all(c == '' for c in update_progress.cells(lines[i])):
            lines[i] = new_row
            break
    else:
        lines.insert(last + 1, new_row)
    open(path, 'w', encoding='utf-8').write('\n'.join(lines))


def main():
    p = argparse.ArgumentParser(description='풀이 결과 한 줄을 기록한다.')
    p.add_argument('exam', help='회차 (a~f)')
    p.add_argument('num', help='문항 번호 (예: 3 또는 03)')
    p.add_argument('minutes', help='걸린 시간(분)')
    p.add_argument('score', help='얻은 점수 (0 ~ 배점)')
    p.add_argument('note', nargs='?', default='', help='메모 (선택)')
    p.add_argument('--date', default=datetime.date.today().isoformat())
    a = p.parse_args()

    exam = a.exam.lower()
    if exam not in update_progress.SETS:
        sys.exit(f'회차는 {", ".join(update_progress.SETS)} 중 하나여야 합니다.')
    path = find_question(exam, a.num)
    points = update_progress.read_question(path)['points']
    score = float(a.score)
    if not 0 <= score <= points:
        sys.exit(f'점수는 0 ~ {points} 사이여야 합니다.')
    float(a.minutes)  # 숫자인지 확인

    note = a.note.replace('|', '/')
    add_row(path, update_progress.row([a.date, a.minutes, a.score, note]), points)
    print(f'기록함: {os.path.relpath(path, ROOT)} — {a.date}, {a.minutes}분, {a.score}/{points}점')
    update_progress.main()


if __name__ == '__main__':
    main()
