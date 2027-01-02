from faster_whisper import WhisperModel;import sys,subprocess,numpy as np
m=WhisperModel('/tmp/wh',compute_type='int8',cpu_threads=4)
for f in sys.argv[1:]:
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    print(f.split('/')[-1],[(round(s.start,1),round(s.end,1),s.text,round(s.no_speech_prob,2)) for s in m.transcribe(a)[0]],flush=True)
