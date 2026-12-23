"""macOS · isolated text-only rehearsal on the pinned synthetic fixtures."""
import argparse
import hashlib
import http.client
import json
import os
from pathlib import Path
import socket
import subprocess
import tempfile
import time

from context import ROOT, prompt, checked, policy

CFG = json.loads((ROOT/'protocol.json').read_text())
CLOCK = time.perf_counter
SANDBOX = '(version 1)(allow default)(deny network-outbound (remote ip "*:*"))(deny network-bind (local ip "*:*"))'


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        while chunk := f.read(4194304):
            h.update(chunk)
    return h.hexdigest()


class Local(http.client.HTTPConnection):
    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX)
        self.sock.settimeout(30)
        self.sock.connect(self.host)


def request(sock, endpoint, payload=None):
    c = Local(str(sock))
    try:
        c.request('GET' if payload is None else 'POST', '/'+endpoint,
                  None if payload is None else json.dumps(payload).encode(),
                  {'Content-Type':'application/json','Host':'localhost'})
        r = c.getresponse()
        if r.status != 200:
            raise RuntimeError(f'{endpoint} {r.status}')
        return json.loads(r.read(1000000))
    finally:
        c.close()


def validate_reply(reply, count):
    if (reply.get('truncated') is not False or reply.get('tokens_evaluated') != count
            or reply.get('tokens_predicted',999) > CFG['n_predict']):
        raise ValueError('context or generation mismatch')
    code = reply.get('content')
    import re
    return code if isinstance(code,str) and re.fullmatch('[AC][UNR][123]',code) else None


def measure(sock, example, arm, rep):
    text = prompt(example['lines'],arm)
    tokens = request(sock,'tokenize',dict(content=text,add_special=False,parse_special=True))['tokens']
    if not tokens or len(tokens)+CFG['n_predict']>CFG['n_ctx']:
        raise ValueError('context overflow')
    args = {k:CFG[k] for k in ('temperature','top_p','top_k','n_predict','grammar')}
    args.update(prompt=tokens,cache_prompt=False,seed=CFG['seeds'][rep-1],stream=False)
    start = CLOCK()
    reply = request(sock,'completion',args)
    ms = 1000*(CLOCK()-start)
    code = validate_reply(reply,len(tokens))
    return dict(id=example['id'],arm=arm,rep=rep,out=code,ms=round(ms,3),
                prompt=len(tokens),generated=reply['tokens_predicted'],
                input_sha256=digest(text),tokens_sha256=digest(json.dumps(tokens)),
                procedure_sha256=digest(policy(arm)),seed=args['seed'],
                evaluated=reply['tokens_evaluated'],truncated=reply['truncated'])


def stop(proc):
    if proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(8)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(8)


def run(opts, model, examples, log):
    gguf = opts.weights / (model+'.gguf')
    if sha(gguf) != CFG['gguf'][model]:
        raise ValueError('weight mismatch')
    with tempfile.TemporaryDirectory(dir='/private/tmp',prefix='arl-') as d:
        sock = Path(d)/'run.sock'
        args = ['/usr/bin/sandbox-exec','-p',SANDBOX,str(opts.server),
                '--offline','--host',str(sock),'--no-ui','--no-agent','--no-ui-mcp-proxy',
                '--no-mmproj','--no-cache-prompt','--no-context-shift','--no-warmup',
                '--parallel','1','--ctx-size',str(CFG['n_ctx']),'--threads','4',
                '--cache-ram','0','--fit','off','--reasoning','off','--log-disable',
                '-m',str(gguf)]
        start = CLOCK()
        proc = subprocess.Popen(args,cwd=d,env={'HOME':d,'TMPDIR':d,'PATH':'/usr/bin:/bin'},
                                stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL)
        try:
            while CLOCK()-start < 100:
                if proc.poll() is not None:
                    raise RuntimeError(f'local engine exit {proc.returncode}')
                try:
                    if request(sock,'health').get('status')=='ok':
                        break
                except (OSError,RuntimeError):
                    time.sleep(.1)
            else:
                raise TimeoutError('startup')
            startup = round(1000*(CLOCK()-start),2)
            def audit():
                net=subprocess.run(['/usr/sbin/lsof','-nP','-a','-p',str(proc.pid),'-i'],
                                   stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=10)
                if net.returncode!=1 or net.stdout or not sock.is_socket():
                    raise RuntimeError('unexpected network state')
            audit()
            print(model,'ready',startup,flush=True)
            arms=CFG['arms'][model]
            seq=0
            for group in opts.splits:
                batch=[e for e in examples if e['id'][0]==group]
                if not batch:
                    raise ValueError('missing split')
                for rep in range(1,2 if opts.probe else 4):
                    for i,e in enumerate(batch if rep!=2 else reversed(batch)):
                        offset=(i+rep-1)%len(arms)
                        for arm in arms[offset:]+arms[:offset]:
                            row=measure(sock,e,arm,rep)
                            seq+=1
                            rss=int(subprocess.check_output(['/bin/ps','-o','rss=','-p',str(proc.pid)],timeout=5))*1024
                            if rss > CFG['max_rss_mib']*1048576:
                                raise MemoryError('RSS limit')
                            row.update(model=model,startup_ms=startup,seq=seq,rss_bytes=rss)
                            log.write(json.dumps(row)+'\n')
                            if arm=='4B':
                                tick=CLOCK()
                                safe=checked(row['out'],e['lines'])
                                extra=round(1000*(CLOCK()-tick),4)
                                log.write(json.dumps(dict(row,arm='validated',out=safe,
                                               check_ms=extra,ms=row['ms']+extra))+'\n')
                            log.flush()
                    audit()
                    print(model,group,rep,seq,flush=True)
        finally:
            stop(proc)


def main():
    p=argparse.ArgumentParser()
    p.add_argument('server',type=Path)
    p.add_argument('weights',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--probe',action='store_true')
    opts=p.parse_args()
    opts.server=opts.server.resolve(strict=True)
    opts.weights=opts.weights.resolve(strict=True)
    opts.splits='D' if opts.probe else 'DGH'
    if not opts.output.resolve().is_relative_to(Path('/private/tmp')):
        raise ValueError('use a new local file under /private/tmp')
    if sha(opts.server)!='efc5ce8b125ba4aecb4e18381a916fd4ccbac944ec45319403a0c5f7d77605e2':
        raise ValueError('expected llama.cpp b12969 macOS arm64')
    if not opts.probe:
        for name,expected in json.loads((ROOT/'freeze.json').read_text()).items():
            if sha(ROOT/name)!=expected:
                raise ValueError('fixture mismatch')
    examples=json.loads((ROOT/'cases.json').read_text())
    with opts.output.open('x') as log:
        for model in (['2B'] if opts.probe else CFG['model_order']):
            run(opts,model,examples,log)


if __name__=='__main__':
    main()
