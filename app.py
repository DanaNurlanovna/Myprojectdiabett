"""
Қант диабетін диагностикалау қосымшасы
Diabetes Diagnostic Application

Орнату және іске қосу:
1. PyCharm-да "Open Folder" арқылы бұл папканы ашыңыз
2. Терминалда: pip install -r requirements.txt
3. Терминалда: streamlit run app.py
4. Браузерде http://localhost:8501 ашылады
"""

import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import seaborn as sns
import matplotlib.pyplot as plt
import time
import os
import json
import re
from urllib.parse import quote
from docx import Document
from model import DiabetesPredictor

# Бет конфигурациясы
st.set_page_config(
    page_title="Диабет диагностикасы - AI",
    page_icon="assets/app_icon.svg",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS стильдер
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    * {
        font-family: 'Inter', sans-serif;
    }
    
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        min-height: 100vh;
    }
    
    .stApp {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
    }
    
    .title-container {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 20px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 10px 40px rgba(0,0,0,0.1);
    }
    
    .title-text {
        font-size: 2.5rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
    }
    
    .subtitle-text {
        font-size: 1.1rem;
        opacity: 0.9;
    }
    
    .input-card {
        background: white;
        padding: 2rem;
        border-radius: 15px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.08);
        margin-bottom: 1.5rem;
    }
    
    .result-card {
        padding: 2rem;
        border-radius: 15px;
        color: white;
        text-align: center;
        margin-bottom: 1.5rem;
    }
    
    .result-low { background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%); }
    .result-medium { background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); }
    .result-high { background: linear-gradient(135deg, #fa709a 0%, #fee140 100%); }
    .result-very-high { background: linear-gradient(135deg, #ff0844 0%, #ffb199 100%); }
    
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        text-align: center;
        border-left: 4px solid #667eea;
    }
    
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        color: #667eea;
    }
    
    .metric-label {
        font-size: 0.9rem;
        color: #666;
        margin-top: 0.5rem;
    }
    
    .advice-card {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        margin-bottom: 1rem;
    }
    
    .advice-title {
        font-size: 1.2rem;
        font-weight: 600;
        color: #333;
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    .advice-item {
        padding: 0.8rem;
        background: #f8f9fa;
        border-radius: 8px;
        margin-bottom: 0.5rem;
        border-left: 3px solid #667eea;
    }
    
    .info-section {
        background: white;
        padding: 2rem;
        border-radius: 15px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.08);
        margin-top: 2rem;
    }
    
    .stButton>button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 1rem 3rem;
        border-radius: 50px;
        font-size: 1.1rem;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.3s ease;
        width: 100%;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.4);
    }
    
    .sidebar-content {
        padding: 1rem;
    }
    
    .feature-importance {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
    }
    
    .normal-range {
        font-size: 0.8rem;
        color: #888;
        margin-top: 0.2rem;
    }
    
    .stSlider>div>div>div {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }

    .app-icon {
        display: inline-block;
        background-repeat: no-repeat;
        background-position: center;
        background-size: contain;
        vertical-align: middle;
        margin-right: 0.5rem;
    }

    .login-card {
        background: white;
        padding: 2rem;
        border-radius: 16px;
        box-shadow: 0 8px 30px rgba(0,0,0,0.08);
    }

    .login-title {
        font-size: 1.5rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
        color: #333;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    .login-subtitle {
        font-size: 0.95rem;
        color: #666;
        margin-bottom: 1.5rem;
    }
