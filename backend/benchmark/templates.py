import random
import sympy as sp

FORMAT = {
    "en": "End your reply with a final line in this format: Answer: <value>",
"hi": "अपने उत्तर को अंतिम पंक्ति में इस प्रारूप में लिखें: Answer: <मान>",
    "hinglish": "Apne reply ki last line is format mein likhiye: Answer: <value>",
}


def _pack(tid, params, ans, ctx, q, paraphrase, distractor):
    return {"template_id": tid, "params": params, "answer": ans,
            "ctx": ctx, "q": q, "paraphrase": paraphrase, "distractor": distractor}


def t_discount(seed):
    r = random.Random(seed)
    price = r.choice([800, 1200, 2000, 2400])
    d1, d2 = r.choice([10, 20]), r.choice([5, 10, 25])
    ans = sp.Rational(price) * (1 - sp.Rational(d1, 100)) * (1 - sp.Rational(d2, 100))
    return _pack(
        "discount_chain", {"price": price, "d1": d1, "d2": d2}, ans,
        ctx={"en": f"A shirt costs Rs {price}. A {d1}% discount is applied first, and then a further {d2}% discount is given on the new price.",
             "hi": f"एक शर्ट की कीमत Rs {price} है। पहले उस पर {d1}% की छूट दी जाती है और फिर नई कीमत पर {d2}% की अतिरिक्त छूट दी जाती है।",
             "hinglish": f"Ek shirt ki price Rs {price} hai. Pehle us par {d1}% ka discount diya jaata hai, aur phir nayi price par {d2}% ka ek aur discount milta hai."},
        q={"en": "What is the final price (in Rs)?",
           "hi": "शर्ट की अंतिम कीमत (Rs में) कितनी होगी?",
           "hinglish": "Shirt ki final price (Rs mein) kitni hogi?"},
        paraphrase={"en": f"The marked price of a shirt is Rs {price}. The shop first reduces it by {d1}%, then reduces the reduced price by another {d2}%. How much does the shirt cost after both reductions (in Rs)?"},
        distractor={"en": "The shop has been open since 2015 and has 40 employees.",
                    "hi": "यह दुकान 2015 से खुली है और इसमें 40 कर्मचारी काम करते हैं।",
                    "hinglish": "Ye shop 2015 se khuli hai aur isme 40 employees kaam karte hain."})


def t_round_trip(seed):
    r = random.Random(seed)
    s1, s2 = r.choice([(40, 60), (60, 90), (30, 45), (20, 30), (50, 75)])
    ans = sp.Rational(2 * s1 * s2, s1 + s2)
    return _pack(
        "round_trip_speed", {"s1": s1, "s2": s2}, ans,
        ctx={"en": f"Ravi drives from his home to a town at {s1} km/h and returns by the same road at {s2} km/h.",
             "hi": f"रवि अपने घर से एक कस्बे तक {s1} किमी/घंटा की गति से जाता है और उसी रास्ते से {s2} किमी/घंटा की गति से वापस आता है।",
             "hinglish": f"Ravi apne ghar se ek kasbe tak {s1} km/h ki speed se jaata hai aur usi raste se {s2} km/h ki speed se wapas aata hai."},
        q={"en": "What is his average speed for the whole round trip (in km/h)?",
           "hi": "पूरी यात्रा (जाने और वापस आने) की औसत गति कितनी है (किमी/घंटा में)?",
           "hinglish": "Poori round trip mein uski average speed kitni hai (km/h mein)?"},
        paraphrase={"en": f"A man travels to a town and back along the same road. The outward trip is at {s1} km/h and the return trip is at {s2} km/h. Find the average speed over the entire journey (in km/h)."},
        distractor={"en": "Ravi's car was bought in 2019 and has a 35-litre fuel tank.",
                    "hi": "रवि की कार 2019 में खरीदी गई थी और उसके ईंधन टैंक की क्षमता 35 लीटर है।",
                    "hinglish": "Ravi ki car 2019 mein kharidi gayi thi aur uska tank 35 litre ka hai."})


def t_linear(seed):
    r = random.Random(seed)
    a, b, x0 = r.randint(2, 9), r.randint(3, 25), r.randint(3, 40)
    c = a * x0 + b
    x = sp.symbols("x")
    ans = sp.solve(sp.Eq(a * x + b, c), x)[0]
    return _pack(
        "two_step_linear", {"a": a, "b": b, "c": c}, ans,
        ctx={"en": f"A number is multiplied by {a} and then {b} is added to the result. The final result is {c}.",
             "hi": f"एक संख्या को {a} से गुणा किया जाता है और फिर परिणाम में {b} जोड़ा जाता है। अंतिम परिणाम {c} आता है।",
             "hinglish": f"Ek number ko {a} se multiply kiya jaata hai aur phir result mein {b} add kiya jaata hai. Final result {c} aata hai."},
        q={"en": "What is the number?", "hi": "वह संख्या क्या है?", "hinglish": "Woh number kya hai?"},
        paraphrase={"en": f"Add {b} to {a} times a certain number and you get {c}. Find that number."},
        distractor={"en": "Priya wrote this puzzle on 14 March for her class of 30 students.",
                    "hi": "प्रिया ने यह पहेली 14 मार्च को अपनी 30 विद्यार्थियों की कक्षा के लिए लिखी थी।",
                    "hinglish": "Priya ne ye puzzle apni 30 students ki class ke liye 14 March ko likha tha."})


