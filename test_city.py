from streamlit.testing.v1 import AppTest
a=AppTest.from_file("app.py",default_timeout=20).run()
assert not a.exception and len(a.get("plotly_chart"))==6
print([x.value for x in a.metric])
assert "Ormond Beach example" not in a.radio[0].options
baseline=[m.value for m in a.metric[:4]]
assert len(a.metric)==9
import json
charts=a.get("plotly_chart")
pct=json.loads(charts[-1].proto.spec)["data"][0]
assert pct["orientation"]=="h" and len(pct["x"])==4
assert a.subheader[-1].value=="Percentage increase"
for i,chart in enumerate([charts[0],charts[2],charts[1]]):
    before=json.loads(chart.proto.spec)["data"][0]["y"][0]
    assert baseline[i]==[f"{before:,.2f}",f"{before*1e6:,.0f}",f"{before:,.0f}"][i]
a.slider[0].set_value(2).run()
assert baseline==[m.value for m in a.metric[:4]]
assert a.metric[4].value=="1,839.60"
a.selectbox[-1].select(0).run()
assert a.metric[7].value=="+$0.00"
a.radio[0].set_value("Manual inputs").run()
a.text_input[0].set_value("Ormond Beach").run()
assert len(a.number_input)==4 and all(x.value is None for x in a.number_input)
for field,v in zip(a.number_input,[43976,19638,1104.,156.09]):
    field.set_value(v)
a.run()
assert not a.exception and len(a.get("plotly_chart"))==6
a.text_input[0].set_value("Gainesville").run()
assert not a.exception and len(a.number_input)==4 and all(x.value is None for x in a.number_input)
assert not a.get("plotly_chart")
print("PASS")
