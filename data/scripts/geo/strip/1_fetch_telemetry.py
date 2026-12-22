import json,urllib.request,time,datetime as dt
def g(p):
    for k in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request("https://api.openf1.org/v1/"+p,headers={"User-Agent":"track-reference-script/1.0"}),timeout=60))
        except urllib.error.HTTPError as e:
            print(e.code,p); 
            if e.code in(401,403): raise SystemExit("refused")
            time.sleep(10)
r=g("sessions?session_key=11420"); print(r[0]["meeting_key"]); mk=r[0]["meeting_key"]; time.sleep(1)
S=g(f"sessions?meeting_key={mk}"); [print(s["session_key"],s["session_name"],s["date_start"]) for s in S]; time.sleep(1)
qk=[s for s in S if s["session_name"]=="Qualifying"][0]["session_key"]
L=g(f"laps?session_key={qk}&driver_number=12"); best=min((l for l in L if l["lap_duration"]),key=lambda l:l["lap_duration"]); print(best); time.sleep(1)
a=dt.datetime.fromisoformat(best["date_start"]); b=a+dt.timedelta(seconds=best["lap_duration"]+4); a0=a-dt.timedelta(seconds=4)
f=lambda d:d.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3]
car=g(f"car_data?session_key={qk}&driver_number=12&date>={f(a0)}&date<={f(b)}"); time.sleep(1)
loc=g(f"location?session_key={qk}&driver_number=12&date>={f(a0)}&date<={f(b)}")
json.dump(dict(lap=best,car=car,loc=loc),open("q12.json","w")); print(len(car),len(loc))
