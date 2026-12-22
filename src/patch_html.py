import io

pairs = [
    ("<div class=\"k\"><div class=\"l\">عدد الشقق</div><div class=\"v\">223</div></div>",
     "<div class=\"k\"><div class=\"l\">عدد الشقق</div><div class=\"v\">242</div></div>"),
    ("<div class=\"k\"><div class=\"l\">وسيط سعر المتر</div><div class=\"v\">36,414</div></div>",
     "<div class=\"k\"><div class=\"l\">وسيط سعر المتر</div><div class=\"v\">36,697</div></div>"),
    ("<div class=\"k\"><div class=\"l\">وسيط المساحة</div><div class=\"v\">166 م²</div></div>",
     "<div class=\"k\"><div class=\"l\">وسيط المساحة</div><div class=\"v\">160 م²</div></div>"),
    ("223 شقة معروضة للبيع، جمعتها من إعلانات RE/MAX مصر في 22 ديسمبر 2026",
     "242 شقة معروضة للبيع، جمعتها من إعلانات RE/MAX مصر في 22 ديسمبر 2026"),
    ("50,820 جنيه/م² للشقق 90-130 م² مقابل 34,800 للشقق 250-400 م².",
     "50,820 جنيه/م² للشقق 90-130 م² مقابل 34,000 للشقق 250-400 م²."),
    ("علاوة الكمبوند 7% بس، والمدن الجديدة مش أغلى من القاهرة القديمة.",
     "علاوة الكمبوند 12.5% بس، والمدن الجديدة والقديمة في نفس المستوى."),
    ("النموذج اللي بيستخدم المنطقة والمساحة والكمبوند وسيط خطأه 21% على بيانات ما شافهاش، مقابل 25% لو استخدمنا وسيط المنطقة لوحده. العينة 223 شقة",
     "النموذج اللي بيستخدم المنطقة والمساحة والكمبوند وسيط خطأه 20.2% على بيانات ما شافهاش، مقابل 26.0% لو استخدمنا وسيط المنطقة لوحده. العينة 242 شقة"),
]
p = "/workspace/eg-housing/dashboard/results.html"
s = io.open(p, encoding="utf-8").read()
for a, b in pairs:
    if a not in s:
        print("MISS results:", a[:60])
    s = s.replace(a, b)
io.open(p, "w", encoding="utf-8").write(s)

mp = "/workspace/eg-housing/powerbi/dashboard_mock.html"
m = io.open(mp, encoding="utf-8").read()
mpairs = [
    ("223 شقة للبيع", "242 شقة للبيع"),
    ("<div class=\"kpi\"><div class=\"l\">عدد الشقق</div><div class=\"v\">223</div></div>",
     "<div class=\"kpi\"><div class=\"l\">عدد الشقق</div><div class=\"v\">242</div></div>"),
    ("<div class=\"kpi\"><div class=\"l\">وسيط سعر المتر</div><div class=\"v\">36,414</div></div>",
     "<div class=\"kpi\"><div class=\"l\">وسيط سعر المتر</div><div class=\"v\">36,697</div></div>"),
    ("<div class=\"kpi\"><div class=\"l\">نسبة الشقق في كمبوند</div><div class=\"v\">55%</div></div>",
     "<div class=\"kpi\"><div class=\"l\">نسبة الشقق في كمبوند</div><div class=\"v\">56%</div></div>"),
    ("<tr><td>New Cairo</td><td>30</td><td>50,360</td><td><span class=\"pill\">+38%</span></td></tr>",
     "<tr><td>New Cairo</td><td>33</td><td>57,143</td><td><span class=\"pill\">+56%</span></td></tr>"),
    ("<tr><td>Heliopolis</td><td>17</td><td>40,134</td><td><span class=\"pill\">+10%</span></td></tr>",
     "<tr><td>Heliopolis</td><td>17</td><td>40,134</td><td><span class=\"pill\">+9%</span></td></tr>"),
    ("<tr><td>6th of October</td><td>56</td><td>36,058</td><td><span class=\"pill\">-1%</span></td></tr>",
     "<tr><td>6th of October</td><td>61</td><td>37,079</td><td><span class=\"pill\">+1%</span></td></tr>"),
    ("<tr><td>Sheikh Zayed</td><td>98</td><td>36,000</td><td><span class=\"pill\">-1%</span></td></tr>",
     "<tr><td>Sheikh Zayed</td><td>106</td><td>36,000</td><td><span class=\"pill\">-2%</span></td></tr>"),
    ("<tr><td>Nasr City</td><td>7</td><td>35,333</td><td><span class=\"pill\">-3%</span></td></tr>",
     "<tr><td>Nasr City</td><td>8</td><td>34,333</td><td><span class=\"pill\">-6%</span></td></tr>"),
    ("<tr><td>El Shorouk</td><td>5</td><td>31,250</td><td><span class=\"pill\">-14%</span></td></tr>",
     "<tr><td>El Shorouk</td><td>5</td><td>31,250</td><td><span class=\"pill\">-15%</span></td></tr>"),
]
for a, b in mpairs:
    if a not in m:
        print("MISS mock:", a[:60])
    m = m.replace(a, b)
io.open(mp, "w", encoding="utf-8").write(m)
print("patched")
