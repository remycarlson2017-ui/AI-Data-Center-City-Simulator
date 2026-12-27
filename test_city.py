from streamlit.testing.v1 import AppTest
a=AppTest.from_file("app.py",default_timeout=20).run()
assert not a.exception and len(a.get("plotly_chart"))==6
print([x.value for x in a.metric])
a.slider[0].set_value(2).run()
assert a.metric[0].value=="1,839.60"
a.selectbox[-1].select(0).run()
assert a.metric[-1].value=="+$0.00"
a.radio[0].set_value("Ormond Beach example").run()
assert any("43,976 residents" in c.value and "19,638 households" in c.value for c in a.caption)
assert len(a.get("plotly_chart"))==6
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
