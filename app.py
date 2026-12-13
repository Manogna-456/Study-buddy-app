import streamlit as st
import random, time
from google import genai
from google.genai import types

st.set_page_config(page_title="Study Buddy AI", page_icon="🎓", layout="centered")
st.markdown("""<style>
#MainMenu,header,footer,.stDeployButton,div[data-testid='stToolbar']{display:none!important;}
.block-container{padding-top:1rem;padding-bottom:2rem;}
div[data-testid="stTabs"] [role="tablist"]{overflow-x:auto!important;white-space:nowrap!important;scrollbar-width:none;}
div[data-testid="stTabs"] button{font-size:1rem!important;padding:0.6rem 1rem!important;}
</style>""", unsafe_allow_html=True)

def ask_ai(prompt, sys):
    key = st.secrets.get("GEMINI_API_KEY", "")
    if not key: return "⚠️ Add GEMINI_API_KEY in Secrets."
    try:
        res = genai.Client(api_key=key).models.generate_content(
            model="gemini-3.5-flash-lite", contents=prompt,
            config=types.GenerateContentConfig(system_instruction=sys, temperature=0.7)
        )
        return res.text
    except Exception as e:
        return f"⚠️ Error: {e}"

st.session_state.setdefault("chill", False)
st.session_state.setdefault("msgs", [{"role": "assistant", "content": "Hey buddy! 👋 Nenu nee Study Friend. Type in English, Telugu, Tenglish, or Hindi!"}])

st.title("🎓 Study Buddy AI")
if st.session_state.chill: st.warning("🎮 **CHILL MODE ACTIVE — Slide tabs right & tap Games!**")

t_chat, t_doubt, t_time, t_sgpa, t_att, t_pomo, t_game = st.tabs([
    "💬 Chat", "🧠 Doubts", "📅 Timetable", "📊 SGPA", "📋 Attendance", "⏱️ Pomodoro", "🕹️ Games"
])

with t_chat:
    for m in st.session_state.msgs:
        with st.chat_message(m["role"]): st.markdown(m["content"])
    if p := st.chat_input("Type in Telugu, Tenglish, English, or Hindi..."):
        st.session_state.msgs.append({"role": "user", "content": p})
        with st.chat_message("user"): st.markdown(p)
        with st.chat_message("assistant"):
            ans = ask_ai(p, "You are a funny, supportive B.Tech best friend. Reply in the EXACT same language/script the user uses (Tenglish, Telugu, English, Hindi). If stressed, crack a joke and suggest tapping the Chill Mode button at the bottom.")
            st.markdown(ans)
            st.session_state.msgs.append({"role": "assistant", "content": ans})

with t_doubt:
    br = st.selectbox("Branch:", ["ECE", "CSE/IT", "EEE", "Mech", "Civil", "1st Year"])
    sub = st.text_input("Subject:", placeholder="e.g., Signals & Systems, EDC, Python")
    dbt = st.text_area("Your Doubt / Topic:", height=120)
    lng = st.radio("Language:", ["Simple English", "Tenglish"], horizontal=True)
    if st.button("Solve Doubt ✨", type="primary", use_container_width=True) and dbt.strip():
        with st.spinner("Solving..."):
            st.markdown(ask_ai(f"Branch:{br}, Sub:{sub}, Doubt:{dbt}", f"Explain simply in {lng} with: 1) Intuition, 2) Formula/Steps, 3) Exam tip."))

with t_time:
    inst = st.text_area("Your exact instructions for today:", height=120, placeholder="e.g., Clg ends at 4 PM, finish Digital lab record, study 2 units of Network Theory, sleep by 11 PM.")
    if st.button("Build Timetable 🗓️", type="primary", use_container_width=True) and inst.strip():
        with st.spinner("Planning..."):
            st.markdown(ask_ai(inst, "Create a realistic hour-by-hour study schedule strictly obeying the user's timings, tasks, and breaks."))

