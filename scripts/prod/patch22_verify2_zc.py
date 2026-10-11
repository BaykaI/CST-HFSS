import zipfile,os
root=r'C:\Users\Константин\Desktop\Антенны в продакшн\Patch_Uslot_2.2-2.9GHz_KB6160'
z=zipfile.ZipFile(r'C:\WORK\prod\out\Patch_Uslot_2.2-2.9GHz_KB6160.zip')
zn={i.filename.replace(chr(92),'/'):i for i in z.infolist() if not i.is_dir()}
print(len(zn), list(zn)[:3])
fs={}
for dp,dn,fn in os.walk(root):
  for f in fn:
    p=os.path.join(dp,f); fs[os.path.relpath(p,os.path.dirname(root)).replace(os.sep,'/')]=p
print(len(fs))
print(set(k.split('/')[0] for k in zn))
a=set(fs); b=set(zn)
print('only folder',sorted(a-b)[:10]); print('only zip',sorted(b-a)[:10])
bad=0
for k in a&b:
  if zn[k].file_size!=os.path.getsize(fs[k]): bad+=1; print('size',k)
  elif os.path.getsize(fs[k])<5e6 and z.read(k)!=open(fs[k],'rb').read(): bad+=1; print('content',k)
print('bad',bad)
print([k for k in a if k.upper().endswith('.TMP') or '~' in k])
