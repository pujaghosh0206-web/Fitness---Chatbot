import streamlit as st
import google.genai as genai
from google.genai import types

# =========================
# Setup Gemini Client
# =========================
API_KEY = "AIzaSyCvGyvTvMENIT2Gl5E3cE2wsM36al-R7E4"  
client = genai.Client(api_key=API_KEY)

# =========================
# Helper Function for BMR/TDEE
# =========================
def compute_bmr_tdee(weight, height, age, gender, activity):
    if gender.lower().startswith("m"):
        bmr = 10 * weight + 6.25 * height - 5 * age + 5
    else:
        bmr = 10 * weight + 6.25 * height - 5 * age - 161

    activity_factors = {
        "Sedentary": 1.2,
        "Lightly active": 1.375,
        "Moderately active": 1.55,
        "Very active": 1.725,
        "Extra active": 1.9,
    }
    tdee = int(bmr * activity_factors.get(activity, 1.2))
    return int(bmr), tdee

# =========================
# Streamlit UI
# =========================
st.title("🤖 AI Health & Fitness Chatbot")

age = st.number_input("Age", min_value=12, max_value=100, value=23)
gender = st.selectbox("Gender", ["female", "male"], index=0)
weight = st.number_input("Weight (kg)", min_value=30.0, max_value=200.0, value=51.0)
height = st.number_input("Height (cm)", min_value=120.0, max_value=220.0, value=157.0)
activity = st.selectbox("Activity", ["Sedentary","Lightly active","Moderately active","Very active","Extra active"])
goal = st.selectbox("Goal", ["Lose weight","Maintain weight","Gain weight"])

bmr, tdee = compute_bmr_tdee(weight, height, age, gender, activity)
st.write(f"BMR: {bmr} kcal/day")
st.write(f"TDEE: {tdee} kcal/day")

# =========================
# Plan Generator
# =========================
if st.button("Generate AI Plan"):
    plan_prompt = f"""
    Profile:
    Age: {age}, Gender: {gender}, Weight: {weight}kg, Height: {height}cm,
    Activity: {activity}, Goal: {goal}.
    Local estimates: BMR={bmr}, TDEE={tdee}.

    Task:
    Create a beginner-friendly 7-day plan including:
    - Daily calorie target
    - Meal suggestions (3 meals + 1 snack per day)
    - Simple yoga poses
    - Basic workouts (home-friendly, no equipment)
    Keep it short, easy, and safe. Do not give medical advice.
    """

    try:
        response = client.models.generate_content(
            model="gemini-2.0-flash-001",
            contents=plan_prompt,
            config=types.GenerateContentConfig(max_output_tokens=800),
        )
        st.session_state["plan"] = response.text
        st.success("✅ Here’s your personalized plan:")
        st.write(response.text)
    except Exception as e:
        st.error(f"API error: {e}")

# =========================
# Chat with AI
# =========================
st.subheader("💬 Ask AI About Your Plan")

if "chat_history" not in st.session_state:
    st.session_state["chat_history"] = []

user_input = st.text_input("Type your question (e.g., Replace chicken with eggs)")
if st.button("Send"):
    if user_input.strip():
        try:
            chat_prompt = f"""
            User profile: Age {age}, Gender {gender}, Weight {weight}kg, Height {height}cm,
            Goal: {goal}, Activity: {activity}.
            
            Previous Plan:
            {st.session_state.get("plan", "No plan generated yet.")}
            
            User Question: {user_input}
            """

            response = client.models.generate_content(
                model="gemini-2.0-flash-001",
                contents=chat_prompt,
                config=types.GenerateContentConfig(max_output_tokens=500),
            )

            ai_reply = response.text
            st.session_state["chat_history"].append(("You", user_input))
            st.session_state["chat_history"].append(("AI", ai_reply))

        except Exception as e:
            st.error(f"Chat API error: {e}")

# =========================
# Display Chat History
# =========================
for role, message in st.session_state["chat_history"]:
    if role == "You":
        st.markdown(f"🧑 You: {message}")
    else:
        st.markdown(f"🤖 AI: {message}")