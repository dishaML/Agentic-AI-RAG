"""Opt-in integration demo. Only synthetic text is sent to NVIDIA."""
import os, tempfile, subprocess, sys, time
from pathlib import Path
from contextlib import contextmanager
import requests
from pptx import Presentation
from PyPDF2 import PdfWriter
from PyPDF2.generic import NameObject, DictionaryObject, DecodedStreamObject

def cli(*args):
    print("> python -m src.cli", *args, flush=True)
    out=subprocess.check_output([sys.executable,"-m","src.cli",*map(str,args)],text=True)
    print(out,flush=True)
    return out

def main():
    import socket
    with tempfile.TemporaryDirectory() as tmp:
        os.environ["RAG_DATA_DIR"]=tmp
        with socket.socket() as s:
            s.bind(("127.0.0.1",0)); port=s.getsockname()[1]
        base=os.environ["ACADEMIC_API_URL"]=f"http://127.0.0.1:{port}"
        @contextmanager
        def server():
            stopfile=Path(tmp)/"stop-server"
            stopfile.unlink(missing_ok=True)
            worker = """import sys,threading,time,uvicorn
from pathlib import Path
server=uvicorn.Server(uvicorn.Config("src.api:app",host="127.0.0.1",port=int(sys.argv[1])))
def stop():
    while not Path(sys.argv[2]).exists(): time.sleep(.15)
    server.should_exit=True
threading.Thread(target=stop,daemon=True).start()
server.run()
"""
            args=[sys.executable,"-c",worker,str(port),str(stopfile)]
            print(">",*args,flush=True)
            proc=subprocess.Popen(args)
            try:
                for _ in range(180):
                    if proc.poll() is not None: raise RuntimeError("API startup failed")
                    try:
                        if requests.get(base+"/health",timeout=2).ok: break
                    except requests.ConnectionError: pass
                    time.sleep(1)
                else: raise TimeoutError("API startup")
                yield
            finally:
                stopfile.touch()
                proc.wait(timeout=45)
        with server():
            cli("health")
            assert requests.get(base+"/docs").ok
            assert requests.post(base+"/query",json={"question":"What is light?"}).status_code==409
            assert requests.post(base+"/upload",files={"file":("demo.txt",b"text")}).status_code==400
            print("PASS: docs, empty index, unsupported upload",flush=True)
            d=Path(tmp);prs=Presentation();slide=prs.slides.add_slide(prs.slide_layouts[5]);slide.shapes.title.text="The fictional observatory uses 37 light sensors.";prs.save(d/"demo.pptx")
            w=PdfWriter();w.add_blank_page(500,500);p=w.pages[0];font=DictionaryObject({NameObject("/Type"):NameObject("/Font"),NameObject("/Subtype"):NameObject("/Type1"),NameObject("/BaseFont"):NameObject("/Helvetica")});p[NameObject("/Resources")]=DictionaryObject({NameObject("/Font"):DictionaryObject({NameObject("/F1"):font})});stream=DecodedStreamObject();stream.set_data(b"BT /F1 12 Tf 10 300 Td (Each light sensor measures violet light.) Tj ET");p[NameObject("/Contents")]=w._add_object(stream);w.write(str(d/"demo.pdf"))
            cli("upload",d/"demo.pptx");cli("upload",d/"demo.pdf")
            assert requests.get(base+"/health").json()["document_chunks"]==2
            assert "only answer questions" in cli("ask","hi")
            a=cli("ask","How many sensors does the fictional observatory use and what do they measure?")
            assert "37" in a and "violet" in a.lower() and "demo.pdf" in a and "demo.pptx" in a and "could not verify" not in a.lower()
            print("PASS: live two-document answer with both source references",flush=True)
            r=requests.post(base+"/query",json={"question":"What is the name of the observatory director?","rewriting":False,"multihop":False},timeout=300);r.raise_for_status(); answer=r.json()["answer"];print("Missing-evidence answer:",answer,flush=True)
            assert any(x in answer.lower() for x in ("insufficient","not ","doesn’t","doesn't","cannot","no information","unable"))
        with server():
            assert requests.get(base+"/health").json()["document_chunks"]==2
            print("PASS: index survived API restart",flush=True)
    print("PASS: isolated end-to-end demo complete",flush=True)
if __name__=="__main__":main()