with t_sgpa:
    gmap = {"S (10)":10, "A (9)":9, "B (8)":8, "C (7)":7, "D (6)":6, "E (5)":5, "F (0)":0}
    n = st.number_input("Subjects:", 1, 12, 6)
    tc, tp = 0.0, 0.0
    for i in range(int(n)):
        ca, cb = st.columns(2)
        cr = ca.number_input(f"Sub {i+1} Credits", 1.0, 5.0, 3.0, 0.5, key=f"c{i}")
        gr = cb.selectbox(f"Sub {i+1} Grade", list(gmap.keys()), key=f"g{i}")
        tc += cr; tp += cr * gmap[gr]
    if st.button("Calculate SGPA", type="primary", use_container_width=True): st.success(f"🎉 SGPA: **{tp/tc:.2f} / 10.00**")
    st.divider()
    pc, ps, cs = st.number_input("Prev CGPA", 0.0, 10.0, 7.8, 0.01), st.number_input("Completed Sems", 1, 7, 3), st.number_input("Current SGPA", 0.0, 10.0, 8.2, 0.01)
    if st.button("Calculate CGPA", use_container_width=True): st.info(f"📈 Overall CGPA: **{((pc*ps)+cs)/(ps+1):.2f}**")
# --- PART 2 ---
with t_att:
    tot = st.number_input("Total Classes Held:", 1, 1000, 100)
    att = st.number_input("Classes Attended:", 0, int(tot), 78)
    tgt = st.slider("Target %:", 65, 85, 75)
    if st.button("Check Status", type="primary", use_container_width=True):
        pct = (att/tot)*100
        st.metric("Current Attendance", f"{pct:.2f}%")
        if pct >= tgt: st.success(f"😎 Safe! You can bunk **{int((att-(tgt/100)*tot)/(tgt/100))}** classes.")
        else: st.error(f"⚠️ Shortage! Attend next **{int(((tgt/100)*tot-att)/(1-(tgt/100)))+1}** classes continuously.")

with t_pomo:
    mins = st.radio("Session:", [25, 45, 5], format_func=lambda x: f"{x}m ({'Break' if x==5 else 'Focus'})", horizontal=True)
    if st.button("▶️ Start Timer", type="primary", use_container_width=True): st.session_state.pomo = time.time() + mins*60
    if "pomo" in st.session_state:
        rem = int(st.session_state.pomo - time.time())
        if rem > 0:
            m, s = divmod(rem, 60)
            st.metric("⏳ Time Left", f"{m:02d}:{s:02d}")
            if st.button("🔄 Refresh Clock", use_container_width=True): st.rerun()
        else:
            st.balloons(); st.success("🎉 Session Complete!")

