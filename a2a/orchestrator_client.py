
import json, uuid, requests, os, time, datetime

A2A_API_KEY = os.getenv("A2A_API_KEY")
def load_agent_card(path):
    with open(path,"r",encoding="utf-8") as f:
        return json.load(f)

def jsonrpc_call(endpoint, method, params, api_key, timeout=60):
    payload = {"jsonrpc":"2.0","method":method,"params":params,"id":str(uuid.uuid4())}
    headers = {"Content-Type":"application/json","X-API-KEY":api_key}
    resp = requests.post(endpoint, json=payload, headers=headers, timeout=timeout)
    resp.raise_for_status()
    return resp.json()

def orchestrate(city="Pune", date=None, save_path=None):
    if date is None:
        date = (datetime.date.today() + datetime.timedelta(days=1)).isoformat()
    weather_card = load_agent_card("agent_card_weather.json")
    planner_card = load_agent_card("agent_card_planner.json")
    planner_question = f"Please provide weather for {city} on {date}"
    transcript = []
    transcript.append({"speaker":"PlannerAgent","content":planner_question,"ts":datetime.datetime.now().isoformat()})
    # Weather RPC
    weather_resp = jsonrpc_call(weather_card["endpoint"], "generate_weather",
                                {"city":city,"date":date,"prompt":planner_question,"system":None},
                                api_key=A2A_API_KEY)
    weather_result = weather_resp.get("result",{})
    weather_text = weather_result.get("text","")
    transcript.append({"speaker":"WeatherAgent","content":weather_text,"ts":datetime.datetime.now().isoformat()})
    # Planner RPC
    planner_resp = jsonrpc_call(planner_card["endpoint"], "plan_from_weather",
                                {"weather_text":weather_text,"constraints":{"max_duration_hours":3},"system":None},
                                api_key=A2A_API_KEY)
    planner_result = planner_resp.get("result",{})
    planner_plan = planner_result.get("plan",{})
    transcript.append({"speaker":"PlannerAgent","content":json.dumps(planner_plan, ensure_ascii=False, indent=2),"ts":datetime.datetime.now().isoformat()})
    # short decision line
    decision = planner_plan.get("decision","")
    reason = planner_plan.get("reason","")
    if decision:
        transcript.append({"speaker":"PlannerAgent","content":f"{decision} — {reason}","ts":datetime.datetime.now().isoformat()})
    out = {"meta":{"city":city,"date":date,"runtime_seconds":None},"transcript":transcript}
    fname = save_path or f"transcript_{city}_{date}.json".replace(" ","_")
    with open(fname,"w",encoding="utf-8") as f:
        json.dump(out,f, ensure_ascii=False, indent=2)
    return out

def batch_test(n=20, delay=6):
    import random
    cities = ["Pune","Mumbai","Delhi","Bengaluru","Chennai","Kolkata","Hyderabad","Jaipur","Lucknow","Ahmedabad"]
    results = []
    for i in range(n):
        city = random.choice(cities)
        date = (datetime.date.today() + datetime.timedelta(days=random.randint(1,30))).isoformat()
        res = orchestrate(city=city, date=date, save_path=f"transcript_{i+1}.json")
        results.append(res)
        time.sleep(delay)
    with open("batch_transcripts.json","w",encoding="utf-8") as f:
        json.dump(results,f, ensure_ascii=False, indent=2)
    return results

if __name__=="__main__":
    print("Running single orchestrate example...")
    print(json.dumps(orchestrate(city="Pune", date="2025-09-10"), indent=2, ensure_ascii=False))
