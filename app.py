import streamlit as st
import random
import time
from google import genai
from google.genai import types

st.set_page_config(page_title="Study Buddy AI", page_icon="🎓", layout="centered")

def ask_gemini(prompt, sys_inst):
    api_key = st.secrets.get("GEMINI_API_KEY", "")
    if not api_key:
        return "⚠️ Add GEMINI_API_KEY in Streamlit Secrets to activate AI."
    try:
        client = genai.Client(api_key=api_key)
        res = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config=types.GenerateContentConfig(system_instruction=sys_inst, temperature=0.7)
        )
        return res.text
    except Exception as e:
        return f"⚠️ Error: {e}"

if "chill" not in st.session_state:
    st.session_state.chill = False
if "msgs" not in st.session_state:
    st.session_state.msgs = [{"role": "assistant", "content": "Hey buddy! 👋 Nenu nee Study Friend. Type in English, Telugu, Tenglish, or Hindi! Stressed? Hit the button above for timed games! 😄"}]

st.title("🎓 Study Buddy AI")
st.caption("Doubt Solver • AI Timetable • SGPA • Multilingual Chat • Timed Games")

c1, c2 = st.columns([2, 1])
with c1:
    if st.session_state.chill:
        st.warning("🎮 **CHILL MODE ON!**")
    else:
        st.info("📚 **STUDY MODE ON!**")
with c2:
    if st.button("😫 Stressed? Switch", use_container_width=True):
        st.session_state.chill = not st.session_state.chill
        st.rerun()

st.divider()

if st.session_state.chill:
    t_game, t_chat, t_doubt, t_time, t_sgpa = st.tabs(["🕹️ Games", "💬 Chat", "🧠 Doubts", "📅 Timetable", "📊 SGPA"])
else:
    t_chat, t_doubt, t_time, t_sgpa, t_game = st.tabs(["💬 Chat", "🧠 Doubts", "📅 Timetable", "📊 SGPA", "🕹️ Games"])

with t_chat:
    for m in st.session_state.msgs:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])
    if prompt := st.chat_input("Type in any language..."):
        st.session_state.msgs.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        with st.chat_message("assistant"):
            sys = "You are a funny, supportive B.Tech best friend. Reply in the EXACT same language/script the user uses (Tenglish, Telugu, English, Hindi). If stressed/tired, crack a college joke and suggest clicking 'Stressed? Switch' for timed games."
            ans = ask_gemini(prompt, sys)
            st.markdown(ans)
            st.session_state.msgs.append({"role": "assistant", "content": ans})

with t_doubt:
    br = st.selectbox("Branch:", ["ECE", "CSE/IT", "EEE", "Mech", "Civil", "1st Year"])
    sub = st.text_input("Subject:", placeholder="e.g., Signals & Systems, EDC, Python")
    dbt = st.text_area("Your Doubt / Topic:")
    lng = st.radio("Language:", ["Simple English", "Tenglish"], horizontal=True)
    if st.button("Solve Doubt ✨", type="primary") and dbt.strip():
        with st.spinner("Solving..."):
            sys = f"You are a friendly engineering tutor. Explain simply in {lng} with: 1) Intuition, 2) Formula/Steps, 3) Exam tip."
            st.markdown(ask_gemini(f"Branch: {br}, Subject: {sub}, Doubt: {dbt}", sys))

with t_time:
    inst = st.text_area("Your exact instructions for today:", placeholder="e.g., Clg ends at 4 PM, finish Digital lab record, study 2 units of Network Theory, sleep by 11 PM.")
    if st.button("Build Timetable 🗓️", type="primary") and inst.strip():
        with st.spinner("Planning..."):
            sys = "Create an hour-by-hour study schedule strictly obeying the user's instructions, timings, and breaks."
            st.markdown(ask_gemini(inst, sys))

with t_sgpa:
    gmap = {"S (10)": 10, "A (9)": 9, "B (8)": 8, "C (7)": 7, "D (6)": 6, "E (5)": 5, "F (0)": 0}
    n = st.number_input("Subjects:", 1, 12, 6)
    tc, tp = 0.0, 0.0
    for i in range(int(n)):
        col_a, col_b = st.columns(2)
        cr = col_a.number_input(f"Sub {i+1} Credits", 1.0, 5.0, 3.0, 0.5, key=f"c{i}")
        gr = col_b.selectbox(f"Sub {i+1} Grade", list(gmap.keys()), key=f"g{i}")
        tc += cr
        tp += cr * gmap[gr]
    if st.button("Calculate SGPA", type="primary"):
        st.success(f"🎉 SGPA: **{tp/tc:.2f} / 10.00**")
    st.divider()
    pc = st.number_input("Previous CGPA", 0.0, 10.0, 7.80, 0.01)
    ps = st.number_input("Completed Sems", 1, 7, 3)
    cs = st.number_input("Current SGPA", 0.0, 10.0, 8.20, 0.01)
    if st.button("Calculate CGPA"):
        st.info(f"📈 Overall CGPA: **{((pc * ps) + cs) / (ps + 1):.2f}**")

