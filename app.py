"""EduBloom: a Flask study website for the Ethiopian curriculum.

Run:   pip install flask
       ADMIN_PASSWORD=choose-a-password python app.py      (Windows: set ADMIN_PASSWORD=... first)
Open:  http://127.0.0.1:5000
Quizzes: save question lists as quizzes/<subject>-<grade>.json, e.g. quizzes/english-9.json
"""
import json, math, os
from flask import Flask, abort, jsonify, redirect, render_template_string, request, session

BASE = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret")
PASSWORD = os.environ.get("ADMIN_PASSWORD", "")
POSTS_FILE = os.path.join(BASE, "posts.json")

SUBJECTS = {
 "english": ("English", "#8a2f55", ["Present and past tenses;Reading for main ideas;Vocabulary in context;Writing paragraphs","Perfect tenses;Conditionals;Reading for detail;Writing letters","Passive voice;Reported speech;Relative clauses;Essay writing","Tense review;Linking words;Inference in reading;Argumentative writing"]),
 "math": ("Mathematics", "#1d5c96", ["Sets;The number system;Equations and inequalities;Trigonometry;Statistics and probability","Relations and functions;Polynomial functions;Exponential and logarithmic functions;Trigonometric functions;Circles;Solid figures","Rational expressions and functions;Matrices;Determinants;Vectors;Statistics and probability","Sequences and series;Limits and continuity;Differentiation;Applications of derivatives;Integration"]),
 "physics": ("Physics", "#4b3f94", ["Physical quantities and measurement;Motion in a straight line;Force, work and energy;Simple machines;Fluids","Vectors;Uniformly accelerated motion;Elasticity;Electrostatics and circuits;Waves and optics","Vectors;Two-dimensional motion;Dynamics;Heat and thermodynamics;Oscillations and waves","Thermodynamics;Fluid mechanics;Electromagnetism;Electronics;Modern physics"]),
 "chemistry": ("Chemistry", "#0f6b66", ["Chemistry and its importance;Measurements in chemistry;Structure of the atom;Periodic classification;Chemical bonding","Chemical reactions and stoichiometry;Solutions;Inorganic compounds;Energy changes;Metals and nonmetals","Atomic structure and periodic table;Chemical bonding;Physical states of matter;Chemical kinetics;Chemical equilibrium","Acid-base equilibria;Electrochemistry;Industrial chemistry;Polymers;Environmental chemistry"]),
 "biology": ("Biology", "#3d6b1f", ["Biology and technology;Characteristics and classification of organisms;Cells;Reproduction;Human health;Ecology","Biotechnology;Heredity;Human body systems;Food and nutrition;Ecological interactions","Biology and technology;Microorganisms;Biomolecules and cells;Enzymes;Energy transformation","Application of biology;Microorganisms;Genetics;Evolution;Human physiology;Climate and ecology"]),
 "sat": ("SAT Aptitude", "#7a4a0c", ["Synonyms and antonyms;Analogies;Sentence completion;Reading comprehension;Logical reasoning","Arithmetic and percentages;Ratios and proportion;Algebra;Geometry;Number patterns;Data interpretation"]),
}

def flag_svg():
    pts = []
    for k in range(10):
        r = 9 if k % 2 == 0 else 3.5
        a = math.radians(-90 + 36 * k)
        pts.append(f"{45 + r * math.cos(a):.2f},{22.5 + r * math.sin(a):.2f}")
    return ('<svg viewBox="0 0 90 45" class="flag" role="img" aria-label="Flag of Ethiopia">'
            '<rect width="90" height="15" fill="#078930"/><rect y="15" width="90" height="15" fill="#fcdd09"/>'
            '<rect y="30" width="90" height="15" fill="#da121a"/><circle cx="45" cy="22.5" r="12" fill="#0f47af"/>'
            f'<polygon points="{" ".join(pts)}" fill="#fcdd09"/></svg>')

