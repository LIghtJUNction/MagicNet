#!/usr/bin/env python3
"""Capture the released WebUI using a system browser and Python stdlib.

Only the browser bridge bootstrap is supplied by this capture server.
The official Vue component code and styling are served byte-for-byte.
The isolated profile is temporary; no existing user browser is touched.
"""
import http.server,json,subprocess,threading,tempfile,shutil,hashlib,os
from pathlib import Path
from functools import partial
from capture_ui import ROOT,WEBROOT,COMMIT,capture_bridge

class CaptureHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_GET(self):
        if self.path.split('?')[0] in ['/','/index.html']:
            data=(WEBROOT/'index.html').read_text().replace('<head>','<head><script>'+capture_bridge()+'</script>',1).encode()
            self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
        else:super().do_GET()

def main():
    browser=os.environ.get('MAGICNET_CAPTURE_BROWSER') or shutil.which('chromium') or shutil.which('google-chrome-stable')
    if not browser:raise SystemExit('A system Chromium browser is required.')
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),partial(CaptureHandler,directory=str(WEBROOT)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    captures=[]
    try:
        for name,route in [('ui-routing','apps'),('ui-overview','control')]:
            path=ROOT/'assets'/f'{name}.png'
            with tempfile.TemporaryDirectory(prefix='magicnet-capture-') as profile:
                command=[browser,'--headless','--disable-gpu','--hide-scrollbars','--no-first-run','--no-default-browser-check','--disable-dev-shm-usage','--user-data-dir='+profile,'--window-size=1440,900','--force-device-scale-factor=1','--virtual-time-budget=7000','--screenshot='+str(path),f'http://127.0.0.1:{server.server_port}/#/{route}']
                done=subprocess.run(command,capture_output=True,text=True,timeout=50)
                if done.returncode or not path.exists():raise RuntimeError(done.stderr[-2500:])
            captures.append({'file':path.name,'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
            print('captured',path.name,path.stat().st_size,flush=True)
    finally:server.shutdown();server.server_close()
    record={'source_commit':COMMIT,'source_release':'MagicNet v1.9.6','source_asset':'MagicNet-component-webui-cc9326fc3a81619d640f2ce6513f197e3ce9261da36f40d59a92469748519ae3.zip','source_repo':'LIghtJUNction/magicnet-android','renderer':subprocess.check_output([browser,'--version'],text=True).strip(),'layout':'Official released Vue component HTML/CSS/JS; no controls redrawn. Browser bridge supplied by the local capture server.','fixture_notice':'App names, policy choices, service state, subscription counts and connectivity fields are illustrative fixture data, not a live-device observation.','device_access':False,'captures':captures,'visual_review':'pending'}
    (ROOT/'assets/ui-provenance.json').write_text(json.dumps(record,indent=2)+'\n')
if __name__=='__main__':main()
