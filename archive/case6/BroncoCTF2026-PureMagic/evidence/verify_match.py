import re

readme = open(r'D:\DSH\final_task_find_problem\BroncoCTF2026-PureMagic\evidence\README.md', encoding='utf-8').read()
tc = open(r'D:\DSH\final_task_find_problem\BroncoCTF2026-PureMagic\evidence\tcdecks_deck_page.txt', encoding='utf-8').read()

# challenge sideboard block
m = re.search(r'Sideboard had:(.*?)`', readme, re.S)
challenge = m.group(1).strip()
print('--- challenge sideboard ---')
print(challenge)

# tcdecks: sideboard is the tail after the land list; take the known block
tc_side = """2 Stony Silence
2 Nihil Spellbomb
2 Fulminator Mage
2 Engineered Explosives
1 Tireless Tracker
1 Surgical Extraction
1 Maelstrom Pulse
1 Liliana, the Last Hope
1 Krosan Grip
1 Collective Brutality
1 Abrupt Decay"""
print('\n--- tcdecks sideboard ---')
print(tc_side)

def norm(block):
    items = []
    for line in block.splitlines():
        line = line.strip().strip('`')
        m = re.match(r'(\d+)\s+(.+)', line)
        if m:
            items.append((int(m.group(1)), m.group(2).strip().lower()))
    return sorted(items)

a, b = norm(challenge), norm(tc_side)
print('\nchallenge cards:', sum(q for q, _ in a))
print('tcdecks  cards:', sum(q for q, _ in b))
print('identical:', a == b)
if a != b:
    print('only challenge:', [x for x in a if x not in b])
    print('only tcdecks :', [x for x in b if x not in a])

# note letters vs player name distinct letters
note = 'u 8 l r f o n d t s i e'.split()
name = 'soldieroffortune88'
print('\nnote letters      :', sorted(note))
print('name distinct     :', sorted(set(name)))
print('same set          :', sorted(note) == sorted(set(name)))
print('name length       :', len(name))
