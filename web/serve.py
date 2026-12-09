"""Local-only static subpath preview; never a public API/backend."""
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
root=Path(__file__).resolve().parent/'dist'
class Handler(SimpleHTTPRequestHandler):
 def __init__(self,*args,**kwargs):super().__init__(*args,directory=str(root),**kwargs)
 def do_GET(self):
  if self.path=='/':self.send_response(302);self.send_header('Location','/Poker-Pro-AI/');self.end_headers();return
  if self.path.startswith('/Poker-Pro-AI/'):self.path=self.path[len('/Poker-Pro-AI'):]
  super().do_GET()
 def log_message(self,*args):pass
print('Local preview http://127.0.0.1:4173/Poker-Pro-AI/',flush=True)
ThreadingHTTPServer(('127.0.0.1',4173),Handler).serve_forever()
