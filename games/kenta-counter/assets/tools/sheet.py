# usage: sheet.py out.png cols rows "item1|item2|..." [extra] [quality]
import sys,json,base64,subprocess
out,cols,rows,items=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4].split("|")
extra=sys.argv[5] if len(sys.argv)>5 else ""
q=sys.argv[6] if len(sys.argv)>6 else "low"
ref=sys.argv[7] if len(sys.argv)>7 else "ref.png"  # 画風見本（style-C-sticker.png を 512px に縮小したもの）
lst="; ".join(f"row {i//cols+1} col {i%cols+1}: {t}" for i,t in enumerate(items))
prompt=(f"A game asset sprite sheet on a fully transparent background. Exactly {cols} columns x {rows} rows grid, {len(items)} separate items, "
 "each item centered in its own cell with generous empty space between cells, nothing touching or overlapping, no grid lines, no text labels, no shadows on the background. "
 "Match the art style of the reference image exactly: sticker style, thick black outline plus an extra thick white die-cut border around each item, flat vivid colors, simple cel shading, cute and readable at small size. "
 f"Items: {lst}. {extra}")
cmd=["curl","-s","--max-time","400","https://api.openai.com/v1/images/edits","-H","Authorization: Bearer proxy-injected",
 "-F","model=gpt-image-2.6-sunburst","-F","image=@"+ref,"--form-string","prompt="+prompt,
 "-F","size=1024x1024","-F","quality="+q,"-F","background=transparent","-F","output_format=png"]
j=json.loads(subprocess.run(cmd,capture_output=True,text=True).stdout)
if "data" not in j: print(json.dumps(j)[:800]); sys.exit(1)
open(out,"wb").write(base64.b64decode(j["data"][0]["b64_json"])); print("ok",out,j.get("usage"))
