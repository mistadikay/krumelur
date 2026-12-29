import http.server,json,sys,threading,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
out=sys.argv[1]
class H(http.server.SimpleHTTPRequestHandler):
    def do_POST(s):
        d=s.rfile.read(int(s.headers['content-length']));open(out,'wb').write(d);s.send_response(200);s.end_headers()
    def log_message(s,*a):pass
http.server.ThreadingHTTPServer(('',int(sys.argv[2])),H).serve_forever()