def read_posts():
    try:
        with open(POSTS_FILE, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return []

PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>EduBloom</title>
<style>
body{margin:0;font:17px/1.55 system-ui,sans-serif;background:#f3f6f8;color:#14243b}
header{border-top:10px solid;border-image:linear-gradient(90deg,#078930 33%,#fcdd09 33% 66%,#da121a 66%) 1;background:#fff;padding:1rem}
main{max-width:50rem;margin:auto;padding:1rem}.flag{width:4.5rem;vertical-align:middle;margin-right:.6rem;border:1px solid #ccc}
h1{display:inline;font-size:2.2rem}nav{display:flex;gap:.4rem;overflow-x:auto;margin:1rem 0}
nav a{flex:none;padding:.5rem .9rem;border-radius:.4rem;color:#fff;text-decoration:none;font-weight:600;opacity:.75}
nav a.on{opacity:1;box-shadow:inset 0 -.3rem #fcdd09}.tabs a{display:inline-block;margin:.2rem;padding:.3rem .9rem;border:1px solid #bbb;border-radius:2rem;color:inherit;text-decoration:none;background:#fff}
.tabs a.on{background:#14243b;color:#fff}.box{background:#fff;border:1px solid #d5dee7;border-radius:.6rem;padding:1rem;margin:.8rem 0}
li{padding:.3rem 0}input,textarea,select,button{font:inherit;padding:.5rem;margin:.2rem 0}input,textarea{width:100%}
.opt{display:block;width:100%;text-align:left;background:#fff;border:1px solid #bbb;border-radius:.4rem}.ok{color:#17703f}.no{color:#a8321f}
</style></head><body>
<header>{{ flag|safe }}<h1>EduBloom</h1> <small>Ethiopian curriculum study site</small></header><main>
<nav>{% for k,(n,c,_) in subjects.items() %}<a href="/?s={{k}}" style="background:{{c}}" class="{{'on' if k==s}}">{{n}}</a>{% endfor %}
{% if admin %}<a href="/logout" style="background:#555">Log out</a>{% else %}<a href="/login" style="background:#555">Owner login</a>{% endif %}</nav>
<h2>{{ subjects[s][0] }}</h2>
<div class="tabs">{% for i in range(subjects[s][2]|length) %}<a href="/?s={{s}}&g={{i}}" class="{{'on' if i==g}}">{{ labels[i] }}</a>{% endfor %}</div>
<div class="box"><ul>{% for u in subjects[s][2][g].split(';') %}<li>{{u}}</li>{% endfor %}</ul></div>
<h3>Posts</h3>
{% if admin %}<form class="box" method="post" action="/post"><input type="hidden" name="s" value="{{s}}">
<input name="title" placeholder="Title" required><textarea name="text" rows="6" placeholder="Write your note" required></textarea><button>Post</button></form>{% endif %}
{% for p in posts %}<div class="box"><strong>{{p.title}}</strong><p style="white-space:pre-wrap">{{p.text}}</p>
{% if admin %}<form method="post" action="/delete"><input type="hidden" name="id" value="{{p.id}}"><button>Delete</button></form>{% endif %}</div>
{% else %}<p>No posts in this subject yet.</p>{% endfor %}
<h3>Quiz</h3><div id="quiz" class="box">Loading…</div></main>
<script>
const key={{ (s ~ '-' ~ (g+9))|tojson }};
fetch('/quiz/'+key).then(r=>r.ok?r.json():null).then(all=>{
 const box=document.getElementById('quiz');box.textContent='';
 if(!all){box.textContent='No quiz for this section yet.';return}
 const units=[...new Set(all.map(q=>q.unit||1))],sel=document.createElement('select'),sc=document.createElement('p'),list=document.createElement('div');
 units.forEach(u=>{const o=document.createElement('option');o.value=u;o.textContent='Unit '+u;sel.appendChild(o)});
 box.append(sel,sc,list);
 function draw(){list.textContent='';let right=0,tried=0;const set=all.filter(q=>(q.unit||1)==sel.value);sc.textContent=set.length+' questions';
  set.forEach((q,n)=>{const d=document.createElement('div');d.className='box';const h=document.createElement('strong');h.textContent=(n+1)+'. '+q.question;d.appendChild(h);
   const out=document.createElement('p');let done=false;
   [...q.options].sort(()=>Math.random()-.5).forEach(o=>{const b=document.createElement('button');b.className='opt';b.textContent=o;
    b.onclick=()=>{if(done)return;done=true;tried++;const ok=o===q.answer;if(ok)right++;out.textContent=ok?'Correct.':'Wrong. Answer: '+q.answer;out.className=ok?'ok':'no';sc.textContent='Score: '+right+' of '+tried+' ('+set.length+' questions)'};d.appendChild(b)});
   d.appendChild(out);list.appendChild(d)})}
 sel.onchange=draw;draw()});
</script></body></html>"""

@app.route("/")
def home():
    s = request.args.get("s", "english")
    if s not in SUBJECTS: abort(404)
    g = min(max(request.args.get("g", 0, type=int), 0), len(SUBJECTS[s][2]) - 1)
    labels = ["Verbal", "Quantitative"] if s == "sat" else [f"Grade {n}" for n in range(9, 13)]
    posts = [p for p in read_posts() if p["subject"] == s][::-1]
    return render_template_string(PAGE, subjects=SUBJECTS, s=s, g=g, labels=labels, posts=posts,
                                  admin=session.get("admin"), flag=flag_svg())

@app.route("/quiz/<key>")
def quiz(key):
    subject, _, grade = key.partition("-")
    if subject not in SUBJECTS or not grade.isdigit(): abort(404)
    path = os.path.join(BASE, "quizzes", f"{subject}-{int(grade)}.json")
    try:
        with open(path, encoding="utf-8") as f:
            return jsonify(json.load(f))
    except (OSError, ValueError):
        abort(404)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST" and PASSWORD and request.form.get("password") == PASSWORD:
        session["admin"] = True
        return redirect("/")
    note = "" if request.method == "GET" else "<p>Wrong password, or ADMIN_PASSWORD is not set.</p>"
    return f'<form method="post" style="max-width:20rem;margin:3rem auto;font:17px system-ui">{note}<input type="password" name="password" placeholder="Password" style="width:100%"><button>Log in</button></form>'

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.route("/post", methods=["POST"])
def post():
    if not session.get("admin"): abort(403)
    s = request.form.get("s", "")
    if s not in SUBJECTS: abort(400)
    posts = read_posts()
    posts.append({"id": max([p["id"] for p in posts], default=0) + 1, "subject": s,
                  "title": request.form["title"][:120], "text": request.form["text"][:20000]})
    with open(POSTS_FILE, "w", encoding="utf-8") as f:
        json.dump(posts, f, ensure_ascii=False)
    return redirect(f"/?s={s}")

@app.route("/delete", methods=["POST"])
def delete():
    if not session.get("admin"): abort(403)
    posts = [p for p in read_posts() if str(p["id"]) != request.form.get("id")]
    with open(POSTS_FILE, "w", encoding="utf-8") as f:
        json.dump(posts, f, ensure_ascii=False)
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=False)
