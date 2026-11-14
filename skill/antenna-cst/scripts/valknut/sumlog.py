import re,sys
for l in open(sys.argv[1],encoding='utf-8'):
    if 'РАУНД' in l or 'ОШИБКА' in l or 'Traceback' in l or 'ГОТОВО' in l: print(l.strip()[:230]); continue
    m=re.search(r'\[(\w+)\] (\S+) (o\d+) (.*?) \| КСВН макс.*?2.38-2.50: ([\d.]+).*?\| ([\d.]+) мин \| ЭЛЛ (.*?) \| конус.*?КУ (.*?) \| КПД (.*?) \| ЦЕЛЬ ([\d.]+)',l)
    if m: print(m.group(1),m.group(2),m.group(3),m.group(4),'| V',m.group(5),'| t',m.group(6),'|',re.sub(r'2\.\d\d:R','',m.group(7)),'| G',m.group(8),'| c',m.group(10))
