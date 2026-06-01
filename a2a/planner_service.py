
import os, json, re, traceback
from fastapi import FastAPI, Request, Header
import uvicorn

API_KEY = os.getenv("A2A_API_KEY")
COHERE_API_KEY = os.getenv("COHERE_API_KEY")
COHERE_MODEL = os.getenv("COHERE_MODEL", "command-a-03-2025")

if not COHERE_API_KEY:
    raise RuntimeError("COHERE_API_KEY required")

try:
    import cohere
    try:
        co = cohere.ClientV2(api_key=COHERE_API_KEY)
    except Exception:
        co = cohere.Client(api_key=COHERE_API_KEY)
except Exception as e:
    raise RuntimeError(f"Cohere init failed: {e}")

def safe_generate_chat(prompt: str, system_prompt: str, model: str=COHERE_MODEL, temperature: float=0.0, max_tokens: int=400) -> str:
    messages = []
    if system_prompt:
        messages.append({"role":"system","content":system_prompt})
    messages.append({"role":"user","content":prompt})
    if hasattr(co, "chat"):
        res = co.chat(model=model, messages=messages, max_tokens=max_tokens, temperature=temperature)
        try:
            return res.message.content[0].text.strip()
        except Exception:
            c = getattr(res, "message", None)
            if c and getattr(c, "content", None):
                content = c.content
                if isinstance(content, list) and content:
                    first = content[0]
                    if isinstance(first, dict) and "text" in first:
                        return first["text"].strip()
                    if hasattr(first, "text"):
                        return first.text.strip()
            raise RuntimeError("Unexpected Cohere response shape")
    else:
        raise RuntimeError("Installed Cohere client has no chat()")

def extract_structured_block(text: str):
    if not text or "{" not in text:
        return None
    m = re.search(r"\{.*?\}", text, flags=re.DOTALL)
    if not m:
        return None
    block = m.group(0)
    block_json_ready = re.sub(r'([{\s,])([a-zA-Z_][a-zA-Z0-9_]*)\s*:', r'\1"\2":', block)
    block_json_ready = block_json_ready.replace("'", '"')
    try:
        return json.loads(block_json_ready)
    except Exception:
        try:
            import ast
            return ast.literal_eval(block)
        except Exception:
            return None

app = FastAPI(title="PlannerAgent (A2A)")

@app.post("/rpc")
async def rpc(req: Request, x_api_key: str = Header(None)):
    if API_KEY is None or x_api_key != API_KEY:
        return {"jsonrpc":"2.0","error":{"code":-32001,"message":"Unauthorized"},"id":None}
    try:
        body = await req.json()
        method = body.get("method")
        params = body.get("params", {}) or {}
        req_id = body.get("id", None)

        if method == "plan_from_weather":
            weather_text = params.get("weather_text", "")
            constraints = params.get("constraints", {}) or {}
            system_prompt = params.get("system") or (
                "You are PlannerAgent, a pragmatic professional planner. Using the weather JSON provided, produce a single JSON block ONLY with keys: summary, decision (Plan outdoors/Plan indoors/Hybrid), plan (list of steps), reason, followup. Do NOT output anything else."
            )
            parsed_weather = extract_structured_block(weather_text) or {}
            ctx = json.dumps({"weather":parsed_weather,"raw":weather_text,"constraints":constraints}, ensure_ascii=False)
            prompt = (
                "Using the following context JSON, produce a concise meetup plan as a single JSON block.\n\n"
                f"Context: {ctx}\n\n"
                "Output MUST be exactly one JSON block and nothing else. Keys: summary, decision, plan, reason, followup."
            )
            out = safe_generate_chat(prompt=prompt, system_prompt=system_prompt, model=COHERE_MODEL, temperature=0.0, max_tokens=400)
            plan_json = extract_structured_block(out)
            if plan_json is None:
                try:
                    plan_json = json.loads(out)
                except Exception:
                    raise RuntimeError(f"Planner parse failed. Raw: {out[:300]}")
            return {"jsonrpc":"2.0","result":{"text":out,"plan":plan_json},"id":req_id}

        return {"jsonrpc":"2.0","error":{"code":-32601,"message":"Method not found"},"id":req_id}
    except Exception as e:
        tb = traceback.format_exc()
        with open("planner_error.log","a",encoding="utf-8") as ef:
            ef.write(tb + "\n---\n")
        return {"jsonrpc":"2.0","error":{"code":-32000,"message":"Internal server error (see planner_error.log)","data":str(e)[:400]}, "id": None}

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8002)
