import json, os, re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

MAP = {
 'ا':'a','أ':'a','إ':'i','آ':'a','ب':'b','ت':'t','ث':'t','ج':'j','ح':'h','خ':'kh','د':'d','ذ':'d','ر':'r','ز':'z','س':'s','ش':'ch','ص':'s','ض':'d','ط':'t','ظ':'d','ع':'3','غ':'gh','ف':'f','ق':'q','ك':'k','ل':'l','م':'m','ن':'n','ه':'h','و':'ou','ي':'i','ى':'a','ة':'a','ؤ':'ou','ئ':'i','ء':'','َ':'a','ُ':'ou','ِ':'i','ْ':'','ّ':'','ً':'an','ٌ':'oun','ٍ':'in','پ':'p','ڤ':'v','گ':'g','چ':'ch','؟':'?','،':',','؛':';','٠':'0','١':'1','٢':'2','٣':'3','٤':'4','٥':'5','٦':'6','٧':'7','٨':'8','٩':'9'}
WORDS = {'السلام':'salam','عليكم':'3alaykoum','مرحبا':'marhaba','شكرا':'choukran','بزاف':'bzzaf','مزيان':'mzyan','لاباس':'labas','بخير':'bikhir','كيفاش':'kifach','شنو':'chnou','علاش':'3lach','دابا':'daba','غادي':'ghadi','بغيت':'bghit','واخا':'wakha','صافي':'safi','المغرب':'lmaghrib','الدارجة':'darija','صباح':'sabah','الخير':'lkhir','مساء':'masa','النور':'nnour'}

def transliterate(text):
    out = []
    for token in re.split(r'(\s+)', text.strip()):
        if not token or token.isspace():
            out.append(token); continue
        core = token.strip('.,!?؟،')
        if core in WORDS:
            out.append(token.replace(core, WORDS[core])); continue
        s = ''.join(MAP.get(c, c) for c in token)
        s = re.sub(r'([bcdfghjklmnpqrstvwxz])\1+', r'\1\1', s)
        out.append(s)
    return ''.join(out).strip()

OPENAPI = {'openapi':'3.0.3','info':{'title':'Darija API','version':'1.0.0','description':'Moroccan Darija Arabic-script to Latin transliteration API'},'paths':{'/health':{'get':{'summary':'Health check','responses':{'200':{'description':'OK'}}}},'/transliterate':{'get':{'summary':'Transliterate text','parameters':[{'name':'text','in':'query','required':True,'schema':{'type':'string'}}],'responses':{'200':{'description':'Transliteration'}}},'post':{'summary':'Transliterate text','requestBody':{'required':True,'content':{'application/json':{'schema':{'type':'object','required':['text'],'properties':{'text':{'type':'string'}}}}}},'responses':{'200':{'description':'Transliteration'}}}},'/batch':{'post':{'summary':'Transliterate multiple texts','requestBody':{'required':True,'content':{'application/json':{'schema':{'type':'object','required':['texts'],'properties':{'texts':{'type':'array','items':{'type':'string'}}}}}}},'responses':{'200':{'description':'Transliterations'}}}}}}

class H(BaseHTTPRequestHandler):
    def send_json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type','application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin','*')
        self.send_header('Access-Control-Allow-Headers','Content-Type')
        self.send_header('Access-Control-Allow-Methods','GET,POST,OPTIONS')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers(); self.wfile.write(body)
    def do_OPTIONS(self): self.send_json({'ok':True})
    def do_GET(self):
        u = urlparse(self.path); q = parse_qs(u.query)
        if u.path in ('/',''):
            return self.send_json({'name':'Darija API','description':'Moroccan Darija transliteration API','endpoints':['GET /health','GET /transliterate?text=...','POST /transliterate {"text":"..."}','POST /batch {"texts":["..."]}','GET /openapi.json']})
        if u.path == '/health': return self.send_json({'status':'ok'})
        if u.path == '/openapi.json': return self.send_json(OPENAPI)
        if u.path == '/transliterate':
            text = (q.get('text') or [''])[0]
            if not text: return self.send_json({'error':'text query parameter is required'},400)
            return self.send_json({'text':text,'transliteration':transliterate(text)})
        return self.send_json({'error':'not found'},404)
    def do_POST(self):
        u = urlparse(self.path)
        try:
            data = json.loads(self.rfile.read(int(self.headers.get('Content-Length',0))) or b'{}')
        except Exception:
            return self.send_json({'error':'invalid JSON'},400)
        if u.path == '/transliterate':
            text = data.get('text')
            if not isinstance(text,str) or not text.strip(): return self.send_json({'error':'text is required'},400)
            return self.send_json({'text':text,'transliteration':transliterate(text)})
        if u.path == '/batch':
            texts = data.get('texts')
            if not isinstance(texts,list) or not all(isinstance(t,str) for t in texts): return self.send_json({'error':'texts must be an array of strings'},400)
            return self.send_json({'results':[{'text':t,'transliteration':transliterate(t)} for t in texts]})
        return self.send_json({'error':'not found'},404)
    def log_message(self,*a): pass

if __name__ == '__main__':
    port = int(os.environ.get('PORT','8000'))
    ThreadingHTTPServer(('0.0.0.0',port),H).serve_forever()
