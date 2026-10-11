import zipfile,os
z=zipfile.ZipFile(r'C:/WORK/prod/out/Patch_Uslot_2.2-2.9GHz_KB6160.zip')
zi={i.filename.replace(chr(92),'/'):i for i in z.infolist() if not i.is_dir()}
root='Patch_Uslot_2.2-2.9GHz_KB6160'
fs={}
for dp,dn,fn in os.walk(root):
  for f in fn:
    p=os.path.join(dp,f).replace(chr(92),'/'); fs[p]=os.path.getsize(p)
print(len(zi),len(fs))
print('flags utf8:', set(bool(i.flag_bits & 0x800) for i in zi.values()))
print('only zip', sorted(set(zi)-set(fs))[:10])
print('only dir', sorted(set(fs)-set(zi))[:10])
bad=[k for k in fs if k in zi and zi[k].file_size!=fs[k]]
print('size diff', bad[:10])
print(sorted(zi)[:3])
print(z.testzip())
