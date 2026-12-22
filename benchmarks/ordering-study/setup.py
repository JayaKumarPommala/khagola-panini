import pathlib,subprocess,json
root=pathlib.Path(__file__).resolve().parent
src=root/'source'
for name,sha in json.loads((root/'source-manifest.json').read_text()).items():
 actual=subprocess.check_output(['git','hash-object',str(src/name)],text=True).strip()
 if actual!=sha:raise SystemExit('Source hash mismatch: '+name)
s=(src/'compiler/khc.cjs').read_text()
s=s[:s.index("fs.mkdirSync('generated'")]+'\nmodule.exports = { parse, cemit }\n'
(src/'compiler/parse-only.cjs').write_text(s)
print('Verified source blobs and prepared compiler adapter')