</style>
""", unsafe_allow_html=True)

# Иконкалар (SVG data-uri)
ICON_SVGS = {
    "health": "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='#ffffff' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><path d='M12 21s-7-4.5-7-10a4 4 0 0 1 7-2 4 4 0 0 1 7 2c0 5.5-7 10-7 10z'/></svg>",
    "settings": "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='#667eea' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><circle cx='12' cy='12' r='3'/><path d='M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06A1.65 1.65 0 0 0 15 19.4a1.65 1.65 0 0 0-1 .6 1.65 1.65 0 0 0-.33 1.82V22a2 2 0 0 1-4 0v-.08a1.65 1.65 0 0 0-.33-1.82 1.65 1.65 0 0 0-1-.6 1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06A1.65 1.65 0 0 0 4.6 15a1.65 1.65 0 0 0-.6-1 1.65 1.65 0 0 0-1.82-.33H2a2 2 0 0 1 0-4h.08a1.65 1.65 0 0 0 1.82-.33 1.65 1.65 0 0 0 .6-1 1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 9 4.6a1.65 1.65 0 0 0 1-.6 1.65 1.65 0 0 0 .33-1.82V2a2 2 0 0 1 4 0v.08a1.65 1.65 0 0 0 .33 1.82 1.65 1.65 0 0 0 1 .6 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 .6 1 1.65 1.65 0 0 0 1.82.33H22a2 2 0 0 1 0 4h-.08a1.65 1.65 0 0 0-1.82.33 1.65 1.65 0 0 0-.6 1z'/></svg>",
    "info": "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='#667eea' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><circle cx='12' cy='12' r='10'/><line x1='12' y1='16' x2='12' y2='12'/><line x1='12' y1='8' x2='12.01' y2='8'/></svg>",
    "chart": "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='#667eea' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><line x1='12' y1='20' x2='12' y2='10'/><line x1='18' y1='20' x2='18' y2='4'/><line x1='6' y1='20' x2='6' y2='16'/></svg>",
    "form": "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='#667eea' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><rect x='3' y='4' width='18' height='16' rx='2'/><line x1='7' y1='8' x2='17' y2='8'/><line x1='7' y1='12' x2='17' y2='12'/><line x1='7' y1='16' x2='13' y2='16'/></svg>",
    "shield": "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='#667eea' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><path d='M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z'/></svg>",
    "check": "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='#11998e' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><polyline points='20 6 9 17 4 12'/></svg>",
    "alert": "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='#ff0844' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><path d='M10.3 3.2a2 2 0 0 1 3.4 0l7.1 12.2a2 2 0 0 1-1.7 3H4.9a2 2 0 0 1-1.7-3z'/><line x1='12' y1='9' x2='12' y2='13'/><line x1='12' y1='17' x2='12.01' y2='17'/></svg>"
}

def icon(name: str, size: int = 20) -> str:
    svg = ICON_SVGS.get(name, ICON_SVGS["info"])
    return f"<span class='app-icon' style=\"width:{size}px;height:{size}px;background-image:url('data:image/svg+xml;utf8,{quote(svg)}')\"></span>"


EMBEDDED_CORR_DATA = [
    {
        "pair": "2021 - 2022",
        "2021": 1.000,
        "2022": 0.442,
        "2023": 0.164,
        "2024": 0.248,
    },
    {
        "pair": "2022 - 2023",
        "2021": 0.442,
        "2022": 1.000,
        "2023": 0.709,
        "2024": 0.662,
    },
    {
        "pair": "2023 - 2024",
        "2021": 0.164,
        "2022": 0.709,
        "2023": 1.000,
        "2024": 0.792,
    },
]

TARGET_COLUMNS = [
    "Diabetes_total_2021",
    "Diabetes_total_2022",
    "Diabetes_total_2023",
    "Diabetes_total_2024",
    "Diabetes_women_2021",
    "Diabetes_women_2022",
    "Diabetes_women_2023",
    "Diabetes_women_2024",
    "Obesity_total_2021",
    "Obesity_total_2022",
    "Obesity_total_2023",
    "Obesity_total_2024",
]

ALIASES = {
    "Diabetes_total_2021": [
        "diabetes_total_2021", "diabetes total 2021", "қант диабеті жалпы 2021",

    ],
    "Diabetes_total_2022": [
        "diabetes_total_2022", "diabetes total 2022", "қант диабеті жалпы 2022",

    ],
    "Diabetes_total_2023": [
        "diabetes_total_2023", "diabetes total 2023", "қант диабеті жалпы 2023",

    ],
    "Diabetes_total_2024": [
        "diabetes_total_2024", "diabetes total 2024", "қант диабеті жалпы 2024",
    ]
}


def norm_text(text: str) -> str:
    text = str(text).strip().lower()
    text = text.replace("\xa0", " ")
    text = re.sub(r"[_/\\-]+", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text


def parse_numeric(series: pd.Series) -> pd.Series:
    cleaned = (
        series.astype(str)
        .str.replace("\xa0", "", regex=False)
        .str.replace(" ", "", regex=False)
        .str.replace(",", ".", regex=False)
        .str.replace(r"[^\d\.\-]", "", regex=True)
        .replace("", np.nan)
    )
    nums = pd.to_numeric(cleaned, errors="coerce")
    nums = nums.replace(0.0, np.nan)
    return nums


@st.cache_data(show_spinner=False)
def load_correlation_dataset():

    df = pd.DataFrame(EMBEDDED_CORR_DATA).set_index("pair")
    return df, df


def plot_corr_heatmap(corr_df: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(12, 8))
    sns.heatmap(
        corr_df,
        annot=True,
        fmt=".2f",
        cmap="coolwarm",
        ax=ax,
        vmin=-1,
        vmax=1,
        linewidths=0.5
    )
    ax.set_title("2021-2024 Қазақстандағы қант диабетінің корреляциялық матрицасы")
    plt.tight_layout()
    return fig

USERS_FILE = os.path.join(os.path.dirname(__file__), "users.json")

def load_users() -> dict:
    users = {}
    if os.path.exists(USERS_FILE):
        try:
            with open(USERS_FILE, "r", encoding="utf-8") as f:
                users.update(json.load(f))
        except Exception:
            pass
    try:
        if "auth" in st.secrets and "users" in st.secrets["auth"]:
            users.update(dict(st.secrets["auth"]["users"]))
    except Exception:
        pass
    raw = os.getenv("APP_USERS", "").strip()
    if raw:
        for pair in raw.split(","):
            if ":" in pair:
                username, password = pair.split(":", 1)
                users[username.strip()] = password.strip()
    return users or {"admin": "admin123"}

def save_users(users: dict) -> bool:
    try:
        with open(USERS_FILE, "w", encoding="utf-8") as f:
            json.dump(users, f, ensure_ascii=False, indent=2)
        return True
    except Exception:
        return False

def ensure_authenticated():
    if st.session_state.get("authenticated"):
        return

    users = load_users()
    left, center, right = st.columns([1, 1.2, 1])
    with center:
        st.markdown("<div class='login-card'>", unsafe_allow_html=True)
        st.markdown(
            f"<div class='login-title'>{icon('shield', 22)} Кіру</div>"
            "<div class='login-subtitle'>Қосымшаға қол жеткізу үшін логин енгізіңіз</div>",
            unsafe_allow_html=True
        )
        username = st.text_input("Пайдаланушы аты", key="login_user")
        password = st.text_input("Құпия сөз", type="password", key="login_pass")
        if st.button("Кіру", type="primary", key="login_btn"):
            if users.get(username) == password:
                st.session_state.authenticated = True
                st.session_state.login_error = None
                st.rerun()
            else:
                st.session_state.login_error = "Логин немесе құпиясөз қате."
        if st.session_state.get("login_error"):
            st.error(st.session_state.login_error)

        st.divider()
        if st.button("Аккаунт жасау", key="show_signup_btn"):
            st.session_state.show_signup = True

        if st.session_state.get("show_signup"):
            new_user = st.text_input("Жаңа логин", key="signup_user")
            new_pass = st.text_input("Құпия сөз", type="password", key="signup_pass")
            new_pass2 = st.text_input("Құпия сөзді қайталау", type="password", key="signup_pass2")
            if st.button("Тіркелу", key="signup_btn"):
                if not new_user or not new_pass:
                    st.error("Логин мен құпия сөзді толтырыңыз.")
                elif len(new_user) < 3:
                    st.error("Логин кемінде 3 таңба болуы керек.")
                elif len(new_pass) < 4:
                    st.error("Құпия сөз кемінде 4 таңба болуы керек.")
                elif new_pass != new_pass2:
                    st.error("Құпия сөздер сәйкес емес.")
                else:
                    users = load_users()
                    if new_user in users:
                        st.error("Бұл логин бар. Басқасын таңдаңыз.")
                    else:
                        users[new_user] = new_pass
                        if save_users(users):
                            st.success("Аккаунт құрылды. Енді кіре аласыз.")
                            st.session_state.login_user = new_user
                            st.session_state.login_pass = new_pass
                            st.session_state.show_signup = False
                        else:
                            st.error("Сақтау мүмкін болмады. APP_USERS немесе secrets.toml қолдана аласыз.")
            st.caption("Ескерту: бұл қарапайым демо сақтау. Қауіпсіздік үшін secrets.toml немесе APP_USERS қолданыңыз.")
        st.markdown("</div>", unsafe_allow_html=True)
    st.stop()

# Аутентификация
ensure_authenticated()

# Сессиялық күй
if 'predictor' not in st.session_state:
    st.session_state.predictor = DiabetesPredictor()
    with st.spinner('Модельдерді оқыту...'):
        st.session_state.predictor.train_models()
        
if 'prediction_made' not in st.session_state:
    st.session_state.prediction_made = False
    
if 'result' not in st.session_state:
    st.session_state.result = None

# Тақырып
st.markdown(f"""
<div class="title-container">
    <div class="title-text">{icon('health', 28)} Қант диабетін диагностикалау</div>
    <div class="subtitle-text">Жасанды интеллект негізіндегі медициналық талдау жүйесі</div>
