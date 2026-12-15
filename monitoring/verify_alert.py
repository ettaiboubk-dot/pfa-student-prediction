import http.server,threading,time,subprocess,urllib.request,json,pathlib,tempfile,datetime
class Target(http.server.BaseHTTPRequestHandler):
    active=True
    def do_GET(self):
        self.send_response(200 if self.active else 503)
        self.send_header('Content-Type','text/plain; version=0.0.4')
        self.end_headers()
        if self.active:self.wfile.write(b'predict_test 1\n')
    def log_message(self,*a):pass
host=http.server.HTTPServer(('127.0.0.1',0),Target)
threading.Thread(target=host.serve_forever,daemon=True).start()
d=pathlib.Path(tempfile.mkdtemp()).resolve()
r=pathlib.Path(__file__).with_name('rules.yaml').resolve().as_posix()
(d/'prom.yml').write_text(f"""global:
  evaluation_interval: 2s
  scrape_interval: 2s
  scrape_timeout: 1s
rule_files: ['{r}']
scrape_configs:
  - job_name: pfa-api
    static_configs:
      - targets: ['127.0.0.1:{host.server_port}']
""")
exe='prometheus'
with (d/'prom.log').open('w') as log:
 p=subprocess.Popen([str(exe),'--web.listen-address=127.0.0.1:19091','--config.file=prom.yml'],cwd=d,stdout=log,stderr=log,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
 try:
  def get(path):
   with urllib.request.urlopen('http://127.0.0.1:19091/api/v1/'+path,timeout=2) as resp:return json.load(resp)['data']
  def wait(state,up,timeout=30):
   end=time.monotonic()+timeout
   while time.monotonic()<end:
    if p.poll()!=None:raise RuntimeError(str(d))
    try:
     value=get('query?query=up')['result'][0]['value'][1]
     rule=get('rules')['groups'][0]['rules'][0]
     if rule['state']==state and value==str(up):
      print(datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),rule['name'],'up='+value,state,flush=True);return
    except (OSError,IndexError):pass
    time.sleep(1)
   raise TimeoutError(state)
  print('Local Prometheus 3.5.0 / isolated test endpoint / 2s interval',flush=True)
  wait('inactive',1)
  Target.active=False
  wait('pending',0)
  wait('firing',0,85)
  Target.active=True
  wait('inactive',1)
 finally:
  p.terminate();p.wait();host.shutdown()

