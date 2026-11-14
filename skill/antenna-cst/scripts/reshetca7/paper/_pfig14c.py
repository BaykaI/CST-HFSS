# -*- coding: utf-8 -*-
import io
s = io.open("make_figs.py", encoding="utf-8").read()
i = s.index('    ax.set_title("%s\\n%s/%s°, %s дБи"')
j = s.index("\n", i)
s = s[:i] + r'''    ax.set_title(title.replace("-", "-\n", 1) if len(title) > 11 else title + "\n", fontsize=7, pad=3)
    ax.text(0, -29, "%s/%s°\n%s дБи" % (ru(p_["wE"], 0), ru(p_["wH"], 0), ru(p_["D"], 1)), ha="center", va="bottom",
            fontsize=6.5, bbox=dict(fc="w", ec="none", pad=0.5))''' + s[j:]
a = 'ec="#a0622a", lw=0.25'
assert a in s
s = s.replace(a, 'ec="k", lw=0.35')
io.open("make_figs.py", "w", encoding="utf-8").write(s)

s = io.open("make_fig_wfix.py", encoding="utf-8").read()
a = 'loc="lower center", handlelength=2.6)'
assert a in s
s = s.replace(a, 'loc="upper center", bbox_to_anchor=(0.5, -0.04 if r == 0 else -0.16), handlelength=2.6)')
s = s.replace("figsize=(6.0, 5.2), sharex=True", "figsize=(6.0, 6.4), sharex=False")
s = s.replace("fig.tight_layout(h_pad=0.6, w_pad=0.5)", "fig.tight_layout(h_pad=0.8, w_pad=0.5)")
io.open("make_fig_wfix.py", "w", encoding="utf-8").write(s)
print("ok")