</div>
""", unsafe_allow_html=True)

# Бүйірлік панель
with st.sidebar:
    st.markdown("<div class='sidebar-content'>", unsafe_allow_html=True)
    
    st.markdown(f"<h2>{icon('settings', 20)} Баптаулар</h2>", unsafe_allow_html=True)

    if st.button("Шығу"):
        st.session_state.authenticated = False
        st.session_state.login_user = ""
        st.session_state.login_pass = ""
        st.rerun()
    
    # Модель таңдау
    model_choice = st.selectbox(
        "Модельді таңдаңыз:",
        ['Random Forest', 'Gradient Boosting', 'Logistic Regression'],
        help="Әр модельдің өз ерекшеліктері бар"
    )
    
    # Модель ақпараты
    with st.expander("Модель туралы"):
        st.write(f"**{model_choice}**")
        if model_choice == 'Random Forest':
            st.write("- Көптеген шешім ағаштарынан тұрады")
            st.write("- Жоғары дәлділік")
            st.write("- Маңызды белгілерді анықтайды")
        elif model_choice == 'Gradient Boosting':
            st.write("- Тізбекті оңтайландыру")
            st.write("- Кешенді байланыстарды үйренеді")
            st.write("- Төмен қателік")
        else:
            st.write("- Логистикалық регрессия")
            st.write("- Интерпретациялау оңай")
            st.write("- Жылдам жұмыс істейді")
    
    # Нормалар
    with st.expander("Нормативті мәндер"):
        st.write("**Глюкоза:** 70-99 мг/дл")
        st.write("**Қан қысымы:** < 120 / < 80 мм ")
        st.write("**BMI:** 18.5-24.9 (норма)")
        st.write("**Инсулин:** 2-25 мкО/мл")
        st.write("**HbA1c:** < 5.7% (норма)")
    
    # Қолданушы нұсқаулығы
    with st.expander("Қалай қолдану керек"):
        st.write("1. Барлық өрістерді толтырыңыз")
        st.write("2. 'Талдау жасау' батырмасын басыңыз")
        st.write("3. Нәтижелерді қараңыз")
        st.write("4. Кеңестерді қолданыңыз")

    with st.expander("Аккаунт жасау жолы"):
        st.write("**1) Локалды әдепкі аккаунт**")
        st.write("- Логин: `admin`")
        st.write("- Құпиясөз: `admin123`")
        st.write("Мысал: `APP_USERS=dana:1234`")
        st.write("")
        st.code("""[auth]
