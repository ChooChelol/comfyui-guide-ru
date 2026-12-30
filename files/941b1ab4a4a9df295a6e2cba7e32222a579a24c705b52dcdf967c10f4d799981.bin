"""CPU-only levels of a vanilla SDXL schedule in the installed ComfyUI environment.
Requires running from a ComfyUI checkout with its Python. Reads no checkpoint.
"""
from pathlib import Path
import sys,json,contextlib

def main():
    p=Path.cwd()
    if not (p/'comfy/samplers.py').is_file():raise SystemExit('Запустите из корня установленного ComfyUI его собственным Python.')
    sys.path.insert(0,str(p));sys.argv=[sys.argv[0],'--cpu']
    with contextlib.redirect_stdout(sys.stderr):
        import comfy.options
        comfy.options.enable_args_parsing()
        import comfy.samplers,comfy.model_sampling as ms
        class Vanilla:
            sampling_settings={'linear_start':.00085,'linear_end':.012,'timesteps':1000}
        m=ms.ModelSamplingDiscrete(Vanilla());data={k:[float(i) for i in comfy.samplers.calculate_sigmas(m,k,24).cpu()] for k in ['normal','karras','exponential']}
    for key,v in data.items():assert len(v)==25 and all(a>=b>=0 for a,b in zip(v,v[1:])) and v[-1]==0,key
    print(json.dumps(data,allow_nan=False))
if __name__=='__main__':main()