with t_game:
    gp = st.selectbox("Choose Timed Game:", ["🟩 60s Wordle", "🪢 60s Hangman", "🎬 45s Emoji Quiz"])
    if "Wordle" in gp:
        words = ["BRAIN", "LOGIC", "SMART", "FOCUS", "POWER", "CLOCK", "LIGHT", "DREAM", "STACK", "CODER"]
        if st.button("▶️ Start 60s Wordle"):
            st.session_state.update(wd_on=True, wd_t=time.time(), wd_w=random.choice(words), wd_h=[])
            st.rerun()
        if st.session_state.get("wd_on"):
            rem = max(0, int(60 - (time.time() - st.session_state.wd_t)))
            if rem == 0:
                st.session_state.wd_on = False
                st.error(f"⏰ Time's Up! Word: **{st.session_state.wd_w}**")
            else:
                st.metric("⏳ Time", f"{rem}s", f"Tries: {len(st.session_state.wd_h)}/6")
                for h in st.session_state.wd_h:
                    st.markdown(h)
                g = st.text_input("5-letter word:", max_chars=5, key="w_in").upper().strip()
                if st.button("Guess") and len(g) == 5 and g.isalpha():
                    t = st.session_state.wd_w
                    res = " ".join([f"🟩`{g[i]}`" if g[i]==t[i] else f"🟨`{g[i]}`" if g[i] in t else f"⬛`{g[i]}`" for i in range(5)])
                    st.session_state.wd_h.append(res)
                    if g == t:
                        st.session_state.wd_on = False
                        st.balloons()
                        st.success(f"🎉 Won! Word: **{t}** ({rem}s left)")
                    elif len(st.session_state.wd_h) >= 6:
                        st.session_state.wd_on = False
                        st.error(f"Out of tries! Word: **{t}**")
                    else:
                        st.rerun()

    elif "Hangman" in gp:
        hwords = ["PYTHON", "ARDUINO", "CIRCUIT", "COLLEGE", "HOSTEL", "VOLTAGE", "NETWORK"]
        if st.button("▶️ Start 60s Hangman"):
            st.session_state.update(hm_on=True, hm_t=time.time(), hm_w=random.choice(hwords), hm_g=set(), hm_l=6)
            st.rerun()
        if st.session_state.get("hm_on"):
            rem = max(0, int(60 - (time.time() - st.session_state.hm_t)))
            w = st.session_state.hm_w
            disp = " ".join([c if c in st.session_state.hm_g else "_" for c in w])
            if rem == 0 or st.session_state.hm_l <= 0:
                st.session_state.hm_on = False
                st.error(f"💀 Game Over! Word: **{w}**")
            elif "_" not in disp:
                st.session_state.hm_on = False
                st.balloons()
                st.success(f"🏆 Saved! Word: **{w}** ({rem}s left)")
            else:
                st.metric("⏳ Time", f"{rem}s", f"❤️ Lives: {st.session_state.hm_l}")
                st.markdown(f"## `{disp}`")
                lt = st.text_input("1 letter:", max_chars=1, key="h_in").upper().strip()
                if st.button("Check") and lt.isalpha() and lt not in st.session_state.hm_g:
                    st.session_state.hm_g.add(lt)
                    if lt not in w:
                        st.session_state.hm_l -= 1
                    st.rerun()

    elif "Emoji" in gp:
        puz = [("🕷️🧑🏠", "SPIDERMAN", "Hero movie"), ("🦁👑", "LION KING", "Disney"), ("🐍💻", "PYTHON", "Coding"), ("🍎📱", "IPHONE", "Phone"), ("🚢❄️💔", "TITANIC", "Ship movie"), ("⚡🧙‍♂️👓", "HARRY POTTER", "Wizard")]
        if st.button("▶️ Start 45s Emoji Quiz"):
            st.session_state.update(em_on=True, em_t=time.time(), em_s=0, em_c=random.choice(puz))
            st.rerun()
        if st.session_state.get("em_on"):
            rem = max(0, int(45 - (time.time() - st.session_state.em_t)))
            if rem == 0:
                st.session_state.em_on = False
                st.error(f"⏰ Time's Up! Score: **{st.session_state.em_s}**")
            else:
                em, ans, hnt = st.session_state.em_c
                st.metric("⏳ Time", f"{rem}s", f"Score: {st.session_state.em_s}")
                st.markdown(f"# {em}")
                st.caption(f"Hint: {hnt}")
                ua = st.text_input("Answer:", key="e_in").upper().strip()
                if st.button("Submit") and ua == ans:
                    st.session_state.em_s += 10
                    st.session_state.em_c = random.choice(puz)
                    st.rerun()
            