def t_simple_interest(seed):
    r = random.Random(seed)
    p, rate, yrs = r.choice([5000, 8000, 12000, 15000]), r.choice([4, 5, 6, 8]), r.choice([2, 3, 4, 5])
    ans = sp.Rational(p) * (1 + sp.Rational(rate * yrs, 100))
    return _pack(
        "simple_interest_amount", {"principal": p, "rate": rate, "years": yrs}, ans,
        ctx={"en": f"Anita deposits Rs {p} in a bank that pays simple interest at {rate}% per year for {yrs} years.",
             "hi": f"अनीता एक बैंक में Rs {p} जमा करती है, जो {yrs} साल तक {rate}% वार्षिक साधारण ब्याज देता है।",
             "hinglish": f"Anita ek bank mein Rs {p} jama karti hai, jo {yrs} saal tak {rate}% prati varsh ki dar se simple interest deta hai."},
        q={"en": "What is the total amount she gets at the end (in Rs)?",
           "hi": "अंत में उसे कुल कितनी राशि (Rs में) मिलेगी?",
           "hinglish": "End mein use kul kitni amount (Rs mein) milegi?"},
        paraphrase={"en": f"A bank gives simple interest of {rate}% per annum. If Anita puts Rs {p} in it for {yrs} years, what will be the sum of her principal and interest (in Rs)?"},
        distractor={"en": "The bank's nearest branch is 12 km from her home and opens at 10 AM.",
                    "hi": "बैंक की सबसे नजदीकी शाखा उसके घर से 12 किमी दूर है और सुबह 10 बजे खुलती है।",
                    "hinglish": "Bank ki sabse nazdeeki branch uske ghar se 12 km door hai aur subah 10 baje khulti hai."})


def t_work_time(seed):
    r = random.Random(seed)
    a, b = r.choice([(12, 24), (10, 15), (20, 30), (15, 30), (6, 12)])
    ans = sp.Rational(a * b, a + b)
    return _pack(
        "work_together", {"a_days": a, "b_days": b}, ans,
        ctx={"en": f"Meera can paint a wall in {a} days and Sana can paint the same wall in {b} days.",
             "hi": f"मीरा एक दीवार को {a} दिन में रंग सकती है और सना उसी दीवार को {b} दिन में रंग सकती है।",
             "hinglish": f"Meera ek deewar ko {a} din mein paint kar sakti hai aur Sana usi deewar ko {b} din mein paint kar sakti hai."},
        q={"en": "If they work together, in how many days will they finish the wall?",
           "hi": "यदि वे दोनों मिलकर काम करें, तो दीवार को रंगने में कितने दिन लगेंगे?",
           "hinglish": "Agar dono milkar kaam karein, toh deewar paint karne mein kitne din lagenge?"},
        paraphrase={"en": f"One painter finishes a wall alone in {a} days; another painter needs {b} days for the same wall. Working together at their usual speeds, how many days do they need?"},
        distractor={"en": "The wall is part of a school building that has 3 floors and was built in 1998.",
                    "hi": "यह दीवार एक स्कूल भवन का हिस्सा है, जिसमें 3 मंजिलें हैं और जो 1998 में बना था।",
                    "hinglish": "Ye deewar ek school building ka hissa hai, jisme 3 floors hain aur jo 1998 mein bani thi."})


def t_average(seed):
    r = random.Random(seed)
    n, m, delta = r.choice([4, 9]), r.choice([55, 60, 65, 70]), r.choice([1, 2, 3])
    new = m + delta
    ans = sp.Integer((n + 1) * new - n * m)
    return _pack(
        "average_new_member", {"n": n, "avg": m, "new_avg": new}, ans,
        ctx={"en": f"The average marks of {n} students in a test is {m}. When one more student joins, the average marks of all {n + 1} students becomes {new}.",
             "hi": f"एक परीक्षा में {n} विद्यार्थियों के औसत अंक {m} हैं। एक और विद्यार्थी के जुड़ने पर सभी {n + 1} विद्यार्थियों के औसत अंक {new} हो जाते हैं।",
             "hinglish": f"Ek test mein {n} students ke average marks {m} hain. Ek aur student ke judne par sabhi {n + 1} students ke average marks {new} ho jaate hain."},
        q={"en": "How many marks did the new student score?",
           "hi": "नए विद्यार्थी ने कितने अंक प्राप्त किए?",
           "hinglish": "Naye student ke kitne marks aaye?"},
        paraphrase={"en": f"{n} students scored an average of {m} marks. After a new student is added to the group, the average of the {n + 1} students is {new}. Find the new student's marks."},
        distractor={"en": "The test was held in Room 204 on 5 September.",
                    "hi": "यह परीक्षा 5 सितंबर को कमरा नंबर 204 में हुई थी।",
                    "hinglish": "Ye test 5 September ko Room number 204 mein hua tha."})


TEMPLATES = [t_discount, t_round_trip, t_linear, t_simple_interest, t_work_time, t_average]