user = { "dana" = "1234" }
""", language="toml")
    
    st.markdown("</div>", unsafe_allow_html=True)

# Негізгі контент - екі баған
left_col, right_col = st.columns([1, 1])

with left_col:
    st.markdown("<div class='input-card'>", unsafe_allow_html=True)
    st.markdown(f"<div class='advice-title'>{icon('form', 20)} Медициналық көрсеткіштер</div>", unsafe_allow_html=True)
    
    # Екі бағанға бөлу
    col1, col2 = st.columns(2)
    
    with col1:
        pregnancies = st.number_input(
            "Жүктіліктер саны",
            min_value=0, max_value=20, value=0,
            help="Бұрын болған жүктіліктер саны"
        )
        st.markdown("<p class='normal-range'>Норма: 0-10</p>", unsafe_allow_html=True)
        
        glucose = st.slider(
            "Глюкоза (мг/дл)",
            min_value=0, max_value=250, value=100,
            help="Қандағы глюкоза деңгейі"
        )
        st.markdown("<p class='normal-range'>Норма: 70-100 мг/дл</p>", unsafe_allow_html=True)
        
        blood_pressure = st.slider(
            "Қан қысымы (мм с.б.)",
            min_value=0, max_value=122, value=70,
            help="Диастолалық қан қысымы"
        )
        st.markdown("<p class='normal-range'>Норма: < 120 / < 80 мм с.б.</p>", unsafe_allow_html=True)
        
        skin_thickness = st.slider(
            "Тері қалыңдығы (мм)",
            min_value=0, max_value=99, value=20,
            help="Тері қалыңдығы"
        )
        st.markdown("<p class='normal-range'>Норма: 10-30 мм</p>", unsafe_allow_html=True)
    
    with col2:
        insulin = st.number_input(
            " Инсулин (мкО/мл)",
            min_value=0, max_value=846, value=80,
            help="Қандағы инсулин деңгейі"
        )
        st.markdown("<p class='normal-range'>Норма: 2-25 мкО/мл</p>", unsafe_allow_html=True)
        
        bmi = st.number_input(
            "BMI (дене массасы индексі)",
            min_value=0.0, max_value=67.0, value=25.0,
            help="Дене массасы индексі"
        )
        st.markdown("<p class='normal-range'>Норма: 18.5-24.9</p>", unsafe_allow_html=True)
        
        diabetes_pedigree = st.slider(
            " Диабет тұқымқуалау",
            min_value=0.05, max_value=2.5, value=0.5, step=0.01,
            help="Диабет бойынша тұқымқуалау функциясы"
        )
        st.markdown("<p class='normal-range'>Жоғары мәні = жоғары тұқымқуалау</p>", unsafe_allow_html=True)
        
        age = st.number_input(
            "Жас",
            min_value=18, max_value=90, value=30,
            help="Жас (жыл)"
        )
        st.markdown("<p class='normal-range'>Қауіп 45-тен кейін артады</p>", unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Талдау батырмасы
    if st.button("Талдау жасау", type="primary"):
        with st.spinner('Талдау жүргізілуде...'):
            # Жүктеу анимациясы
            progress_bar = st.progress(0)
            for i in range(100):
                time.sleep(0.01)
                progress_bar.progress(i + 1)
            
            # Деректерді жинау
            input_data = {
                'pregnancies': pregnancies,
                'glucose': glucose,
                'blood_pressure': blood_pressure,
                'skin_thickness': skin_thickness,
                'insulin': insulin,
                'bmi': bmi,
                'diabetes_pedigree': diabetes_pedigree,
                'age': age
            }
            
            # Болжам жасау
            result = st.session_state.predictor.predict(input_data, model_choice)
            result["input_data"] = input_data
            st.session_state.result = result
            st.session_state.prediction_made = True
            st.rerun()

with right_col:
    if st.session_state.prediction_made and st.session_state.result:
        result = st.session_state.result
        
        # Нәтиже картасы
        risk_class = {
            'Төмен тәуекел': 'result-low',
            'Орташа тәуекел': 'result-medium',
            'Жоғары тәуекел': 'result-high',
            'Өте жоғары тәуекел': 'result-very-high'
        }.get(result['risk_level'], 'result-low')
        
        st.markdown(f"""
        <div class="result-card {risk_class}">
            <h2>{result['risk_level']}</h2>
            <h1 style="font-size: 3rem; margin: 1rem 0;">{result['probability']:.1%}</h1>
            <p>Диабет ықтималдығы</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Графиктер
        col1, col2 = st.columns(2)
        
        with col1:
            # Дөңгелек диаграмма
            fig_pie = go.Figure(data=[go.Pie(
                labels=['Диабет жоқ', 'Диабет бар'],
                values=[result['no_diabetes_prob'], result['probability']],
                hole=0.6,
                marker_colors=['#11998e', '#ff0844'],
                textinfo='percent',
                textfont_size=14
            )])
            fig_pie.update_layout(
                title="Ықтималдық бөлінісі",
                showlegend=True,
                height=250,
                margin=dict(t=30, b=0, l=0, r=0)
            )
            st.plotly_chart(fig_pie, use_container_width=True)
        
        with col2:
            # Тәуекел шкаласы
            fig_gauge = go.Figure(go.Indicator(
                mode="gauge+number",
                value=result['probability'] * 100,
                domain={'x': [0, 1], 'y': [0, 1]},
                title={'text': "Тәуекел %"},
                gauge={
                    'axis': {'range': [0, 100]},
                    'bar': {'color': result['risk_color']},
                    'steps': [
                        {'range': [0, 30], 'color': '#d4edda'},
                        {'range': [30, 50], 'color': '#fff3cd'},
                        {'range': [50, 70], 'color': '#ffe0b2'},
                        {'range': [70, 100], 'color': '#f8d7da'}
                    ],
                    'threshold': {
                        'line': {'color': 'red', 'width': 4},
                        'thickness': 0.75,
                        'value': result['probability'] * 100
                    }
                }
            ))
            fig_gauge.update_layout(height=250, margin=dict(t=30, b=0, l=20, r=20))
            st.plotly_chart(fig_gauge, use_container_width=True)
        
        # Медициналық кеңестер
        st.markdown("<div class='advice-card'>", unsafe_allow_html=True)
        st.markdown(f"""
        <div class="advice-title">
            {icon('info', 20)} Медициналық кеңестер
        </div>
        <p style="margin-bottom: 1rem; color: #555;">{result['risk_description']}</p>
        """, unsafe_allow_html=True)
        
        for advice in result['medical_advice']:
            st.markdown(f"""
            <div class="advice-item">
                 {advice}
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("</div>", unsafe_allow_html=True)
        
    else:
        # Бастапқы күй
        st.markdown(f"""
        <div style="background: white; padding: 3rem; border-radius: 15px; text-align: center; color: #888;">
            <h2>{icon('chart', 24)} Талдау нәтижелері</h2>
            <p>Көрсеткіштерді енгізіп, "Талдау жасау" батырмасын басыңыз</p>
            <div style="font-size: 4rem; margin: 2rem 0;">{icon('form', 56)}</div>
        </div>
        """, unsafe_allow_html=True)

# Қосымша ақпарат
if st.session_state.prediction_made:
    st.markdown("<div class='info-section'>", unsafe_allow_html=True)
    
    tab1, tab2, tab3 = st.tabs([" Белгілер маңыздылығы", " Салыстырмалы талдау", "ℹ Ақпарат"])
    
    with tab1:
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # Белгілер маңыздылығы
            importance = st.session_state.predictor.get_feature_importance(model_choice)
            if importance:
                fig_imp = px.bar(
                    x=list(importance.values()),
                    y=list(importance.keys()),
                    orientation='h',
                    title="Модель бойынша белгілер маңыздылығы",
                    labels={'x': 'Маңыздылық', 'y': 'Белгі'},
                    color=list(importance.values()),
                    color_continuous_scale='Viridis'
                )
                fig_imp.update_layout(height=400)
                st.plotly_chart(fig_imp, use_container_width=True)
        
        with col2:
            st.subheader(" Негізгі факторлар")
            st.write("""
            Модельге ең көп әсер ететін факторлар:
            
            **1. Глюкоза деңгейі**
            - Қандағы қант деңгейі
            - HbA1c: 70-100 мг/дл
            
            **2. BMI (Дене массасы)**
            - Артық салмақ қауіпін арттырады
            - Норма: 18.5-24.9
            
            **3. Жас**
            - 45-тен кейін қауіп артады
            - Тұқымқуалау маңызды
            
            **4. Инсулин**
            - Қарсылық синдромы
            - Метаболизм көрсеткіші
            """)
    
    with tab2:
        col1, col2 = st.columns(2)
        
        with col1:
            # Қолданушы мәндерін көрсету
            user_values = {
                'Көрсеткіш': ['Глюкоза', 'Қан қысымы', 'BMI', 'Инсулин', 'Жас'],
                'Сіздің мәніңіз': [
                    st.session_state.result.get('input_data', {}).get('glucose', 100),
                    st.session_state.result.get('input_data', {}).get('blood_pressure', 70),
                    st.session_state.result.get('input_data', {}).get('bmi', 25),
                    st.session_state.result.get('input_data', {}).get('insulin', 80),
                    st.session_state.result.get('input_data', {}).get('age', 30)
                ],
                'Норма': [85, 75, 22, 15, 35],
                'Жоғары шек': [100, 80, 25, 25, 45]
            }
            
            fig_radar = go.Figure()
            
            fig_radar.add_trace(go.Scatterpolar(
                r=user_values['Сіздің мәніңіз'],
                theta=user_values['Көрсеткіш'],
                fill='toself',
                name='Сіздің мәніңіз'
            ))
            
            fig_radar.add_trace(go.Scatterpolar(
                r=user_values['Норма'],
                theta=user_values['Көрсеткіш'],
                fill='toself',
                name='Нормативті мән'
            ))
            
            fig_radar.update_layout(
                polar=dict(radialaxis=dict(visible=True, range=[0, 150])),
                showlegend=True,
                title="Сіздің көрсеткіштеріңіз vs Норма"
            )
            
            st.plotly_chart(fig_radar, use_container_width=True)
        
        with col2:
            st.subheader(" Талдау қорытындысы")
            
            # Модель сенімділігі
            st.metric(
                label="Модель дәлдігі",
                value=f"{st.session_state.result['model_confidence']:.1%}"
            )
            
            # Қауіп факторлерінің тізімі
            st.write("**Анықталған қауіп факторлары:**")
            
            risk_factors = []
            if st.session_state.result.get('input_data', {}).get('glucose', 0) > 100:
                risk_factors.append("Жоғары глюкоза")
            if st.session_state.result.get('input_data', {}).get('bmi', 0) > 25:
                risk_factors.append("Артық салмақ")
            if st.session_state.result.get('input_data', {}).get('age', 0) > 45:
                risk_factors.append("Жас факторы")
            if st.session_state.result.get('input_data', {}).get('blood_pressure', 0) > 80:
                risk_factors.append("Жоғары қан қысымы")
            
            if risk_factors:
                for factor in risk_factors:
                    st.markdown(f"<div class='advice-item'>{icon('alert', 16)} {factor}</div>", unsafe_allow_html=True)
            else:
                st.markdown(f"<div class='advice-item'>{icon('check', 16)} Негізгі қауіп факторлары анықталмады</div>", unsafe_allow_html=True)
    
    with tab3:
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader(" Қосымша туралы")
            st.write("""
            Бұл қосымша машиналық оқыту алгоритмдерін пайдаланып, 
            қант диабетін ерте диагностикалауға көмектеседі.
            
            **Мүмкіндіктері:**
            - 3 түрлі ML модель
            - Интерактивті визуализация
            - Медициналық кеңестер
            - Қауіп деңгейін анықтау
            
            **Ескерту:**
            Бұл қосымша тек ақпараттық мақсатта.
            Диагноз қою үшін міндетті түрде дәрігерге қаралыңыз!
            """)
        
        with col2:
            st.subheader(" Қашан дәрігерге барасыз")
            st.write("""
            **Жедел медициналық көмек қажет:**
            
            - Қандағы қант > 300 мг/дл
            - Ұзақ су ішпеу
            - Жиі дәрет
            - Шаршау
            - Көру нашарлау
            - Жаралардың баяу жазылуы
            
            **Кеңес:**
            Жылына кемінде 1 рет эндокринологқа 
            тексерілуден өтіңіз.
            """)
    
    st.markdown("</div>", unsafe_allow_html=True)

# Корреляциялық матрица
try:
    df_corr, corr_matrix = load_correlation_dataset()
    st.markdown("<div class='info-section'>", unsafe_allow_html=True)
    st.subheader("Деректер жиынтығының корреляциялық матрицасы")
    st.caption("Қазақстан аймақтары бойынша қант диабеті жұптық корреляциялар (2021–2024). Деректер код ішінде бекітілген.")
    fig_corr = plot_corr_heatmap(corr_matrix)
    st.pyplot(fig_corr, use_container_width=True)
    st.dataframe(df_corr, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)
except Exception as err:
    st.warning(f"Корреляцияны есептеу кезінде қате: {err}")

# Төменгі ақпарат
st.markdown("""
<div style="text-align: center; padding: 2rem; color: #666; margin-top: 2rem;">
    <p> <strong>Диабет Диагностикасы AI</strong> | Машиналық оқыту негізіндегі медициналық жүйе</p>
    <p style="font-size: 0.9rem; margin-top: 0.5rem;">
         Бұл қосымша медициналық кеңес бермейді. Диагноз және ем үшін дәрігерге қаралыңыз.
    </p>
</div>
""", unsafe_allow_html=True)
