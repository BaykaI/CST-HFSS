import io
p = "sheet.py"
s = io.open(p, encoding="utf-8").read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:50])
    s = s.replace(a, b)
rep('axs[0].set_ylim(-7, 2)', 'axs[0].set_ylim(-7, 3.6)')
rep('axs[0].legend(fontsize=8.5, loc="lower right")', 'axs[0].legend(fontsize=8.2, loc="upper left", ncol=2)')
rep('''    ax.set_yticks(y)
    ax.set_yticklabels([lab for lab, _ in rows], fontsize=8.3)
''', '')
rep('''    ax.set_axisbelow(True)
    lp._comma(ax)
    ax.set_xlabel("Разбаланс в полосе''', '''    ax.set_axisbelow(True)
    lp._comma(ax)
    ax.set_yticks(y)
    ax.set_yticklabels([lab for lab, _ in rows], fontsize=8.3)
    ax.set_xlabel("Разбаланс в полосе''')
rep('ax.text(1.62, yi,', 'ax.text(1.72, yi,')
rep('ax.set_xlim(-1.8, 3.3)', 'ax.set_xlim(-1.8, 3.75)')
rep('"Потери с подводами, дБ: 12,6 ГГц / наибольшие"', '"Потери, дБ: на 12,6 ГГц / наибольшие"')
rep('"Полоса, где выполнено всё, ГГц (10,7-14,5)"', '"Полоса, где выполнено всё, ГГц"')
rep('loc="center", cellLoc="center",\n                 colWidths=[0.27, 0.146, 0.146, 0.146, 0.146, 0.146])',
    'cellLoc="center",\n                 colWidths=[0.27, 0.146, 0.146, 0.146, 0.146, 0.146], bbox=[0.0, 0.0, 1.0, 0.94])')
rep('    t.scale(1.0, 2.05)\n', '')
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
