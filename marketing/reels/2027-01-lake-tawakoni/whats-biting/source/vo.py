import numpy as np, onnxruntime as ort, soundfile as sf, sys, json
from kokoro_onnx.tokenizer import Tokenizer
t=Tokenizer(); s=ort.InferenceSession('k.onnx',providers=['CPUExecutionProvider'])
def say(text,voice,speed):
    ph=t.phonemize(text,'en-us'); ids=t.tokenize(ph)
    v=np.fromfile(voice+'.bin',dtype=np.float32).reshape(-1,1,256)[len(ids)]
    return s.run(None,{'input_ids':np.array([[0]+ids+[0]],dtype=np.int64),'style':v,'speed':np.array([speed],dtype=np.float32)})[0].flatten()
L=["Out here, nobody asks what you do for a living.","They just ask what's biting.","So you throw the net.","And you wait.","You wait some more.","Then the whole day happens at once.","And you ride home in the dark, smiling at nothing.","Lake Tawakoni, Texas.","And when you're done, there's a warm bed in Wills Point."]
if __name__=='__main__':
  for v in sys.argv[1:]:
    for i,x in enumerate(L):
      a=say(x,v,.88); sf.write(f'{v}_{i}.wav',a,24000); print(v,i,round(len(a)/24000,2))
