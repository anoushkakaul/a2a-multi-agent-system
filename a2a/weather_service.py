
import os, json, re, traceback
from fastapi import FastAPI, Request, Header, HTTPException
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

def safe_generate_chat(prompt: str, system_prompt: str, model: str=COHERE_MODEL, temperature: float=0.0, max_tokens: int=220) -> str:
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

app = FastAPI(title="WeatherAgent (A2A)")

@app.post("/rpc")
async def rpc(req: Request, x_api_key: str = Header(None)):
    if API_KEY is None or x_api_key != API_KEY:
        return {"jsonrpc":"2.0","error":{"code":-32001,"message":"Unauthorized"},"id":None}
    try:
        body = await req.json()
        method = body.get("method")
        params = body.get("params", {}) or {}
        req_id = body.get("id", None)

        if method == "generate_weather":
            city = params.get("city", "Pune")
            date = params.get("date")
            user_prompt = params.get("prompt") or f"Please provide weather for {city} on {date}"
            system_prompt = params.get("system") or (
                "You are WeatherAgent. Output TWO parts ONLY: 1) one short human summary sentence. "
                "2) Immediately after, a single JSON block exactly like: { city: \"City\", date: \"YYYY-MM-DD\", condition: \"text\", temp_c: 25, chances_of_precipitation: 30, advice: \"text\" }."
            )
            # Call LLM (may raise)
            text = safe_generate_chat(user_prompt, system_prompt=system_prompt, model=COHERE_MODEL, temperature=0.0, max_tokens=220)
            structured = extract_structured_block(text)
            return {"jsonrpc":"2.0", "result":{"text":text,"structured":structured}, "id":req_id}

        return {"jsonrpc":"2.0","error":{"code":-32601,"message":"Method not found"},"id":req_id}
    except Exception as e:
        tb = traceback.format_exc()
        with open("weather_error.log","a",encoding="utf-8") as ef:
            ef.write(tb + "\n---\n")
        return {"jsonrpc":"2.0","error":{"code":-32000,"message":"Internal server error (see weather_error.log)","data":str(e)[:400]}, "id": None}

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8001)
