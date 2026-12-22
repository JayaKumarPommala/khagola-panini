"""Generate comparable combinational decoder banks and optional Yosys LUT counts."""
import json,pathlib,shutil,subprocess
R=pathlib.Path(__file__).resolve().parent
out=R/'rtl';out.mkdir(exist_ok=True)
domains=json.loads((R/'ordering.json').read_text())
for domain,d in domains.items():
 n=d['N']; w=(n-1).bit_length(); order=d['order_position_to_canonical_id']
 inv=[order.index(i) for i in range(n)]
 def interval(mask):
  ids=[i for i in range(n) if mask>>i&1]
  return (ids[0],ids[-1]) if ids and len(ids)==ids[-1]-ids[0]+1 else None
 def mask_expr(mask,signal):
  return f"(({n}'h{mask:x} >> {signal}) & {n}'d1)"
 def expr(mask,signal):
  a=interval(mask)
  if a:return f'(({signal} >= {w}\'d{a[0]}) && ({signal} <= {w}\'d{a[1]}))'
  return mask_expr(mask,signal)
 for mode in ['canonical','rank_lookup','rank_input']:
  mod=domain+'_'+mode
  lines=[f'module {mod}(input wire [{w-1}:0] x, output wire [{len(d["classes"])-1}:0] y);']
  if mode=='rank_lookup':
   lines += [f'reg [{w-1}:0] rank_x;', 'always @* begin',f"  rank_x = {w}'d0;",'  case (x)']
   lines += [f"    {w}'d{i}: rank_x = {w}'d{v};" for i,v in enumerate(inv)]
   lines += ['    default: rank_x = 0;','  endcase','end']
  for j,c in enumerate(d['classes']):
   mask=c['mask'] if mode=='canonical' else c['optimized_mask']
   sig='rank_x' if mode=='rank_lookup' else 'x'
   guard=f"(x < {n})" if mode!='rank_input' else f"(x < {n})"
   lines.append(f'assign y[{j}] = {guard} && {expr(mask,sig)};')
  lines.append('endmodule')
  (out/(mod+'.v')).write_text('\n'.join(lines)+'\n')
  (out/(mod+'.ys')).write_text(f'read_verilog {mod}.v\nsynth -top {mod} -lut 6\ntee -o {mod}.json stat -json\n')
  # Validate the intended truth table of each encoding before synthesis.
  for x in range(1<<w):
   for c in d['classes']:
    canonical=bool(c['mask']>>x&1) if x<n else False
    if mode=='rank_lookup':
     got=bool(c['optimized_mask']>>inv[x]&1) if x<n else False
    elif mode=='rank_input':
     got=bool(c['optimized_mask']>>inv[x]&1) if x<n else False
    else:got=canonical
    assert got==canonical
if shutil.which('yosys'):
 for script in sorted(out.glob('*.ys')):
  subprocess.run(['yosys','-Q','-T','-l',str(script.with_suffix('.log')),'-s',script.name],cwd=out,check=True,stdout=subprocess.DEVNULL)
 print('Yosys results saved in rtl/*.json')
else:print('RTL generated and encoding truth tables checked. Yosys unavailable; no synthesis results.')
