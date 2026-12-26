"""Compute per-shot inverse depth, regularized for small virtual cameras."""
from pathlib import Path
import numpy as np, cv2 as cv, onnxruntime as ort, time
from PIL import Image
root = Path(__file__).resolve().parent
pic = root/'assets/plates'
work = root/'assets/depth'
work.mkdir(parents=True,exist_ok=True)
model = root/'depth.onnx'
def run():
    op=ort.SessionOptions()
    op.intra_op_num_threads=5
    s=ort.InferenceSession(str(model),sess_options=op,providers=['CPUExecutionProvider'])
    for path in sorted(pic.glob('[0-9][0-9]-*.png')):
        key=path.name[:2]
        dest=work/(key+'.npy')
        if dest.exists():continue
        rgb=np.array(Image.open(path).convert('RGB'))
        print(key,rgb.shape,flush=True)
        a=cv.resize(rgb,(896,504),interpolation=cv.INTER_AREA)/255.
        a=(a-[.485,.456,.406])/[.229,.224,.225]
        d=s.run(None,{s.get_inputs()[0].name:np.ascontiguousarray(a.transpose(2,0,1)[None],np.float32)})[0].squeeze()
        lo,hi=np.percentile(d,[.35,99.65])
        d=np.clip((d-lo)/(hi-lo),0,1).astype('f4')
        # Reduce depth discontinuities at fine foreground leaves and tiled roof edges.
        d=cv.bilateralFilter(d,9,.09,4)
        d=cv.GaussianBlur(d,(0,0),1.7 if key not in ['02','14','17','19'] else 3.3)
        np.save(dest,d)
if __name__=='__main__': run()
