import os,sys,pathlib
root=pathlib.Path(__file__).resolve().parent.parent
def inside(p):
 try:return pathlib.Path(os.fsdecode(p)).resolve().is_relative_to(root)
 except (TypeError,ValueError):return False
def guard(event,args):
 if event=='socket.connect':
  # Only the internal socketpair construction in the standard library.
  frame=sys._getframe(1)
  addr=args[1]
  if isinstance(addr,tuple) and addr[0] in ('127.0.0.1','::1') and frame.f_code.co_name=='_fallback_socketpair' and frame.f_globals.get('__name__')=='socket':return
  raise PermissionError('BLOCKED:'+event)
 if event in ('socket.connect_ex','socket.getaddrinfo','socket.gethostbyname','socket.sendto','socket.sendmsg','subprocess.Popen','os.system','os.startfile','os.exec','os.spawn','os.symlink','os.link'):raise PermissionError('BLOCKED:'+event)
 if event=='open' and not isinstance(args[0],int):
  p=args[0]; mode=args[1] or ''; flags=args[2] or 0
  if (any(x in mode for x in 'wax+') or flags & (os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)) and not inside(p):raise PermissionError('WRITE_OUTSIDE')
  if not inside(p) and 'radar' in str(p).lower() and str(p).lower().startswith('c:'):raise PermissionError('READ_EXTERNAL_RADAR')
 if event=='sqlite3.connect' and args[0]!=':memory:':
  from urllib.parse import urlsplit,unquote
  p=os.fsdecode(args[0])
  if p.startswith('file:'):
   uri=urlsplit(p)
   if uri.netloc not in ('','localhost'):
    raise PermissionError('SQLITE_REMOTE_URI')
   p=unquote(uri.path)
   if os.name=='nt' and len(p)>=3 and p[0]=='/' and p[2]==':':
    p=p[1:]
   if not p or '\x00' in p:
    raise PermissionError('SQLITE_INVALID_URI')
  if not inside(p):raise PermissionError('SQLITE_OUTSIDE')
 if event in ('os.remove','os.rmdir','os.mkdir','os.chmod','os.utime','os.truncate') and not inside(args[0]):raise PermissionError('MUTATION_OUTSIDE')
 if event in ('os.rename','os.replace') and not all(inside(p) for p in args[:2]):raise PermissionError('RENAME_OUTSIDE')

def install():
 if not getattr(sys,'_guard91_installed',False):
  sys.addaudithook(guard)
  sys._guard91_installed=True
