from streamlit.testing.v1 import AppTest
a=AppTest.from_file("app.py",default_timeout=20).run()
assert not a.exception and len(a.get("plotly_chart"))==6
print([x.value for x in a.metric])
a.slider[0].set_value(2).run()
assert a.metric[0].value=="1,839.60"
a.selectbox[-1].select(0).run()
assert a.metric[-1].value=="+$0.00"
a.radio[0].set_value("Manual inputs").run()
assert not a.exception and len(a.get("plotly_chart"))==6
print('PASS')