with t_game:
    gp = st.selectbox("Pick Game:", ["🟩 60s Wordle", "🪢 60s Hangman", "🎬 45s Emoji Quiz", "⚡ 30s Speed Math", "🧠 45s Tech Trivia"])
    if "Wordle" in gp:
        if st.button("▶️ Start 60s Wordle", use_container_width=True):
            st.session_state.update(wd_on=True, wd_t=time.time(), wd_w=random.choice(["BRAIN","LOGIC","SMART","FOCUS","POWER","CLOCK","LIGHT","CODER"]), wd_h=[]); st.rerun()
        if st.session_state.get("wd_on"):
            rem = max(0, int(60-(time.time()-st.session_state.wd_t)))
            if rem == 0: st.session_state.wd_on = False; st.error(f"⏰ Time's Up! Word: **{st.session_state.wd_w}**")
            else:
                st.metric("⏳ Time", f"{rem}s", f"Tries: {len(st.session_state.wd_h)}/6")
                for h in st.session_state.wd_h: st.markdown(h)
                g = st.text_input("5-letter word:", max_chars=5, key="w_in").upper().strip()
                if st.button("Guess", use_container_width=True) and len(g)==5 and g.isalpha():
                    t = st.session_state.wd_w
                    st.session_state.wd_h.append(" ".join([f"🟩`{g[i]}`" if g[i]==t[i] else f"🟨`{g[i]}`" if g[i] in t else f"⬛`{g[i]}`" for i in range(5)]))
                    if g == t: st.session_state.wd_on = False; st.balloons(); st.success(f"🎉 Won! Word: **{t}**")
                    elif len(st.session_state.wd_h) >= 6: st.session_state.wd_on = False; st.error(f"Word was **{t}**")
                    else: st.rerun()
    elif "Hangman" in gp:
        if st.button("▶️ Start 60s Hangman", use_container_width=True):
            st.session_state.update(hm_on=True, hm_t=time.time(), hm_w=random.choice(["PYTHON","ARDUINO","CIRCUIT","COLLEGE","HOSTEL","VOLTAGE"]), hm_g=set(), hm_l=6); st.rerun()
        if st.session_state.get("hm_on"):
            rem, w = max(0, int(60-(time.time()-st.session_state.hm_t))), st.session_state.hm_w
            disp = " ".join([c if c in st.session_state.hm_g else "_" for c in w])
            if rem == 0 or st.session_state.hm_l <= 0: st.session_state.hm_on = False; st.error(f"💀 Over! Word: **{w}**")
            elif "_" not in disp: st.session_state.hm_on = False; st.balloons(); st.success(f"🏆 Saved! **{w}**")
            else:
                st.metric("⏳ Time", f"{rem}s", f"❤️ {st.session_state.hm_l}"); st.markdown(f"## `{disp}`")
                lt = st.text_input("1 letter:", max_chars=1, key="h_in").upper().strip()
                if st.button("Check", use_container_width=True) and lt.isalpha() and lt not in st.session_state.hm_g:
                    st.session_state.hm_g.add(lt)
                    if lt not in w: st.session_state.hm_l -= 1
                    st.rerun()
    elif "Emoji" in gp:
        puz = [("🕷️🧑🏠","SPIDERMAN","Hero"),("🦁👑","LION KING","Disney"),("🐍💻","PYTHON","Code"),("🍎📱","IPHONE","Phone"),("⚡🧙‍♂️👓","HARRY POTTER","Wizard")]
        if st.button("▶️ Start 45s Emoji Quiz", use_container_width=True):
            st.session_state.update(em_on=True, em_t=time.time(), em_s=0, em_c=random.choice(puz)); st.rerun()
        if st.session_state.get("em_on"):
            rem = max(0, int(45-(time.time()-st.session_state.em_t)))
            if rem == 0: st.session_state.em_on = False; st.error(f"⏰ Time's Up! Score: **{st.session_state.em_s}**")
            else:
                em, ans, hnt = st.session_state.em_c
                st.metric("⏳ Time", f"{rem}s", f"Score: {st.session_state.em_s}"); st.markdown(f"# {em}"); st.caption(f"Hint: {hnt}")
                ua = st.text_input("Answer:", key="e_in").upper().strip()
                if st.button("Submit", use_container_width=True) and ua == ans:
                    st.session_state.em_s += 10; st.session_state.em_c = random.choice(puz); st.rerun()
    elif "Math" in gp:
        if st.button("▶️ Start 30s Speed Math", use_container_width=True):
            st.session_state.update(sm_on=True, sm_t=time.time(), sm_s=0, sm_a=random.randint(12,49), sm_b=random.randint(7,29)); st.rerun()
        if st.session_state.get("sm_on"):
            rem = max(0, int(30-(time.time()-st.session_state.sm_t)))
            if rem == 0: st.session_state.sm_on = False; st.error(f"⏰ Time's Up! Score: **{st.session_state.sm_s}**")
            else:
                st.metric("⏳ Time", f"{rem}s", f"Score: {st.session_state.sm_s}")
                ans = st.number_input(f"{st.session_state.sm_a} + {st.session_state.sm_b} = ?", step=1, key="sm_in")
                if st.button("Check", use_container_width=True):
                    if ans == st.session_state.sm_a + st.session_state.sm_b: st.session_state.sm_s += 10
                    st.session_state.update(sm_a=random.randint(12,49), sm_b=random.randint(7,29)); st.rerun()
    elif "Trivia" in gp:
        qs = [("2**3 in Python?",["6","8","9"],"8"),("1 only if both inputs 1?",["OR","AND","XOR"],"AND"),("Unit of Resistance?",["Volt","Ampere","Ohm"],"Ohm")]
        if st.button("▶️ Start 45s Trivia", use_container_width=True):
            st.session_state.update(tr_on=True, tr_t=time.time(), tr_i=0, tr_s=0); st.rerun()
        if st.session_state.get("tr_on"):
            rem = max(0, int(45-(time.time()-st.session_state.tr_t)))
            if rem == 0 or st.session_state.tr_i >= len(qs): st.session_state.tr_on = False; st.success(f"🏁 Score: **{st.session_state.tr_s}/{len(qs)*10}**")
            else:
                qt, opts, cor = qs[st.session_state.tr_i]
                st.metric("⏳ Time", f"{rem}s", f"Score: {st.session_state.tr_s}"); st.write(f"**Q{st.session_state.tr_i+1}:** {qt}")
                ch = st.radio("Pick:", opts, key=f"tr_{st.session_state.tr_i}")
                if st.button("Next", use_container_width=True):
                    if ch == cor: st.session_state.tr_s += 10
                    st.session_state.tr_i += 1; st.rerun()

st.divider()
if st.button("📚 Back to Study Mode" if st.session_state.chill else "😫 Stressed? Switch to Chill Mode 🎮", use_container_width=True):
    st.session_state.chill = not st.session_state.chill
    st.rerun()
                    
