import random
import sympy as sp

FORMAT = {
    "en": "End your reply with a final line in this format: Answer: <value>",
    "hi": "अपने उत्तर की अंतिम पंक्ति इस रूप में लिखें: Answer: <मान>",
    "hinglish": "Apne reply ki last line is format mein likhiye: Answer: <value>",
}


def t_discount(seed):
    r = random.Random(seed)
    price = r.choice([800, 1200, 2000, 2400])
    d1, d2 = r.choice([10, 20]), r.choice([5, 10, 25])
    ans = sp.Rational(price) * (1 - sp.Rational(d1, 100)) * (1 - sp.Rational(d2, 100))
    return {"template_id": "discount_chain",
            "params": {"price": price, "d1": d1, "d2": d2},
            "text": {
                "en": f"A shirt costs Rs {price}. A {d1}% discount is applied first, and then a further {d2}% discount is given on the new price. What is the final price (in Rs)?",
                "hi": f"एक शर्ट की कीमत Rs {price} है। पहले उस पर {d1}% की छूट दी जाती है, और फिर नई कीमत पर {d2}% की एक और छूट दी जाती है। शर्ट की अंतिम कीमत (Rs में) कितनी होगी?",
                "hinglish": f"Ek shirt ki price Rs {price} hai. Pehle us par {d1}% ka discount diya jaata hai, aur phir nayi price par {d2}% ka ek aur discount milta hai. Shirt ki final price (Rs mein) kitni hogi?"},
            "answer": ans}


def t_round_trip(seed):
    r = random.Random(seed)
    s1, s2 = r.choice([(40, 60), (60, 90), (30, 45), (20, 30), (50, 75)])
    ans = sp.Rational(2 * s1 * s2, s1 + s2)
    return {"template_id": "round_trip_speed",
            "params": {"s1": s1, "s2": s2},
            "text": {
                "en": f"Ravi drives from his home to a town at {s1} km/h and returns by the same road at {s2} km/h. What is his average speed for the whole round trip (in km/h)?",
                "hi": f"रवि अपने घर से एक कस्बे तक {s1} किमी/घंटा की चाल से जाता है और उसी रास्ते से {s2} किमी/घंटा की चाल से वापस आता है। पूरी यात्रा (जाना और लौटना) में उसकी औसत चाल कितनी है (किमी/घंटा में)?",
                "hinglish": f"Ravi apne ghar se ek kasbe tak {s1} km/h ki speed se jaata hai aur usi raste se {s2} km/h ki speed se wapas aata hai. Poori round trip mein uski average speed kitni hai (km/h mein)?"},
            "answer": ans}


def t_linear(seed):
    r = random.Random(seed)
    a, b, x0 = r.randint(2, 9), r.randint(3, 25), r.randint(3, 40)
    c = a * x0 + b
    x = sp.symbols("x")
    ans = sp.solve(sp.Eq(a * x + b, c), x)[0]
    return {"template_id": "two_step_linear",
            "params": {"a": a, "b": b, "c": c},
            "text": {
                "en": f"A number is multiplied by {a} and then {b} is added to the result. The final result is {c}. What is the number?",
                "hi": f"एक संख्या को {a} से गुणा किया जाता है और फिर परिणाम में {b} जोड़ा जाता है। अंतिम परिणाम {c} आता है। वह संख्या क्या है?",
                "hinglish": f"Ek number ko {a} se multiply kiya jaata hai aur phir result mein {b} add kiya jaata hai. Final result {c} aata hai. Woh number kya hai?"},
            "answer": ans}


TEMPLATES = [t_discount, t_round_trip, t_linear]
