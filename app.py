import re
import math
import random
import json
import urllib.request
import urllib.error
from typing import List, Dict, Tuple, Optional

import streamlit as st
from pypdf import PdfReader
import sympy as sp
from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    implicit_multiplication_application,
    convert_xor,
)


# ============================================================
# 知学 AI · 通用大学课程学习助手
# 本地 PDF 检索、总结、练习题生成；不需要云端 API Key
# ============================================================

st.set_page_config(
    page_title="知学 AI · 智能学习助手",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ---------------------------- UI ----------------------------

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Noto+Sans+SC:wght@400;500;600;700&display=swap');
:root {
    --zhixue-blue: #2867D8;
    --zhixue-ink: #17243A;
    --zhixue-muted: #52627A;
    --text-color: #17243A;
    --secondary-text-color: #52627A;
    --background-color: #F7F9FC;
    --secondary-background-color: #FFFFFF;
    --primary-color: #2867D8;
}
html, body, [class*="css"] { font-family: 'DM Sans','Noto Sans SC',sans-serif; }
.stApp { background: linear-gradient(180deg,#f5f8ff 0%,#f8fafc 42%,#f4f7fb 100%); color:#17243A; }
.block-container { padding-top: 1.5rem; padding-bottom: 3rem; max-width: 1240px; }

/* Sidebar intentionally uses a dark surface with light, high-contrast text. */
[data-testid="stSidebar"] { background: #101c32; }
[data-testid="stSidebar"] * { color: #eef4ff !important; }
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] { color:#c5d2e6 !important; }

/* Main content: override Streamlit's low-contrast default grey text. */
[data-testid="stMain"], .main {
    color: #17243A !important;
    --text-color: #17243A;
    --secondary-text-color: #52627A;
}
[data-testid="stMain"] .stMarkdown,
[data-testid="stMain"] .stMarkdown p,
[data-testid="stMain"] .stMarkdown li,
[data-testid="stMain"] .stText,
[data-testid="stMain"] [data-testid="stWidgetLabel"],
[data-testid="stMain"] [data-testid="stWidgetLabel"] p,
[data-testid="stMain"] label,
[data-testid="stMain"] legend,
[data-testid="stMain"] [data-testid="stCaptionContainer"],
[data-testid="stMain"] [data-testid="stCaptionContainer"] p,
[data-testid="stMain"] [data-testid="stExpander"] summary,
[data-testid="stMain"] [data-testid="stExpander"] summary p,
[data-testid="stMain"] [data-testid="stAlert"] p,
[data-testid="stMain"] [data-testid="stMetricLabel"],
[data-testid="stMain"] [data-testid="stMetricDelta"] {
    color: #26364D !important;
}
[data-testid="stMain"] [data-testid="stCaptionContainer"],
[data-testid="stMain"] [data-testid="stCaptionContainer"] p,
[data-testid="stMain"] .small-note,
[data-testid="stMain"] .metric-label,
[data-testid="stMain"] .footer {
    color: #52627A !important;
}

/* Tabs: readable inactive and active labels on a white/light surface. */
[data-testid="stMain"] [data-testid="stTabs"] button {
    color: #40516A !important;
    font-weight: 650 !important;
}
[data-testid="stMain"] [data-testid="stTabs"] button p,
[data-testid="stMain"] [data-testid="stTabs"] button [data-testid="stMarkdownContainer"] {
    color: #40516A !important;
}
[data-testid="stMain"] [data-testid="stTabs"] button[aria-selected="true"],
[data-testid="stMain"] [data-testid="stTabs"] button[aria-selected="true"] p {
    color: #174EA6 !important;
}

/* Input fields, dropdowns, radio and checkbox controls. */
[data-testid="stMain"] input,
[data-testid="stMain"] textarea,
[data-testid="stMain"] [data-baseweb="select"] > div,
[data-testid="stMain"] [data-baseweb="input"] > div {
    color: #17243A !important;
    background-color: #FFFFFF !important;
    border-color: #B8C6D9 !important;
    -webkit-text-fill-color: #17243A !important;
}
[data-testid="stMain"] input::placeholder,
[data-testid="stMain"] textarea::placeholder {
    color: #65748B !important;
    -webkit-text-fill-color: #65748B !important;
    opacity: 1 !important;
}
[data-testid="stMain"] [data-testid="stRadio"] label,
[data-testid="stMain"] [data-testid="stCheckbox"] label,
[data-testid="stMain"] [data-testid="stSelectbox"] label,
[data-testid="stMain"] [data-testid="stMultiSelect"] label {
    color: #26364D !important;
}
[data-testid="stMain"] [role="listbox"],
[data-testid="stMain"] [role="option"],
[data-testid="stMain"] [role="option"] * {
    color: #17243A !important;
    background-color: #FFFFFF !important;
}
[data-testid="stMain"] [role="option"]:hover {
    background-color: #EAF1FC !important;
}

/* Upload area and expander controls. */
[data-testid="stMain"] [data-testid="stFileUploader"] {
    background: #FFFFFF;
    border: 1px dashed #A9BCD7;
    border-radius: 16px;
    padding: 10px;
}
[data-testid="stMain"] [data-testid="stFileUploader"] * {
    color: #26364D !important;
}
[data-testid="stMain"] [data-testid="stExpander"] {
    background: #FFFFFF;
    border-color: #D9E2EF !important;
}

.hero { background: linear-gradient(120deg,#142c53 0%,#2458aa 58%,#3988de 100%); border-radius: 24px; padding: 28px 30px; color:white; box-shadow:0 16px 38px rgba(28,72,142,.18); margin-bottom:22px; }
.hero h1 { margin:0 0 7px 0; color:white !important; font-size:2rem; font-weight:750; letter-spacing:-.03em; }
.hero p { margin:0; color:#e7f0ff !important; font-size:1rem; }
.hero-pill { display:inline-block; padding:5px 11px; border:1px solid rgba(255,255,255,.32); border-radius:99px; font-size:.78rem; color:#edf5ff !important; margin-bottom:12px; }
.section-title { color:#17243a; font-size:1.18rem; font-weight:750; margin:4px 0 12px 0; }
.info-card { background:#fff; border:1px solid #e4eaf3; border-radius:17px; padding:17px 18px; box-shadow:0 5px 18px rgba(23,45,82,.045); }
.info-card h3 { margin:0 0 5px 0; font-size:1rem; color:#1e3558; }
.info-card p { margin:0; font-size:.88rem; line-height:1.55; color:#52627A; }
.metric-card { background:white; border:1px solid #e5eaf2; border-radius:16px; padding:14px 16px; }
.metric-label { color:#52627A; font-size:.78rem; }
.metric-value { color:#1e3558; font-size:1.45rem; font-weight:750; margin-top:3px; }
.status-chip { display:inline-block; border-radius:99px; padding:4px 10px; background:#e9f2ff; color:#2458aa; font-size:.76rem; font-weight:700; }
.stButton > button { border-radius:11px; font-weight:650; border:1px solid #C7D3E2; padding:.58rem 1rem; color:#24344D !important; background:#FFFFFF; }
.stButton > button[kind="primary"] { background:linear-gradient(100deg,#2867d8,#3987df) !important; color:#FFFFFF !important; border:0 !important; }
.stTextArea textarea, .stTextInput input { border-radius:11px !important; }
.quiz-question { border:1px solid #e4eaf3; background:#fff; border-radius:14px; padding:14px 16px; margin:10px 0 8px; }
.small-note { color:#52627A; font-size:.82rem; }
.footer { text-align:center; color:#52627A; font-size:.78rem; padding:22px 0 4px; }
hr { border-color:#dbe3ee; }


/* ---------------- High-contrast fixes for Streamlit widgets ---------------- */
:root { color-scheme: light !important; }

/* File uploader: keep the drop zone and uploaded-file chip light. */
[data-testid="stMain"] [data-testid="stFileUploader"] section,
[data-testid="stMain"] [data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"],
[data-testid="stMain"] [data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"] > div {
    background: #F7FAFF !important;
    color: #17243A !important;
    border-color: #AFC1D8 !important;
}
[data-testid="stMain"] [data-testid="stFileUploader"] [data-testid="stFileUploaderDropzoneInstructions"],
[data-testid="stMain"] [data-testid="stFileUploader"] [data-testid="stFileUploaderDropzoneInstructions"] *,
[data-testid="stMain"] [data-testid="stFileUploader"] small,
[data-testid="stMain"] [data-testid="stFileUploader"] label,
[data-testid="stMain"] [data-testid="stFileUploader"] p,
[data-testid="stMain"] [data-testid="stFileUploader"] span {
    color: #24364F !important;
    -webkit-text-fill-color: #24364F !important;
}
[data-testid="stMain"] [data-testid="stFileUploader"] [data-testid="stFileUploaderFile"],
[data-testid="stMain"] [data-testid="stFileUploader"] [data-testid="stFileUploaderFile"] > div {
    background: #EAF1FB !important;
    color: #17243A !important;
    border: 1px solid #C5D3E5 !important;
    border-radius: 12px !important;
}
[data-testid="stMain"] [data-testid="stFileUploader"] [data-testid="stFileUploaderFile"] *,
[data-testid="stMain"] [data-testid="stFileUploader"] [data-testid="stFileUploaderFile"] p,
[data-testid="stMain"] [data-testid="stFileUploader"] [data-testid="stFileUploaderFile"] span {
    color: #17243A !important;
    -webkit-text-fill-color: #17243A !important;
    opacity: 1 !important;
}
[data-testid="stMain"] [data-testid="stFileUploader"] button {
    color: #24364F !important;
    background: #FFFFFF !important;
    border-color: #C5D3E5 !important;
}
[data-testid="stMain"] [data-testid="stFileUploader"] svg {
    color: #405675 !important;
    fill: #405675 !important;
}

/* Primary buttons: force white label text on blue backgrounds, including nested p/span. */
[data-testid="stMain"] [data-testid="stBaseButton-primary"],
[data-testid="stMain"] [data-testid="stBaseButton-primary"] *,
[data-testid="stMain"] .stButton > button[kind="primary"],
[data-testid="stMain"] .stButton > button[kind="primary"] *,
[data-testid="stMain"] button[kind="primary"],
[data-testid="stMain"] button[kind="primary"] * {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    opacity: 1 !important;
}
[data-testid="stMain"] [data-testid="stBaseButton-primary"],
[data-testid="stMain"] .stButton > button[kind="primary"],
[data-testid="stMain"] button[kind="primary"] {
    background: linear-gradient(100deg, #245FD0 0%, #287ED8 100%) !important;
    border: 1px solid #245FD0 !important;
}

/* Streamlit alerts: readable pale surface with dark text (success/info/warning/error). */
[data-testid="stMain"] [data-testid="stAlert"],
[data-testid="stMain"] [data-testid="stNotification"] {
    background: #EDF4FF !important;
    border: 1px solid #BDD0EA !important;
    color: #17243A !important;
}
[data-testid="stMain"] [data-testid="stAlert"] *,
[data-testid="stMain"] [data-testid="stNotification"] *,
[data-testid="stMain"] [data-testid="stAlert"] p,
[data-testid="stMain"] [data-testid="stNotification"] p {
    color: #17243A !important;
    -webkit-text-fill-color: #17243A !important;
    opacity: 1 !important;
}

/* Improve muted helper text and disabled controls without making them faint. */
[data-testid="stMain"] [data-testid="stCaptionContainer"],
[data-testid="stMain"] [data-testid="stCaptionContainer"] *,
[data-testid="stMain"] [data-testid="stFileUploader"] [data-testid="stMarkdownContainer"] {
    color: #52627A !important;
    -webkit-text-fill-color: #52627A !important;
    opacity: 1 !important;
}
[data-testid="stMain"] input:disabled,
[data-testid="stMain"] textarea:disabled {
    color: #42536B !important;
    -webkit-text-fill-color: #42536B !important;
    background: #F1F5F9 !important;
    opacity: 1 !important;
}



/* ===== Global high-contrast accessibility patch: all tabs and all states ===== */
html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"],
[data-testid="stMainBlockContainer"], [data-testid="stVerticalBlock"] {
    color-scheme: light !important;
}
[data-testid="stAppViewContainer"] {
    background: #F5F8FC !important;
    color: #17243A !important;
}
[data-testid="stMain"] {
    background: transparent !important;
    color: #17243A !important;
}
/* Informational empty-state panels such as 请先在「资料库」标签中上传并解析 PDF。 */
div[data-testid="stAlert"], [data-testid="stNotification"],
[data-testid="stStatusWidget"] {
    background: #EEF4FC !important;
    color: #17243A !important;
    border: 1px solid #C5D4E7 !important;
    border-radius: 12px !important;
}
div[data-testid="stAlert"] *, [data-testid="stNotification"] *,
[data-testid="stStatusWidget"] * {
    color: #17243A !important;
    -webkit-text-fill-color: #17243A !important;
    opacity: 1 !important;
}
/* Uploader: force both the drop zone and uploaded file chip to light surfaces. */
[data-testid="stFileUploader"],
[data-testid="stFileUploader"] section,
[data-testid="stFileUploaderDropzone"],
[data-testid="stFileUploaderDropzone"] > div,
[data-testid="stFileUploaderFile"],
[data-testid="stFileUploaderFile"] > div,
[data-testid="stFileUploaderFileName"] {
    background: #F6F9FE !important;
    color: #17243A !important;
    border-color: #C5D3E5 !important;
}
[data-testid="stFileUploader"] *,
[data-testid="stFileUploaderDropzone"] *,
[data-testid="stFileUploaderFile"] * {
    color: #24364F !important;
    -webkit-text-fill-color: #24364F !important;
    opacity: 1 !important;
}
[data-testid="stFileUploaderDropzone"] button,
[data-testid="stFileUploader"] button {
    background: #FFFFFF !important;
    color: #174EA6 !important;
    -webkit-text-fill-color: #174EA6 !important;
    border: 1px solid #AFC1D8 !important;
}
/* Readable labels, hints, placeholders and markdown in every tab. */
[data-testid="stMain"] p,
[data-testid="stMain"] li,
[data-testid="stMain"] label,
[data-testid="stMain"] legend,
[data-testid="stMain"] [data-testid="stWidgetLabel"],
[data-testid="stMain"] [data-testid="stWidgetLabel"] *,
[data-testid="stMain"] [data-testid="stCaptionContainer"],
[data-testid="stMain"] [data-testid="stCaptionContainer"] *,
[data-testid="stMain"] [data-testid="stMarkdownContainer"] p,
[data-testid="stMain"] [data-testid="stMarkdownContainer"] li {
    color: #26364D !important;
    -webkit-text-fill-color: #26364D !important;
    opacity: 1 !important;
}
/* Inputs, text areas, select controls, radios and checkboxes. */
[data-testid="stMain"] input,
[data-testid="stMain"] textarea,
[data-testid="stMain"] [data-baseweb="select"] > div,
[data-testid="stMain"] [data-baseweb="input"] > div,
[data-testid="stMain"] [role="listbox"],
[data-testid="stMain"] [role="option"],
[data-testid="stMain"] [role="option"] * {
    background-color: #FFFFFF !important;
    color: #17243A !important;
    -webkit-text-fill-color: #17243A !important;
    border-color: #B9C9DD !important;
    opacity: 1 !important;
}
[data-testid="stMain"] input::placeholder,
[data-testid="stMain"] textarea::placeholder {
    color: #65748B !important;
    -webkit-text-fill-color: #65748B !important;
    opacity: 1 !important;
}
/* Dropdown popovers may be rendered outside the main container. */
[data-baseweb="popover"], [data-baseweb="menu"],
[data-baseweb="popover"] *, [data-baseweb="menu"] *,
[role="listbox"], [role="option"] {
    background-color: #FFFFFF !important;
    color: #17243A !important;
    -webkit-text-fill-color: #17243A !important;
}
/* Buttons have explicit readable foregrounds in both primary and secondary states. */
[data-testid="stMain"] button[kind="primary"],
[data-testid="stMain"] button[kind="primary"] *,
[data-testid="stMain"] [data-testid="stBaseButton-primary"],
[data-testid="stMain"] [data-testid="stBaseButton-primary"] * {
    background-color: #2867D8 !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    opacity: 1 !important;
}
[data-testid="stMain"] .stButton > button:not([kind="primary"]),
[data-testid="stMain"] .stButton > button:not([kind="primary"]) * {
    background-color: #FFFFFF !important;
    color: #24364F !important;
    -webkit-text-fill-color: #24364F !important;
    opacity: 1 !important;
}



/* Hero subtitle: override both color and WebKit text fill used by global markdown rules. */
[data-testid="stMain"] .hero p,
[data-testid="stMain"] .hero p * {
    color: #F2F7FF !important;
    -webkit-text-fill-color: #F2F7FF !important;
    opacity: 1 !important;
}

/* Upload success message: pale green surface with readable green text. */
[data-testid="stMain"] .upload-success,
[data-testid="stMain"] .upload-success * {
    color: #14532D !important;
    -webkit-text-fill-color: #14532D !important;
    opacity: 1 !important;
}
[data-testid="stMain"] .upload-success {
    display: flex;
    align-items: flex-start;
    gap: 10px;
    margin: 12px 0;
    padding: 13px 16px;
    border: 1px solid #A9D8B8;
    border-radius: 12px;
    background: #EAF7EE !important;
    font-weight: 600;
    line-height: 1.55;
}
/* Quiz result panels: force readable text in every result state. */
[data-testid="stMain"] [data-testid="stAlert"],
[data-testid="stMain"] [data-testid="stAlert"] *,
[data-testid="stMain"] [data-testid="stAlert"] [data-testid="stMarkdownContainer"],
[data-testid="stMain"] [data-testid="stAlert"] [data-testid="stMarkdownContainer"] *,
[data-testid="stMain"] [data-testid="stNotification"],
[data-testid="stMain"] [data-testid="stNotification"] * {
    color: #17243A !important;
    -webkit-text-fill-color: #17243A !important;
    opacity: 1 !important;
}
[data-testid="stMain"] .quiz-question,
[data-testid="stMain"] .quiz-question * {
    color: #17243A !important;
    -webkit-text-fill-color: #17243A !important;
}
[data-testid="stMain"] [data-testid="stRadio"] label,
[data-testid="stMain"] [data-testid="stRadio"] label * {
    color: #26364D !important;
    -webkit-text-fill-color: #26364D !important;
}

[data-testid="stMain"] .upload-success .upload-success-icon {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex: 0 0 22px;
    width: 22px;
    height: 22px;
    border-radius: 50%;
    background: #D1F0DA !important;
    color: #14532D !important;
    -webkit-text-fill-color: #14532D !important;
    font-weight: 800;
}


/* Final UI polish: preserve the existing design while enforcing readable states. */
[data-testid="stMain"] [data-testid="stAlert"],
[data-testid="stMain"] [data-testid="stNotification"] {
    border-radius: 12px !important;
    background: #F1F6FD !important;
    border: 1px solid #C7D6E9 !important;
}
[data-testid="stMain"] [data-testid="stAlert"] *,
[data-testid="stMain"] [data-testid="stNotification"] *,
[data-testid="stMain"] [data-testid="stStatusWidget"] * {
    color: #17243A !important;
    -webkit-text-fill-color: #17243A !important;
    opacity: 1 !important;
}
[data-testid="stMain"] [data-testid="stMetricValue"],
[data-testid="stMain"] [data-testid="stMetricLabel"],
[data-testid="stMain"] [data-testid="stMarkdownContainer"] h1,
[data-testid="stMain"] [data-testid="stMarkdownContainer"] h2,
[data-testid="stMain"] [data-testid="stMarkdownContainer"] h3 {
    color: #17243A !important;
    -webkit-text-fill-color: #17243A !important;
}
[data-testid="stMain"] [data-testid="stRadio"] label,
[data-testid="stMain"] [data-testid="stCheckbox"] label {
    color: #26364D !important;
    -webkit-text-fill-color: #26364D !important;
}
[data-testid="stMain"] .stMarkdown p,
[data-testid="stMain"] .stMarkdown li {
    line-height: 1.7 !important;
}
[data-testid="stMain"] .stMarkdown [data-testid="stMarkdownContainer"] {
    overflow-wrap: anywhere;
}

/* Quiz results: dedicated light cards with explicit high-contrast text. */
.quiz-result-summary, .quiz-answer-card {
    display: block;
    box-sizing: border-box;
    width: 100%;
    padding: 13px 16px;
    margin: 12px 0 8px;
    border-radius: 12px;
    font-size: 1rem;
    line-height: 1.65;
    opacity: 1 !important;
}
.quiz-result-good, .quiz-answer-correct {
    background: #E8F7EE !important;
    border: 1px solid #9BD5AF !important;
    color: #14532D !important;
}
.quiz-result-mid {
    background: #EFF6FF !important;
    border: 1px solid #A9C9F5 !important;
    color: #17427A !important;
}
.quiz-result-review, .quiz-answer-wrong {
    background: #FFF0F0 !important;
    border: 1px solid #F0B4B4 !important;
    color: #8A2020 !important;
}
.quiz-result-summary *, .quiz-answer-card * {
    color: inherit !important;
    -webkit-text-fill-color: currentColor !important;
    opacity: 1 !important;
}
</style>
    """,
    unsafe_allow_html=True,
)


# ------------------------- Constants ------------------------

SUBJECTS = [
    "自动识别 / 自动选择",
    "数学综合",
    "微积分与积分学",
    "代数基础",
    "三角函数",
    "平面几何",
    "立体几何",
    "解析几何",
    "数列与级数",
    "物理",
    "线性代数",
    "计算机科学",
    "数据结构",
    "程序设计",
    "经济学",
    "其他课程",
]

SUBJECT_KEYWORDS = {
    "微积分与积分学": ["导数", "微分", "积分", "极限", "连续", "原函数", "牛顿莱布尼茨"],
    "代数基础": ["一元二次方程", "多项式", "因式分解", "判别式", "韦达定理", "指数运算", "对数"],
    "三角函数": ["三角函数", "正弦", "余弦", "正切", "sin", "cos", "tan", "正弦定理", "余弦定理"],
    "平面几何": ["平面几何", "三角形", "勾股定理", "圆周长", "扇形", "相似图形", "海伦公式"],
    "立体几何": ["立体几何", "长方体", "正方体", "棱柱", "棱锥", "圆柱", "圆锥", "球体", "球的体积"],
    "解析几何": ["解析几何", "直角坐标系", "两点间距离", "距离公式", "斜率", "点斜式", "抛物线", "焦点", "准线"],
    "数列与级数": ["数列", "等差数列", "等比数列", "公差", "公比", "通项公式", "无穷级数", "级数收敛"],
    "线性代数": ["线性代数", "矩阵", "行列式", "向量", "特征值", "特征向量", "线性方程组", "秩"],
    "数据结构": ["数据结构", "链表", "栈", "队列", "树", "二叉树", "图", "邻接矩阵", "排序", "查找"],
    "程序设计": ["程序设计", "python", "变量", "循环", "函数", "列表", "字典", "类", "对象", "算法"],
    "计算机科学": ["计算机科学", "计算机系统", "操作系统", "计算机网络", "数据库", "人工智能", "机器学习", "计算机组成"],
    "物理": ["物理", "速度", "加速度", "牛顿定律", "力", "能量", "功率", "电流", "电压", "电阻", "波长", "频率"],
    "经济学": ["经济学", "供给", "需求", "弹性", "边际成本", "边际收益", "GDP", "通货膨胀", "机会成本", "市场均衡"],
}

SECTION_MARKERS = [
    ("学习目标", ["学习目标", "教学目标", "学习要求", "本章目标"]),
    ("核心知识与公式", ["核心知识与公式", "基本概念", "基本理论", "知识点", "核心内容"]),
    ("例题与解题思路", ["例题与解题思路", "典型例题", "例题", "案例分析", "应用案例"]),
    ("自我检查", ["自我检查", "思考题", "复习题", "课后练习", "习题"]),
    ("重要关键词", ["重要关键词", "关键词", "术语", "重点词汇"]),
]


# Verified question sets for the seven prepared mathematics chapters.
# Other subjects use the document-grounded offline generator below.
CURATED_QUESTION_BANK = {
    "微积分与积分学": [
        ("函数极限描述什么？", "自变量趋近某一数值时函数值的变化趋势", ["函数的最大值", "函数的导数", "函数的积分常数"], "函数极限描述自变量趋近某一数值时函数值的变化趋势。"),
        ("第一个重要极限是什么？", "lim(x→0) sin(x)/x=1", ["lim(x→0) sin(x)/x=0", "lim(x→0) sin(x)/x=x", "lim(x→0) sin(x)/x=∞"], "当 x 趋近于零时，sin(x)/x 的极限等于 1。"),
        ("函数在一点连续通常需要满足什么条件？", "函数有定义、极限存在且极限值等于函数值", ["函数没有定义", "极限不存在", "函数值必须等于零"], "连续要求函数在该点有定义、极限存在，且极限等于函数值。"),
        ("导数在几何上表示什么？", "曲线在该点切线的斜率", ["曲线围成的面积", "函数的最大值", "函数的平均值"], "导数表示瞬时变化率，也表示切线斜率。"),
        ("幂函数的求导公式是什么？", "(x^n)'=nx^(n-1)", ["(x^n)'=x^(n+1)", "(x^n)'=n+x", "(x^n)'=x^n"], "幂函数求导时，指数乘到系数位置，指数减一。"),
        ("两个函数乘积的求导公式是什么？", "(uv)'=u'v+uv'", ["(uv)'=u'v'", "(uv)'=u'+v'", "(uv)'=uv"], "乘积求导公式为 (uv)'=u'v+uv'。"),
        ("两个函数商的求导公式是什么？", "(u/v)'=(u'v-uv')/v²", ["(u/v)'=(u'v+uv')/v²", "(u/v)'=u'/v'", "(u/v)'=u'v-uv'"], "商法则的分子为 u'v-uv'，分母为 v²。"),
        ("复合函数求导使用什么法则？", "(f(g(x)))'=f'(g(x))g'(x)", ["(f(g(x)))'=f'(x)+g'(x)", "(f(g(x)))'=f(g(x))", "(f(g(x)))'=f'(g(x))"], "复合函数求导使用链式法则。"),
        ("不定积分为什么要加积分常数 C？", "因为不定积分表示所有原函数", ["因为 C 是积分上限", "因为 C 是导数", "因为 C 是函数最大值"], "同一个函数的所有原函数相差一个任意常数。"),
        ("当 n≠-1 时，∫x^n dx 等于什么？", "x^(n+1)/(n+1)+C", ["nx^(n-1)+C", "x^n/n+C", "x^(n-1)/(n-1)+C"], "幂函数积分公式为 x^(n+1)/(n+1)+C，n 不等于 -1。"),
        ("∫(1/x)dx 的结果是什么？", "ln|x|+C", ["1/x²+C", "x+C", "e^x+C"], "1/x 的原函数为 ln|x|+C。"),
        ("当被积函数在区间上非负时，定积分可以表示什么？", "曲线与 x 轴之间的面积", ["切线斜率", "函数的最大值", "函数的导数"], "非负函数的定积分可以表示曲线与 x 轴之间的面积。"),
        ("牛顿—莱布尼茨公式是什么？", "∫[a,b]f(x)dx=F(b)-F(a)", ["∫[a,b]f(x)dx=F(a)+F(b)", "∫f(x)dx=f'(x)", "∫[a,b]f(x)dx=F'(b)-F'(a)"], "若 F'(x)=f(x)，定积分等于 F(b)-F(a)。"),
        ("换元积分法的主要目的是什么？", "引入新变量以简化积分", ["删除积分常数", "把积分变成导数", "改变函数定义域"], "换元法通过引入新变量简化被积表达式。"),
        ("分部积分公式是什么？", "∫u dv=uv−∫v du", ["∫u dv=u+v", "∫u dv=uv+∫v du", "∫u dv=u'v'"], "分部积分公式来自乘积求导公式。"),
    ],
    "代数基础": [
        ("一元二次方程的标准形式是什么？", "ax²+bx+c=0，a≠0", ["ax+b=0", "ax³+bx²+c=0", "ax²+c=0"], "一元二次方程标准形式为 ax²+bx+c=0，且 a 不等于零。"),
        ("一元二次方程的判别式是什么？", "Δ=b²−4ac", ["Δ=b²+4ac", "Δ=4ac−b²", "Δ=a²−4bc"], "判别式 Δ=b²−4ac。"),
        ("当 Δ<0 时，一元二次方程有几个实数根？", "没有实数根", ["两个不同实数根", "两个相等实数根", "一定有一个正根"], "判别式小于零时没有实数根。"),
        ("一元二次方程的求根公式是什么？", "x=(-b±√(b²−4ac))/(2a)", ["x=(-b±√(b²+4ac))/a", "x=(b±√Δ)/(2a)", "x=(-b±√Δ)/a"], "求根公式为 x=(-b±√(b²−4ac))/(2a)。"),
        ("韦达定理中两个根的和是多少？", "−b/a", ["c/a", "b/a", "−c/a"], "对于 ax²+bx+c=0，两根之和为 −b/a。"),
        ("韦达定理中两个根的乘积是多少？", "c/a", ["−b/a", "b/a", "−c/a"], "对于 ax²+bx+c=0，两根之积为 c/a。"),
        ("同底数幂相乘时，指数如何变化？", "指数相加", ["指数相减", "指数相乘", "指数不变"], "a^m·a^n=a^(m+n)。"),
        ("同底数幂相除时，指数如何变化？", "指数相减", ["指数相加", "指数相乘", "底数相减"], "a^m/a^n=a^(m-n)，a 不等于零。"),
        ("幂的乘方公式是什么？", "(a^m)^n=a^(mn)", ["(a^m)^n=a^(m+n)", "(a^m)^n=a^(m-n)", "(a^m)^n=a^m+n"], "幂的乘方时指数相乘。"),
        ("当 a≠0 时，a^0 等于多少？", "1", ["0", "a", "−1"], "任何非零数的零次方等于 1。"),
        ("对数乘法公式是什么？", "log_a(MN)=log_aM+log_aN", ["log_a(MN)=log_aM−log_aN", "log_a(MN)=log_aM·log_aN", "log_a(MN)=log_a(M+N)"], "乘积的对数等于各因数对数之和。"),
        ("对数除法公式是什么？", "log_a(M/N)=log_aM−log_aN", ["log_a(M/N)=log_aM+log_aN", "log_a(M/N)=log_aM·log_aN", "log_a(M/N)=log_a(M−N)"], "商的对数等于被除数和除数的对数之差。"),
        ("对数的幂运算公式是什么？", "log_a(M^r)=r·log_aM", ["log_a(M^r)=log_aM+r", "log_a(M^r)=log_aM/r", "log_a(M^r)=r+M"], "幂的对数等于指数乘以真数的对数。"),
        ("平方差公式是什么？", "a²−b²=(a−b)(a+b)", ["a²−b²=(a−b)²", "a²−b²=(a+b)²", "a²−b²=a(a−b)"], "平方差可以分解为两个因式的乘积。"),
        ("完全平方公式 (a+b)² 展开后是什么？", "a²+2ab+b²", ["a²−2ab+b²", "a²−b²", "a²+ab+b²"], "(a+b)²=a²+2ab+b²。"),
    ],
    "三角函数": [
        ("最基本的三角恒等式是什么？", "sin²x+cos²x=1", ["sin x+cos x=1", "sin²x−cos²x=1", "sin x·cos x=1"], "这是三角函数的基本恒等式。"),
        ("第二个基本三角恒等式是什么？", "1+tan²x=1/cos²x", ["1+tan²x=cos²x", "1−tan²x=1/cos²x", "1+tan x=1/cos x"], "由基本恒等式可得 1+tan²x=1/cos²x。"),
        ("正切函数如何定义？", "tan x=sin x/cos x", ["tan x=cos x/sin x", "tan x=sin x·cos x", "tan x=sin x+cos x"], "正切等于正弦除以余弦，且 cos x 不为零。"),
        ("sin(α+β) 的公式是什么？", "sinαcosβ+cosαsinβ", ["sinαsinβ+cosαcosβ", "sinαcosβ−cosαsinβ", "cosαcosβ−sinαsinβ"], "正弦两角和公式为 sin(α+β)=sinαcosβ+cosαsinβ。"),
        ("cos(α+β) 的公式是什么？", "cosαcosβ−sinαsinβ", ["cosαcosβ+sinαsinβ", "sinαcosβ+cosαsinβ", "sinαsinβ−cosαcosβ"], "余弦两角和公式为 cos(α+β)=cosαcosβ−sinαsinβ。"),
        ("sin(α−β) 的公式是什么？", "sinαcosβ−cosαsinβ", ["sinαcosβ+cosαsinβ", "cosαcosβ−sinαsinβ", "sinαsinβ−cosαcosβ"], "正弦两角差公式为 sin(α−β)=sinαcosβ−cosαsinβ。"),
        ("cos(α−β) 的公式是什么？", "cosαcosβ+sinαsinβ", ["cosαcosβ−sinαsinβ", "sinαcosβ−cosαsinβ", "cosαsinβ−sinαcosβ"], "余弦两角差公式为 cos(α−β)=cosαcosβ+sinαsinβ。"),
        ("sin 2x 的公式是什么？", "2sin x cos x", ["sin²x−cos²x", "2sin²x", "sin x+cos x"], "正弦二倍角公式为 sin 2x=2sin x cos x。"),
        ("cos 2x 的一个常用公式是什么？", "cos²x−sin²x", ["2sin x cos x", "sin²x+cos²x", "sin²x−cos²x"], "余弦二倍角公式为 cos 2x=cos²x−sin²x。"),
        ("在直角三角形中，正弦如何定义？", "对边与斜边之比", ["邻边与斜边之比", "对边与邻边之比", "斜边与对边之比"], "sin θ=对边/斜边。"),
        ("在直角三角形中，余弦如何定义？", "邻边与斜边之比", ["对边与斜边之比", "对边与邻边之比", "斜边与邻边之比"], "cos θ=邻边/斜边。"),
        ("在直角三角形中，正切如何定义？", "对边与邻边之比", ["邻边与斜边之比", "对边与斜边之比", "斜边与邻边之比"], "tan θ=对边/邻边。"),
        ("正弦定理是什么？", "a/sin A=b/sin B=c/sin C", ["a·sin A=b·sin B", "a/sin A=b/c", "a²+b²=c²"], "三角形的边与其对角的正弦成比例。"),
        ("余弦定理的一个常用形式是什么？", "c²=a²+b²−2ab cos C", ["c²=a²+b²", "c²=a²+b²+2ab cos C", "c=a+b"], "余弦定理可根据两边和夹角求第三边。"),
        ("已知 sin x=3/5，且 x 为锐角，cos x 等于多少？", "4/5", ["3/5", "5/4", "2/5"], "由 sin²x+cos²x=1 得 cos²x=16/25；锐角余弦为正，所以 cos x=4/5。"),
    ],
    "平面几何": [
        ("三角形的三个内角之和是多少？", "180°", ["90°", "270°", "360°"], "任何三角形的内角和都是 180°。"),
        ("三角形任意两边的长度关系是什么？", "两边之和大于第三边，两边之差小于第三边", ["两边之和等于第三边", "两边之和小于第三边", "两边之差大于第三边"], "三角形两边之和必须大于第三边，两边之差必须小于第三边。"),
        ("直角三角形中哪一条边最长？", "斜边", ["较短的直角边", "较长的直角边", "三条边一定相等"], "直角三角形的斜边是最长的边。"),
        ("勾股定理的公式是什么？", "a²+b²=c²", ["a+b=c", "a²−b²=c²", "a²+b²=2c²"], "直角三角形两条直角边的平方和等于斜边的平方。"),
        ("三角形面积的基本公式是什么？", "S=ah/2", ["S=ah", "S=2ah", "S=a+h"], "三角形面积等于底乘以高再除以二。"),
        ("海伦公式中的 p 表示什么？", "三角形的半周长", ["三角形的高", "三角形的面积", "三角形最长边"], "p=(a+b+c)/2，即三边之和的一半。"),
        ("圆的直径与半径之间有什么关系？", "直径等于半径的两倍", ["直径等于半径", "直径等于半径的一半", "直径等于半径的三倍"], "圆的直径 d=2r。"),
        ("圆的周长公式是什么？", "C=2πr", ["C=πr²", "C=4πr²", "C=πr"], "圆的周长等于 2π 乘以半径。"),
        ("圆的面积公式是什么？", "S=πr²", ["S=2πr", "S=πr", "S=4πr²"], "圆的面积等于 π 乘以半径的平方。"),
        ("扇形面积与圆心角之间是什么关系？", "在半径相同的情况下，扇形面积与圆心角成正比", ["扇形面积与圆心角成反比", "扇形面积与圆心角无关", "扇形面积一定等于圆的面积"], "扇形面积与圆心角成正比。"),
        ("圆心角为 θ（度）的扇形弧长公式是什么？", "l=(θ/360°)·2πr", ["l=(θ/360°)·πr²", "l=2πr²", "l=θ·r²"], "扇形弧长等于圆周长乘以圆心角与 360° 的比值。"),
        ("圆心角为 θ（度）的扇形面积公式是什么？", "S=(θ/360°)·πr²", ["S=(θ/360°)·2πr", "S=πr²/θ", "S=2πr"], "扇形面积等于圆面积乘以圆心角与 360° 的比值。"),
        ("相似多边形的对应角有什么关系？", "对应角相等", ["对应角互补", "对应角互余", "对应角一定不相等"], "相似多边形的对应角相等，对应边成比例。"),
        ("两个相似图形的相似比为 3 时，面积比是多少？", "9", ["3", "6", "12"], "相似图形的面积比等于相似比的平方，即 3²=9。"),
        ("相似图形的对应边长度之比称为什么？", "相似比", ["面积比", "周长差", "角度差"], "对应边长度的比值称为相似比。"),
    ],
    "立体几何": [
        ("长方体的体积公式是什么？", "V=abc", ["V=2(ab+bc+ac)", "V=a+b+c", "V=abc/2"], "长方体体积等于长、宽、高的乘积。"),
        ("长方体的表面积公式是什么？", "S=2(ab+bc+ac)", ["S=abc", "S=ab+bc+ac", "S=6a²"], "长方体有三组相对面，每组两个面积相同。"),
        ("棱长为 a 的正方体，体积是多少？", "V=a³", ["V=6a²", "V=4a³", "V=3a²"], "正方体的长、宽、高都等于 a，因此体积为 a³。"),
        ("正方体的表面积公式是什么？", "S=6a²", ["S=a³", "S=4a²", "S=2a³"], "正方体有六个面积为 a² 的正方形面。"),
        ("棱柱的体积公式是什么？", "V=S底·h", ["V=S底·h/3", "V=2S底·h", "V=S底+h"], "棱柱体积等于底面积乘以高。"),
        ("棱锥的体积公式是什么？", "V=S底·h/3", ["V=S底·h", "V=2S底·h", "V=S底+h"], "棱锥体积等于底面积乘以高再除以三。"),
        ("棱柱的两个底面有什么关系？", "平行且全等", ["相交且相等", "垂直但不相等", "一定是圆形"], "棱柱的两个底面平行且全等。"),
        ("棱锥的侧面通常是什么形状？", "三角形", ["圆形", "矩形", "梯形"], "棱锥只有一个底面，侧面为三角形。"),
        ("圆柱的体积公式是什么？", "V=πr²h", ["V=πr²h/3", "V=4πr³/3", "V=2πrh"], "圆柱体积等于底面积 πr² 乘以高 h。"),
        ("圆柱的侧面积公式是什么？", "S侧=2πrh", ["S侧=πr²h", "S侧=πrh", "S侧=4πr²"], "圆柱侧面积等于底面周长乘以高。"),
        ("圆锥的体积公式是什么？", "V=πr²h/3", ["V=πr²h", "V=2πrh", "V=4πr³/3"], "圆锥体积等于底面积乘以高再除以三。"),
        ("圆锥的侧面积公式是什么？", "S侧=πrl", ["S侧=πr²", "S侧=2πrh", "S侧=4πr²"], "圆锥侧面积公式为 πrl，其中 l 为母线长。"),
        ("球的体积公式是什么？", "V=4πr³/3", ["V=πr²", "V=4πr²", "V=πr²h/3"], "球的体积公式为 V=4πr³/3。"),
        ("球的表面积公式是什么？", "S=4πr²", ["S=πr²", "S=2πr²", "S=4πr³/3"], "球的表面积公式为 S=4πr²。"),
        ("如果球的半径变为原来的 2 倍，体积变为原来的多少倍？", "8 倍", ["2 倍", "4 倍", "6 倍"], "球的体积与半径三次方成正比，2³=8。"),
    ],
    "解析几何": [
        ("平面上两点之间的距离公式是什么？", "d=√((x₂−x₁)²+(y₂−y₁)²)", ["d=|x₂−x₁|+|y₂−y₁|", "d=x₁x₂+y₁y₂", "d=(x₂−x₁)²+(y₂−y₁)²"], "两点距离由横坐标差和纵坐标差根据勾股定理计算。"),
        ("两点之间的中点坐标如何计算？", "M=((x₁+x₂)/2,(y₁+y₂)/2)", ["M=(x₁+x₂,y₁+y₂)", "M=(x₂−x₁,y₂−y₁)", "M=(x₁x₂,y₁y₂)"], "中点坐标等于两个端点对应坐标的平均值。"),
        ("直线的斜率表示什么？", "直线的倾斜程度", ["直线的长度", "直线围成的面积", "直线上点的数量"], "斜率表示直线的倾斜程度。"),
        ("直线经过两点时，斜率如何计算？", "k=(y₂−y₁)/(x₂−x₁)", ["k=(x₂−x₁)/(y₂−y₁)", "k=x₁+x₂", "k=y₁+y₂"], "斜率等于纵坐标变化量除以横坐标变化量。"),
        ("已知直线上一点和斜率时，适合使用哪种方程？", "点斜式 y−y₁=k(x−x₁)", ["圆的标准方程", "抛物线标准方程", "两点距离公式"], "点斜式适用于已知直线上一点和斜率的情况。"),
        ("直线的一般式方程是什么？", "Ax+By+C=0", ["y−y₁=k(x−x₁)", "x²+y²=r²", "y²=2px"], "直线的一般式方程为 Ax+By+C=0。"),
        ("圆心为(a,b)、半径为r的圆的标准方程是什么？", "(x−a)²+(y−b)²=r²", ["(x+a)²+(y+b)²=r", "x²+y²=r", "(x−a)+(y−b)=r²"], "圆的标准方程为 (x−a)²+(y−b)²=r²。"),
        ("圆的标准方程中，(a,b) 表示什么？", "圆心坐标", ["半径", "直线斜率", "圆的周长"], "(a,b) 是圆心坐标，r 是半径。"),
        ("圆的标准方程中，r 表示什么？", "圆的半径", ["圆心横坐标", "直线斜率", "圆的面积"], "r 表示圆的半径。"),
        ("抛物线定义中的焦点是什么？", "一个固定的点", ["一条固定的直线", "坐标原点", "圆心"], "抛物线是到焦点和准线距离相等的点的轨迹。"),
        ("抛物线定义中的准线是什么？", "一条固定的直线", ["一个固定的点", "圆的半径", "一条圆弧"], "准线是定义抛物线时使用的固定直线。"),
        ("抛物线 y²=2px 的对称轴是哪条坐标轴？", "x 轴", ["y 轴", "直线 y=x", "没有对称轴"], "方程 y²=2px 关于 x 轴对称。"),
        ("抛物线 x²=2py 的对称轴是哪条坐标轴？", "y 轴", ["x 轴", "直线 y=x", "没有对称轴"], "方程 x²=2py 关于 y 轴对称。"),
        ("已知 A(1,2) 和 B(4,6)，两点之间的距离是多少？", "5", ["4", "6", "7"], "d=√((4−1)²+(6−2)²)=√25=5。"),
        ("圆心为(2,-1)、半径为3的圆的标准方程是什么？", "(x−2)²+(y+1)²=9", ["(x+2)²+(y−1)²=3", "(x−2)²+(y+1)²=3", "(x+2)²+(y−1)²=9"], "将圆心和半径代入圆的标准方程即可。"),
    ],
    "数列与级数": [
        ("什么是数列？", "按照一定顺序排列的一列数", ["随机排列的一组字母", "没有顺序的一组数", "只有两个数的集合"], "数列是按照一定顺序排列的一列数。"),
        ("数列中的每一个数称为什么？", "项", ["公差", "公比", "极限"], "数列中的每一个数称为项。"),
        ("什么是数列的通项公式？", "用 n 表示数列第 n 项的公式", ["只表示首项的公式", "表示前两项之差的公式", "表示数列最大值的公式"], "若能用 n 表示第 n 项，则称为通项公式。"),
        ("等差数列的定义是什么？", "从第二项起，每项与前一项的差等于同一常数", ["每项与前一项的比等于同一常数", "每项都相等", "每项都比前一项大 1"], "等差数列相邻两项之差为同一常数 d。"),
        ("等差数列中的 d 表示什么？", "公差", ["公比", "首项", "项数"], "d 称为等差数列的公差。"),
        ("等差数列的通项公式是什么？", "aₙ=a₁+(n−1)d", ["aₙ=a₁q^(n−1)", "aₙ=a₁+nd²", "aₙ=a₁n+d"], "等差数列通项公式为 aₙ=a₁+(n−1)d。"),
        ("等差数列前 n 项和的常用公式是什么？", "Sₙ=n(a₁+aₙ)/2", ["Sₙ=a₁aₙ", "Sₙ=n(a₁+aₙ)", "Sₙ=a₁+(n−1)d"], "等差数列前 n 项和等于首末两项之和乘以项数再除以二。"),
        ("等差数列首项为2、公差为3，第5项是多少？", "14", ["11", "15", "17"], "a₅=2+(5−1)×3=14。"),
        ("等比数列的定义是什么？", "从第二项起，每项与前一项的比等于同一非零常数", ["每项与前一项的差等于同一常数", "每项都相等", "每项都增加 1"], "等比数列相邻两项之比为同一非零常数 q。"),
        ("等比数列中的 q 表示什么？", "公比", ["公差", "首项", "项数"], "q 称为等比数列的公比。"),
        ("等比数列的通项公式是什么？", "aₙ=a₁q^(n−1)", ["aₙ=a₁+(n−1)d", "aₙ=a₁q^n", "aₙ=a₁+nq"], "等比数列通项公式为 aₙ=a₁q^(n−1)。"),
        ("当 q≠1 时，等比数列前 n 项和公式是什么？", "Sₙ=a₁(1−qⁿ)/(1−q)", ["Sₙ=n(a₁+aₙ)/2", "Sₙ=a₁q^(n−1)", "Sₙ=a₁(1+q)"], "q 不等于 1 时使用等比数列求和公式。"),
        ("当等比数列的公比 q=1 时，前 n 项和是多少？", "Sₙ=na₁", ["Sₙ=a₁qⁿ", "Sₙ=a₁+n", "Sₙ=a₁/n"], "当公比为 1 时，每一项都等于首项，因此和为 na₁。"),
        ("无穷等比级数在什么条件下收敛？", "|q|<1", ["q>1", "|q|>1", "q=2"], "无穷等比级数在公比绝对值小于 1 时收敛。"),
        ("收敛的无穷等比级数的和是多少？", "S=a₁/(1−q)", ["S=a₁(1−q)", "S=a₁/(1+q)", "S=a₁q"], "当 |q|<1 时，无穷等比级数的和为 a₁/(1−q)。"),
    ],
    "物理": [
        ("平均速度的定义是什么？", "位移与所用时间的比值", ["路程与质量的比值", "力与面积的比值", "质量与体积的比值"], "平均速度等于一段时间内的位移除以这段时间。"),
        ("加速度表示什么？", "速度随时间变化的快慢", ["物体运动的路程", "物体受到的重力", "物体的质量大小"], "加速度描述速度变化的快慢和方向。"),
        ("匀加速直线运动的速度公式是什么？", "v=v₀+at", ["v=s/t²", "v=v₀−s", "v=at²"], "匀加速直线运动满足 v=v₀+at。"),
        ("牛顿第二定律的表达式是什么？", "F=ma", ["F=m/a", "F=a/m", "F=mv"], "物体所受合力等于质量与加速度的乘积。"),
        ("物体所受重力通常怎样计算？", "G=mg", ["G=m/g", "G=ma²", "G=mv"], "重力大小等于质量乘以重力加速度。"),
        ("功的计算公式是什么？", "W=Fs cosθ", ["W=F/s", "W=Ft²", "W=mv"], "恒力做功等于力、位移以及二者夹角余弦的乘积。"),
        ("功率表示什么？", "单位时间内所做的功", ["单位面积受到的压力", "物体的总质量", "单位体积的质量"], "功率表示做功的快慢，平均功率 P=W/t。"),
        ("动能的表达式是什么？", "Eₖ=mv²/2", ["Eₖ=mgh", "Eₖ=Fs", "Eₖ=mv"], "物体的动能等于质量乘速度平方再除以二。"),
        ("重力势能的表达式是什么？", "Eₚ=mgh", ["Eₚ=mv²/2", "Eₚ=ma", "Eₚ=F/t"], "在选定参考平面后，重力势能可表示为 mgh。"),
        ("动量的定义式是什么？", "p=mv", ["p=ma", "p=F/s", "p=m/v"], "动量等于物体质量与速度的乘积。"),
        ("冲量与动量变化之间的关系是什么？", "I=Δp", ["I=Δm", "I=Δv", "I=p/t²"], "力的冲量等于物体动量的变化量。"),
        ("质量、体积和密度之间的关系是什么？", "ρ=m/V", ["ρ=V/m", "ρ=mV", "ρ=F/S"], "密度等于质量除以体积。"),
        ("压强的定义式是什么？", "p=F/S", ["p=FS", "p=S/F", "p=mv"], "压强等于垂直作用在单位面积上的压力。"),
        ("在不受外力或合外力为零时，物体的运动状态遵循什么规律？", "保持静止或匀速直线运动状态", ["一定立即停止", "速度一定不断增大", "运动方向一定改变"], "这是牛顿第一定律的惯性表述。"),
        ("机械能守恒定律适用的典型条件是什么？", "只有重力或弹力等保守力做功，系统机械能不变", ["任何外力都可以任意做功", "物体质量必须为零", "物体必须保持静止"], "在只有保守力做功的条件下，动能与势能之和保持不变。"),
    ],
}


# Additional curated question pools for the other university subjects.
# Each pool contains 15 distinct questions. For a different/specialized PDF,
# the user can still use the document-grounded local generator or Ollama.
CURATED_QUESTION_BANK.update({
    "线性代数": [
        ("线性代数主要研究什么对象？", "向量、矩阵和线性方程组", ["圆和球", "随机变量和概率", "化学反应速率"], "线性代数主要研究向量、矩阵、线性变换和线性方程组。"),
        ("矩阵是什么？", "按行和列排列的数表", ["按时间排列的数列", "只有一个数的表达式", "一条几何曲线"], "矩阵是由数或其他数学对象按行与列排成的矩形阵列。"),
        ("两个矩阵相加需要满足什么条件？", "两个矩阵的行数和列数分别相同", ["两个矩阵必须都是方阵", "第一个矩阵的列数等于第二个矩阵的行数", "两个矩阵的行列式都必须为零"], "矩阵加法要求两个矩阵具有相同的维数。"),
        ("矩阵乘法 AB 有定义的条件是什么？", "A 的列数等于 B 的行数", ["A 和 B 必须完全同型", "A 和 B 必须都是单位矩阵", "A 的行数必须等于 B 的行数"], "矩阵 AB 可乘的条件是 A 的列数等于 B 的行数。"),
        ("单位矩阵的主对角线元素是什么？", "全为 1，其他元素为 0", ["全为 0，其他元素为 1", "所有元素都为 1", "所有元素都为 0"], "单位矩阵的主对角线元素为 1，非主对角线元素为 0。"),
        ("方阵的行列式表示什么？", "由方阵对应的一个标量值", ["一个新的向量", "矩阵的行数", "矩阵的列数"], "行列式是方阵对应的一个标量。"),
        ("二阶行列式的计算公式是什么？", "ad−bc", ["ad+bc", "ab−cd", "a+b+c+d"], "二阶行列式 |a b; c d| 的值为 ad−bc。"),
        ("可逆矩阵必须满足什么条件？", "行列式不等于零", ["行列式等于零", "所有元素都相等", "矩阵必须是零矩阵"], "方阵可逆当且仅当它的行列式不为零。"),
        ("零矩阵的所有元素是什么？", "都等于零", ["都等于一", "主对角线为一", "都大于零"], "零矩阵的每一个元素都为零。"),
        ("向量线性相关意味着什么？", "其中至少一个向量可由其他向量线性表示", ["所有向量长度必须相等", "所有向量都垂直", "向量个数必须为一"], "线性相关表示存在不全为零的系数使向量线性组合为零。"),
        ("矩阵的秩表示什么？", "矩阵中线性无关的行或列的最大个数", ["矩阵元素的总和", "矩阵的行列式值", "矩阵的主对角线长度"], "矩阵的秩等于其行秩或列秩。"),
        ("线性方程组的解是什么？", "同时满足方程组中所有方程的未知数取值", ["只满足第一个方程的取值", "矩阵的行数", "任意一个常数"], "方程组的解必须同时满足其中的全部方程。"),
        ("高斯消元法主要用于什么？", "通过初等行变换求解线性方程组", ["计算圆的面积", "求函数积分", "对数据进行排序"], "高斯消元法通过初等行变换将方程组化为阶梯形式。"),
        ("特征值与特征向量满足什么关系？", "Av=λv，其中 v 是非零向量", ["A+v=λ", "Aλ=v²", "Av=v+λ"], "矩阵 A 的特征向量 v 和特征值 λ 满足 Av=λv。"),
        ("若矩阵的行列式为零，方阵有什么性质？", "它是奇异矩阵且不可逆", ["它一定是单位矩阵", "它一定是对角矩阵", "它一定是正交矩阵"], "行列式为零的方阵不可逆，称为奇异矩阵。"),
    ],
    "计算机科学": [
        ("计算机硬件指什么？", "计算机中可见和可触摸的物理设备", ["操作系统中的命令", "应用程序的源代码", "网络通信协议"], "硬件是计算机系统中的物理组成部分。"),
        ("计算机软件通常分为哪两大类？", "系统软件和应用软件", ["输入软件和输出软件", "内存软件和外存软件", "有线软件和无线软件"], "软件通常分为系统软件和应用软件。"),
        ("CPU 的主要作用是什么？", "执行指令并进行运算和控制", ["永久保存所有文件", "提供网络物理线路", "显示图像的颜色"], "中央处理器负责执行指令、运算和控制计算机工作。"),
        ("操作系统的主要职责是什么？", "管理硬件资源并为程序提供运行环境", ["只负责编辑图片", "只负责连接显示器", "只负责存储网页内容"], "操作系统管理处理器、内存、文件和设备等资源。"),
        ("RAM 通常有什么特点？", "断电后数据通常会丢失", ["断电后数据永久保存", "只能读取不能写入", "只能用于网络传输"], "RAM 是易失性存储器，断电后通常无法保留数据。"),
        ("计算机网络的主要作用是什么？", "使设备能够交换数据和共享资源", ["使所有设备使用同一个操作系统", "自动提高每台设备的内存容量", "把所有文件转换成图片"], "计算机网络连接设备，以便通信和资源共享。"),
        ("网络协议是什么？", "设备通信时共同遵循的规则和约定", ["计算机的物理外壳", "一种存储芯片", "屏幕分辨率标准"], "协议规定通信双方如何格式化、传输和处理数据。"),
        ("IP 地址主要用于什么？", "在网络中标识设备或网络接口", ["测量 CPU 温度", "加密所有本地文件", "确定显示器尺寸"], "IP 地址用于在 IP 网络中识别网络接口。"),
        ("数据库的主要作用是什么？", "有组织地存储、管理和查询数据", ["替代 CPU 执行所有指令", "只用于播放视频", "只用于连接打印机"], "数据库支持结构化的数据存储、管理和检索。"),
        ("DBMS 指什么？", "数据库管理系统", ["动态带宽测量系统", "数字电池管理标准", "分布式浏览器模式"], "DBMS 是用于定义、创建、维护和访问数据库的软件。"),
        ("算法是什么？", "解决问题的一组明确且有限的步骤", ["一种计算机硬件接口", "一张存储芯片", "一种显示器类型"], "算法是解决特定问题的明确步骤或计算过程。"),
        ("二进制使用哪两个数字？", "0 和 1", ["1 和 2", "0 到 9", "A 和 B"], "二进制是以 2 为基数的数制，只使用 0 和 1。"),
        ("人工智能的目标之一是什么？", "构建能够执行通常需要人类智能的任务的系统", ["仅提高显示器亮度", "仅增加硬盘容量", "只替代计算机网络"], "人工智能研究能够执行感知、推理、学习等智能任务的系统。"),
        ("机器学习通常如何改进模型？", "利用数据训练模型以学习规律", ["只依靠随机猜测", "完全不使用数据", "只增加屏幕分辨率"], "机器学习通过数据训练，使模型学习模式并进行预测。"),
        ("信息安全中的身份验证主要用于什么？", "确认用户或系统的身份", ["压缩视频文件", "增加 CPU 核心数", "测量网络电缆长度"], "身份验证用于确认正在访问系统的主体是谁。"),
    ],
    "数据结构": [
        ("数据结构是什么？", "组织和存储数据并支持操作的方式", ["一种显示器接口", "一种编程语言的拼写规则", "一种网络电缆"], "数据结构描述数据之间的组织关系及其操作方式。"),
        ("数组通常有什么存储特点？", "元素按索引顺序存储，通常支持按下标访问", ["只能存储一个元素", "元素必须分散在网络中", "只能从队尾访问"], "数组元素通常按连续存储位置组织，并可通过索引访问。"),
        ("链表的节点通常包含什么？", "数据域和指向其他节点的链接", ["只有数组下标", "只有一个行列式", "只有文件名"], "链表节点通常保存数据以及指向后继或前驱节点的引用。"),
        ("栈遵循什么原则？", "后进先出（LIFO）", ["先进先出（FIFO）", "随机访问", "按优先级自动排序"], "栈最后压入的元素最先弹出。"),
        ("队列遵循什么原则？", "先进先出（FIFO）", ["后进先出（LIFO）", "随机删除", "按元素大小访问"], "队列最先进入的元素最先离开。"),
        ("栈的插入操作通常称为什么？", "入栈（push）", ["出队（dequeue）", "遍历（traverse）", "排序（sort）"], "push 将元素放入栈顶。"),
        ("队列的删除操作通常称为什么？", "出队（dequeue）", ["入栈（push）", "压缩（compress）", "递归（recurse）"], "dequeue 从队列前端移除元素。"),
        ("树结构中的根节点是什么？", "没有父节点的起始节点", ["一定是叶子节点", "拥有最多两个兄弟的节点", "没有任何子节点的节点"], "根节点是树中没有父节点的节点。"),
        ("二叉树中每个节点最多有多少个子节点？", "两个", ["一个", "三个", "没有限制"], "二叉树的每个节点最多有左、右两个子节点。"),
        ("二叉搜索树通常满足什么性质？", "左子树键值小于节点，右子树键值大于节点", ["所有节点都相等", "左子树必须为空", "右子树键值一定更小"], "二叉搜索树按键值大小组织左右子树。"),
        ("图通常由什么组成？", "顶点和边", ["行和列", "根和叶片 בלבד", "键和值 בלבד"], "图由顶点（节点）和连接顶点的边组成。"),
        ("邻接矩阵用于表示什么？", "图中顶点之间是否存在边及其权值", ["栈中元素的入栈时间", "树的叶节点颜色", "数组的内存地址 בלבד"], "邻接矩阵用矩阵元素表示顶点对之间的连接关系。"),
        ("深度优先搜索（DFS）的典型思想是什么？", "沿一条路径尽可能深入后再回溯", ["每次只访问权值最大的顶点", "始终按层访问所有节点", "随机选择节点且不记录访问状态"], "DFS 会沿当前路径深入，无法继续时回溯。"),
        ("广度优先搜索（BFS）通常使用什么辅助结构？", "队列", ["栈 בלבד", "堆栈和递归 בלבד", "哈希函数 בלבד"], "BFS 按层访问节点，通常使用队列保存待访问节点。"),
        ("二分查找通常要求数据满足什么条件？", "数据已经按顺序排列", ["数据必须全部相同", "数据必须是图结构", "数据必须没有任何元素"], "二分查找通过比较中间元素缩小范围，通常要求有序数据。"),
    ],
    "程序设计": [
        ("程序中的变量是什么？", "用于引用或保存数据值的名称", ["一种显示设备", "一种网络协议", "程序运行时的错误信息"], "变量用于在程序中保存或引用数据。"),
        ("整数类型通常用于表示什么？", "没有小数部分的整数值", ["只能表示文字", "只能表示真或假", "只能表示图像"], "整数类型用于表示整数数值。"),
        ("字符串通常用于表示什么？", "文本字符序列", ["只能表示整数", "只能表示逻辑真值", "只能表示文件夹"], "字符串是由字符组成的文本数据。"),
        ("布尔类型通常有哪些值？", "True 和 False", ["0 到 9", "仅有 None", "任意字符串"], "布尔类型表示逻辑真假，常见值为 True 和 False。"),
        ("if 语句的主要用途是什么？", "根据条件决定是否执行某个代码分支", ["重复执行固定次数", "定义数据库表", "创建网络连接"], "if 根据条件表达式的真假选择执行分支。"),
        ("for 循环通常用于什么？", "遍历序列或按迭代规则重复执行代码", ["只定义一个变量", "立即结束程序", "声明类的继承关系"], "for 循环常用于逐项遍历可迭代对象。"),
        ("while 循环何时继续执行？", "只要循环条件为真就继续执行", ["只要循环条件为假就继续", "无论条件如何只执行一次", "只有定义函数时执行"], "while 循环会在条件为真时重复执行循环体。"),
        ("函数的主要作用是什么？", "封装可重复调用的代码逻辑", ["只用于保存图片", "只用于声明变量类型", "只用于关闭计算机"], "函数将一段逻辑封装起来，以便复用和组织程序。"),
        ("函数的参数通常是什么？", "调用函数时传入或由函数接收的数据", ["程序的运行结果文件", "循环结束标志 בלבד", "计算机的硬件端口"], "参数为函数提供执行所需的数据。"),
        ("Python 中 return 的作用是什么？", "结束函数执行并返回一个值（如有）", ["开始一个循环", "导入模块", "创建一个类"], "return 将控制权交回调用者，并可返回结果。"),
        ("Python 列表（list）有什么特点？", "有序且可变，可以保存多个元素", ["必须只保存一个整数", "创建后不能修改", "只能保存键值对"], "列表是有序、可变的序列类型。"),
        ("Python 字典（dict）如何组织数据？", "以键值对形式存储数据", ["只按位置存储字符", "只保存一个布尔值", "按树的边存储数据"], "字典通过键映射到对应的值。"),
        ("Python 元组（tuple）通常有什么特点？", "有序且不可变", ["无序且总能修改", "只能保存数字", "只能用于循环"], "元组是有序的不可变序列。"),
        ("异常处理通常使用哪些关键字？", "try 和 except", ["for 和 while", "class 和 return", "import 和 from"], "try/except 用于捕获并处理运行时异常。"),
        ("递归函数是什么？", "在函数执行过程中直接或间接调用自身的函数", ["永远不调用其他函数的函数", "只能运行一次的循环", "只用于创建列表的语句"], "递归通过函数调用自身来处理可分解的子问题。"),
    ],
    "经济学": [
        ("经济学研究的核心问题之一是什么？", "如何在资源稀缺条件下进行选择", ["如何消除所有需求", "如何让资源无限增加", "如何只研究几何图形"], "经济学研究稀缺资源如何配置以及人们如何作出选择。"),
        ("机会成本是什么？", "选择某方案时放弃的最佳替代方案的价值", ["商品的全部销售收入", "生产过程中的固定设备数量", "政府收取的全部税款"], "机会成本是作出选择时放弃的最佳替代选择的价值。"),
        ("需求通常指什么？", "消费者在不同价格下愿意且能够购买的数量关系", ["企业在不同价格下愿意生产的数量", "政府的税收总额", "市场中货币的总量"], "需求描述消费者在不同价格水平下愿意并能够购买的数量。"),
        ("在其他条件不变时，需求定律通常说明什么？", "价格上升，需求量下降", ["价格上升，需求量上升", "价格变化不影响需求量", "需求量总是等于供给量"], "需求定律通常描述价格与需求量之间的反向关系。"),
        ("供给通常指什么？", "生产者在不同价格下愿意且能够提供的数量关系", ["消费者愿意购买的数量", "家庭储蓄总额", "市场中的失业人数"], "供给描述生产者在不同价格水平下愿意并能够出售的数量。"),
        ("在其他条件不变时，供给定律通常说明什么？", "价格上升，供给量上升", ["价格上升，供给量下降", "价格变化与供给量无关", "供给量永远固定"], "供给定律通常描述价格与供给量之间的正向关系。"),
        ("市场均衡价格是什么？", "需求量等于供给量时的价格", ["需求量为零时的价格", "政府规定的所有商品统一价格", "生产成本最高时的价格"], "市场均衡发生在供给量与需求量相等的位置。"),
        ("当市场价格低于均衡价格时，通常会出现什么？", "超额需求（短缺）", ["超额供给（过剩）", "需求和供给都为零", "市场一定立即关闭"], "低于均衡价格时，需求量通常大于供给量。"),
        ("需求价格弹性衡量什么？", "需求量对价格变化的敏感程度", ["供给量对人口变化的敏感程度", "企业利润的绝对大小", "货币发行总量"], "需求价格弹性衡量价格变化引起需求量变化的相对程度。"),
        ("边际成本是什么？", "增加一单位产量所增加的总成本", ["全部产量的总收入", "商品的市场需求量", "企业过去的沉没成本"], "边际成本表示多生产一单位产品带来的额外成本。"),
        ("边际收益是什么？", "增加销售一单位产品带来的额外收入", ["生产一单位产品增加的额外成本", "企业全部固定成本", "消费者的总支出"], "边际收益是增加一单位销售所带来的额外收入。"),
        ("国内生产总值（GDP）通常衡量什么？", "一定时期内一国境内最终产品和服务的市场价值", ["一个国家所有居民的家庭储蓄", "政府债务的总额", "全国所有商品的库存数量"], "GDP 衡量一定时期内境内生产的最终产品和服务的市场价值。"),
        ("通货膨胀通常指什么？", "总体价格水平持续上升", ["总体价格水平持续下降", "失业人数必然为零", "所有商品价格永远不变"], "通货膨胀通常指总体价格水平持续上涨。"),
        ("财政政策主要通过什么实施？", "政府支出和税收", ["中央银行买卖外汇 בלבד", "企业产品设计", "家庭消费偏好"], "财政政策主要通过政府支出和税收影响总需求和经济活动。"),
        ("货币政策通常由哪个机构实施？", "中央银行", ["普通家庭", "单个零售商", "学校教务处"], "货币政策通常由中央银行通过利率、货币供给等工具实施。"),
    ],
})


# ---------------------- Text processing ---------------------

def clean_text(text: str) -> str:
    text = (text or "").replace("\x00", " ").replace("\r", "\n")
    # Remove repeated headers/footers from the prepared course PDFs.
    text = re.sub(r"知学\s*AI\s*[·•]\s*数学专题资料库\s*中文测试材料", "", text)
    text = re.sub(r"数学专题学习材料\s*[·•]\s*测试文件\s*\d+", "", text)
    text = re.sub(r"说明：本资料为原创测试学习材料[^\n]*", "", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    # Remove spaces inserted between Chinese characters by PDF extraction.
    text = re.sub(r"(?<=[\u4e00-\u9fff]) +(?=[\u4e00-\u9fff])", "", text)
    return text.strip()


def split_sentences(text: str) -> List[str]:
    text = clean_text(text)
    if not text:
        return []
    raw_parts = re.split(r"(?<=[。！？；])|(?<=[.!?])\s+|\n+", text)
    result, seen = [], set()
    for part in raw_parts:
        s = re.sub(r"^\s*[一二三四五六七八九十\d]+[、.．）)]\s*", "", part.strip())
        s = re.sub(r"^(?:例题\s*\d*[：:]?|思路[：:]?|结果[：:]?)\s*", "", s)
        if len(s) < 8 or s in seen:
            continue
        if re.fullmatch(r"[\d\W_]+", s):
            continue
        seen.add(s)
        result.append(s)
    return result


def detect_subject(text: str) -> str:
    source = (text or "").lower()
    scores = {}
    for subject, words in SUBJECT_KEYWORDS.items():
        score = 0
        for word in words:
            w = word.lower()
            if w and w in source:
                score += 1
                if len(w) >= 4:
                    score += 1
        scores[subject] = score
    if not scores or max(scores.values()) == 0:
        return "其他课程"
    # Give more specific math topics precedence over broad categories.
    return max(scores, key=scores.get)


def chinese_ngrams(text: str) -> set:
    compact = re.sub(r"[^\u4e00-\u9fffA-Za-z0-9]", "", text or "")
    terms = set()
    for size in (2, 3, 4):
        for i in range(max(0, len(compact) - size + 1)):
            terms.add(compact[i:i + size].lower())
    return terms


def retrieve_context(text: str, query: str, k: int = 6) -> List[str]:
    sentences = split_sentences(text)
    if not sentences:
        return []
    q_terms = chinese_ngrams(query)
    q_compact = re.sub(r"\s+", "", query or "").lower()
    scored = []
    for i, sentence in enumerate(sentences):
        s_terms = chinese_ngrams(sentence)
        score = len(q_terms & s_terms)
        for token in re.findall(r"[A-Za-z]{2,}|\d+", q_compact):
            if token in sentence.lower():
                score += 2
        for word in re.findall(r"[\u4e00-\u9fff]{2,}", q_compact):
            if len(word) >= 2 and word in sentence:
                score += min(len(word), 5)
        if score:
            scored.append((score, i, sentence))
    scored.sort(key=lambda x: (-x[0], x[1]))
    selected = sorted(scored[:k], key=lambda x: x[1])
    return [x[2] for x in selected]


def extract_formula_lines(text: str) -> List[str]:
    lines = []
    for line in (text or "").splitlines():
        s = line.strip()
        if len(s) >= 3 and re.search(r"[=＝]", s) and re.search(r"[A-Za-z\u4e00-\u9fff]", s):
            if s not in lines:
                lines.append(s)
    return lines[:40]


def split_document_sources(text: str) -> Dict[str, str]:
    """Split the combined text back into its original uploaded PDF sections."""
    matches = list(re.finditer(r"【资料文件：([^】]+)】", text or ""))
    if not matches:
        return {"全部资料": clean_text(text)} if (text or "").strip() else {}
    result = {}
    for i, match in enumerate(matches):
        start = match.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        name = match.group(1).strip() or f"资料 {i + 1}"
        result[name] = clean_text(text[start:end])
    return {name: body for name, body in result.items() if body.strip()}


def call_ollama(prompt: str, model: str = "qwen2.5:3b", timeout: int = 180, json_format=False) -> str:
    """Call the local Ollama server; no external/cloud API is used."""
    payload = {
        "model": (model or "qwen2.5:3b").strip(),
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0.2, "num_ctx": 8192},
    }
    if json_format:
        payload["format"] = "json"
    request = urllib.request.Request(
        "http://127.0.0.1:11434/api/generate",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            body = json.loads(response.read().decode("utf-8"))
        answer = str(body.get("response", "")).strip()
        if not answer:
            raise RuntimeError("Ollama 返回了空回答。")
        return answer
    except urllib.error.URLError as exc:
        raise RuntimeError("无法连接到 Ollama。请确认 Ollama 已启动，并且已下载 qwen2.5:3b 模型。") from exc


def choose_relevant_source(text: str, query: str) -> Tuple[str, str]:
    """Pick the PDF with the strongest lexical match to the user's question."""
    sources = split_document_sources(text)
    if len(sources) <= 1:
        name = next(iter(sources), "Все материалы")
        return name, next(iter(sources.values()), text)
    ranked = []
    for name, body in sources.items():
        hits = retrieve_context(body, query, k=5)
        score = sum(len(chinese_ngrams(query) & chinese_ngrams(hit)) for hit in hits)
        ranked.append((score, name, body, hits))
    ranked.sort(key=lambda item: item[0], reverse=True)
    if not ranked or ranked[0][0] <= 0:
        return "Все материалы", text
    return ranked[0][1], ranked[0][2]


# ------------------------- Math solvers ---------------------

TRANSFORMATIONS = standard_transformations + (
    implicit_multiplication_application,
    convert_xor,
)


def normalize_math_expression(expr: str) -> str:
    supers = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789")
    expr = re.sub(
        r"([0-9a-zA-Z)])([⁰¹²³⁴⁵⁶⁷⁸⁹]+)",
        lambda m: m.group(1) + "**" + m.group(2).translate(supers),
        expr,
    )
    return (
        expr.replace("−", "-").replace("–", "-").replace("×", "*")
        .replace("·", "*").replace("÷", "/").replace("^", "**")
        .replace("X", "x").replace(" ", "")
    )


def safe_parse_expr(expr: str, local_dict: dict):
    expr = normalize_math_expression(expr)
    if not re.fullmatch(r"[0-9xX+\-*/().*]+", expr):
        raise ValueError("Unsupported expression")
    return parse_expr(expr, local_dict=local_dict, transformations=TRANSFORMATIONS)


def solve_derivative(question: str) -> Optional[str]:
    if not any(w in question for w in ["导数", "求导", "微分"]):
        return None
    m = re.search(r"f\s*\(\s*x\s*\)\s*=\s*([0-9xX\s+\-−–*/^().·×⁰¹²³⁴⁵⁶⁷⁸⁹]+)", question, re.I)
    if not m:
        return None
    try:
        x = sp.Symbol("x")
        expr = safe_parse_expr(m.group(1), {"x": x})
        if expr.free_symbols - {x}:
            return None
        expanded = sp.expand(expr)
        derivative = sp.diff(expr, x)
        return (
            "### 第一步：写出原函数\n\n"
            f"$$f(x)={sp.latex(expr)}$$\n\n"
            "### 第二步：使用求导法则\n\n"
            "$$ (x^n)'=nx^{n-1} $$\n\n"
            "### 第三步：计算导数\n\n"
            f"$$f'(x)={sp.latex(derivative)}$$\n\n"
            "### 最终答案\n\n"
            f"$$\\boxed{{f'(x)={sp.latex(derivative)}}}$$"
        )
    except Exception:
        return None


def solve_quadratic(question: str) -> Optional[str]:
    if not any(w in question for w in ["求解", "解方程", "方程的根", "计算方程"]):
        return None
    m = re.search(r"([0-9xX\s+\-−–*/^().·×⁰¹²³⁴⁵⁶⁷⁸⁹]+)\s*=\s*0", question, re.I)
    if not m:
        return None
    try:
        x = sp.Symbol("x")
        expr = safe_parse_expr(m.group(1), {"x": x})
        poly = sp.Poly(sp.expand(expr), x)
        if poly.degree() != 2:
            return None
        a, b, c = poly.all_coeffs()
        delta = sp.simplify(b**2 - 4*a*c)
        roots = sp.solve(expr, x)
        out = (
            "### 第一步：确定系数\n\n"
            f"$$a={sp.latex(a)},\\quad b={sp.latex(b)},\\quad c={sp.latex(c)}$$\n\n"
            "### 第二步：计算判别式\n\n"
            f"$$\\Delta=b^2-4ac={sp.latex(delta)}$$\n\n"
        )
        if delta.is_negative:
            return out + "因为判别式小于零，所以方程没有实数根。"
        root_text = r",\quad ".join(f"x_{{{i+1}}}={sp.latex(r)}" for i, r in enumerate(roots))
        return out + "### 最终答案\n\n" + f"$$\\boxed{{{root_text}}}$$"
    except Exception:
        return None


def solve_power_equation(question: str) -> Optional[str]:
    q = re.sub(r"\s+", "", question or "").replace("−", "-").replace("×", "*")
    q = normalize_math_expression(q)
    # Unknown in exponent: a^x=b
    m = re.search(r"(\d+(?:\.\d+)?)\*\*x=([+-]?\d+(?:\.\d+)?)", q)
    if m:
        try:
            base, rhs = sp.Rational(m.group(1)), sp.Rational(m.group(2))
            if base <= 0 or base == 1 or rhs <= 0:
                return None
            sol = sp.simplify(sp.log(rhs) / sp.log(base))
            return (
                f"原方程：$$ {sp.latex(base)}^x={sp.latex(rhs)} $$\n\n"
                "两边取自然对数：\n\n"
                f"$$x\\ln({sp.latex(base)})=\\ln({sp.latex(rhs)})$$\n\n"
                f"$$x=\\frac{{\\ln({sp.latex(rhs)})}}{{\\ln({sp.latex(base)})}}={sp.latex(sol)}$$\n\n"
                f"最终答案：$$\\boxed{{x={sp.latex(sol)}}}$$"
            )
        except Exception:
            return None
    # Unknown in base: x^n=b
    m = re.search(r"x\*\*(\d+)=([+-]?\d+(?:\.\d+)?)", q)
    if m:
        try:
            n, rhs = int(m.group(1)), sp.Rational(m.group(2))
            if n < 1:
                return None
            if n % 2:
                roots = [sp.real_root(rhs, n)]
            elif rhs < 0:
                return "因为偶次方的结果不能为负数，所以该方程没有实数解。"
            elif rhs == 0:
                roots = [sp.Integer(0)]
            else:
                roots = [-sp.root(rhs, n), sp.root(rhs, n)]
            root_text = r",\quad ".join(f"x_{{{i+1}}}={sp.latex(r)}" for i, r in enumerate(roots))
            return (
                f"原方程：$$x^{n}={sp.latex(rhs)}$$\n\n"
                f"两边开 {n} 次方：\n\n"
                f"$$\\boxed{{{root_text}}}$$"
            )
        except Exception:
            return None
    return None


def solve_distance(question: str) -> Optional[str]:
    if not any(w in question for w in ["两点之间的距离", "两点间距离", "计算距离", "距离是多少"]):
        return None
    pts = re.findall(r"[A-Za-z]\s*\(\s*(-?\d+(?:\.\d+)?)\s*[,，]\s*(-?\d+(?:\.\d+)?)\s*\)", question)
    if len(pts) < 2:
        return None
    try:
        x1, y1 = map(sp.Rational, pts[0])
        x2, y2 = map(sp.Rational, pts[1])
        dx2, dy2 = (x2-x1)**2, (y2-y1)**2
        d = sp.simplify(sp.sqrt(dx2 + dy2))
        return (
            f"两点坐标：$$A({x1},{y1}),\\quad B({x2},{y2})$$\n\n"
            "使用两点间距离公式：\n\n"
            "$$d=\\sqrt{(x_2-x_1)^2+(y_2-y_1)^2}$$\n\n"
            f"$$d=\\sqrt{{{sp.latex(dx2)}+{sp.latex(dy2)}}}"
            f"=\\sqrt{{{sp.latex(dx2+dy2)}}}={sp.latex(d)}$$\n\n"
            f"最终答案：$$\\boxed{{d={sp.latex(d)}}}$$"
        )
    except Exception:
        return None


def solve_logarithms(question: str) -> Optional[str]:
    if not re.search(r"log|对数", question, re.I):
        return None
    q = question.translate(str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789"))
    matches = list(re.finditer(r"log\s*_?\s*(\d+)\s*\(\s*(\d+(?:\.\d+)?)\s*\)", q, re.I))
    if not matches:
        return None
    try:
        vals, steps = [], []
        for m in matches:
            base, arg = sp.Rational(m.group(1)), sp.Rational(m.group(2))
            if base <= 0 or base == 1 or arg <= 0:
                return None
            value = sp.simplify(sp.log(arg, base))
            vals.append(value)
            steps.append(f"$$\\log_{{{base}}}({arg})={sp.latex(value)}$$")
        result = vals[0]
        for i in range(1, len(vals)):
            gap = q[matches[i-1].end():matches[i].start()]
            if "-" in gap or "−" in gap:
                result -= vals[i]
            elif "/" in gap:
                result /= vals[i]
            elif "*" in gap or "×" in gap:
                result *= vals[i]
            else:
                result += vals[i]
        return (
            "根据对数的定义：\n\n" + "\n\n".join(steps)
            + "\n\n合并计算：\n\n"
            + f"$$={sp.latex(sp.simplify(result))}$$\n\n"
            + f"最终答案：$$\\boxed{{{sp.latex(sp.simplify(result))}}}$$"
        )
    except Exception:
        return None


def solve_physics_question(question: str) -> Optional[str]:
    """Solve selected introductory mechanics word problems from the physics PDF."""
    q = re.sub(r"\s+", " ", question or "").strip()

    def number_after(patterns: List[str]) -> Optional[sp.Rational]:
        for pattern in patterns:
            match = re.search(pattern, q, re.I)
            if match:
                try:
                    return sp.Rational(match.group(1))
                except Exception:
                    continue
        return None

    # 1) Uniformly accelerated straight-line motion: final speed and displacement.
    is_kinematics = any(term in q for term in ["匀加速直线运动", "匀变速直线运动"]) and any(
        term in q for term in ["末速度", "位移", "速度和位移", "求速度"]
    )
    if is_kinematics:
        acceleration = number_after([
            r"加速度(?:大小)?\s*(?:为|是|等于|=)\s*([-+]?\d+(?:\.\d+)?)",
            r"\ba\s*=\s*([-+]?\d+(?:\.\d+)?)",
        ])
        time_value = number_after([
            r"(?:运动时间|经过时间|时间)\s*(?:为|是|等于|=)\s*([-+]?\d+(?:\.\d+)?)\s*(?:秒|s)?",
            r"\bt\s*=\s*([-+]?\d+(?:\.\d+)?)",
        ])
        if "从静止" in q or "初始静止" in q or "静止开始" in q:
            initial_speed = sp.Integer(0)
        else:
            initial_speed = number_after([
                r"(?:初速度|初始速度|v_?0)\s*(?:为|是|等于|=)\s*([-+]?\d+(?:\.\d+)?)",
            ])
        if acceleration is not None and time_value is not None and initial_speed is not None:
            final_speed = sp.simplify(initial_speed + acceleration * time_value)
            displacement = sp.simplify(initial_speed * time_value + sp.Rational(1, 2) * acceleration * time_value**2)
            return (
                "### 第一步：整理已知条件\n\n"
                f"$$v_0={sp.latex(initial_speed)}\\,\\text{{m/s}},\\quad "
                f"a={sp.latex(acceleration)}\\,\\text{{m/s}}^2,\\quad "
                f"t={sp.latex(time_value)}\\,\\text{{s}}$$\n\n"
                "### 第二步：计算末速度\n\n"
                "匀变速直线运动的速度公式：\n\n"
                "$$v=v_0+at$$\n\n"
                f"$$v={sp.latex(initial_speed)}+{sp.latex(acceleration)}\\times{sp.latex(time_value)}"
                f"={sp.latex(final_speed)}\\,\\text{{m/s}}$$\n\n"
                "### 第三步：计算位移\n\n"
                "位移公式：\n\n"
                "$$s=v_0t+\\frac12at^2$$\n\n"
                f"$$s={sp.latex(initial_speed)}\\times{sp.latex(time_value)}"
                f"+\\frac12\\times{sp.latex(acceleration)}\\times{sp.latex(time_value)}^2"
                f"={sp.latex(displacement)}\\,\\text{{m}}$$\n\n"
                "### 最终答案\n\n"
                f"$$\\boxed{{v={sp.latex(final_speed)}\\,\\text{{m/s}},\\quad "
                f"s={sp.latex(displacement)}\\,\\text{{m}}}}$$"
            )

    # 2) Newton's second law: acceleration from net force and mass.
    if "牛顿第二定律" in q or ("合力" in q and "加速度" in q):
        mass = number_after([
            r"质量\s*(?:为|是|等于|=)\s*([-+]?\d+(?:\.\d+)?)\s*(?:kg|千克)?",
            r"m\s*=\s*([-+]?\d+(?:\.\d+)?)",
        ])
        force = number_after([
            r"合力[^0-9+\-]*([-+]?\d+(?:\.\d+)?)\s*(?:N|牛顿)",
            r"([-+]?\d+(?:\.\d+)?)\s*(?:N|牛顿)\s*(?:的)?合力",
            r"(?:力|F)\s*(?:为|是|等于|=)\s*([-+]?\d+(?:\.\d+)?)\s*(?:N|牛顿)?",
            r"F\s*=\s*([-+]?\d+(?:\.\d+)?)",
        ])
        if mass is not None and force is not None and mass != 0:
            acceleration = sp.simplify(force / mass)
            return (
                "根据牛顿第二定律：\n\n"
                "$$F_{\\text{合}}=ma$$\n\n"
                f"已知：$$F_{{\\text{{合}}}}={sp.latex(force)}\\,\\text{{N}},\\quad m={sp.latex(mass)}\\,\\text{{kg}}$$\n\n"
                "因此：\n\n"
                f"$$a=\\frac{{F_{{\\text{{合}}}}}}{{m}}=\\frac{{{sp.latex(force)}}}{{{sp.latex(mass)}}}"
                f"={sp.latex(acceleration)}\\,\\text{{m/s}}^2$$\n\n"
                f"最终答案：$$\\boxed{{a={sp.latex(acceleration)}\\,\\text{{m/s}}^2}}$$"
            )

    # 3) Kinetic energy from mass and speed.
    if "动能" in q:
        mass = number_after([
            r"质量\s*(?:为|是|等于|=)\s*([-+]?\d+(?:\.\d+)?)\s*(?:kg|千克)?",
            r"m\s*=\s*([-+]?\d+(?:\.\d+)?)",
        ])
        speed = number_after([
            r"速度\s*(?:为|是|等于|=)\s*([-+]?\d+(?:\.\d+)?)\s*(?:m/s)?",
            r"以\s*([-+]?\d+(?:\.\d+)?)\s*(?:m/s)?\s*的速度",
            r"v\s*=\s*([-+]?\d+(?:\.\d+)?)",
        ])
        if mass is not None and speed is not None:
            kinetic = sp.simplify(sp.Rational(1, 2) * mass * speed**2)
            return (
                "动能公式：\n\n"
                "$$E_k=\\frac12mv^2$$\n\n"
                f"代入已知量：$$E_k=\\frac12\\times{sp.latex(mass)}\\times{sp.latex(speed)}^2"
                f"={sp.latex(kinetic)}\\,\\text{{J}}$$\n\n"
                f"最终答案：$$\\boxed{{E_k={sp.latex(kinetic)}\\,\\text{{J}}}}$$"
            )

    return None


def format_math_markdown(text: str) -> str:
    """Convert common square-bracketed model equations into Streamlit LaTeX."""
    if not text:
        return text

    def replace_equation(match):
        expression = match.group(1).strip()
        # Only convert bracket groups that look like equations, not ordinary prose.
        if "=" in expression and re.search(r"[A-Za-z0-9_\\^+*/-]", expression):
            return "\n\n$$\n" + expression + "\n$$\n\n"
        return match.group(0)

    text = re.sub(r"\[([^\[\]\n]{2,240})\]", replace_equation, text)
    # Collapse excessive blank lines introduced by model formatting.
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def local_answer(question: str, document_text: str) -> str:
    # Deterministic solvers handle supported calculation questions first.
    for solver in (solve_physics_question, solve_derivative, solve_quadratic, solve_power_equation, solve_logarithms, solve_distance):
        result = solver(question)
        if result:
            return result

    source_name, source_text = choose_relevant_source(document_text, question)
    hits = retrieve_context(source_text, question, k=8)
    if not hits:
        return "在已上传的学习资料中没有找到足够相关的内容。请补充问题或选择相关 PDF。"

    context = "\n".join(f"- {item}" for item in hits)
    prompt = f"""Ты — внимательный преподаватель университета и помощник по учебным материалам.
Отвечай на языке вопроса (если вопрос на китайском — отвечай на китайском).
Используй приведённые фрагменты учебника как основной источник. Не выдавай числа из примеров учебника за числа из нового условия пользователя.
Если пользователь задаёт новую задачу с числами, решай именно её, а не пересказывай похожий пример из учебника.
Объясняй формулы и каждое важное обозначение. Для вычислительной задачи покажи исходные данные, формулу, подстановку, вычисления и итог.
Если сведений в фрагментах недостаточно, честно укажи это и отдели общие знания от содержания учебника.
Пиши связный, структурированный ответ; не возвращай просто список найденных фрагментов.

Источник: {source_name}
Вопрос пользователя:
{question}

Релевантные фрагменты учебника:
{context}

Подготовь полный учебный ответ."""
    try:
        answer = call_ollama(prompt)
        return f"**参考资料：** {source_name}\n\n{format_math_markdown(answer)}"
    except Exception as exc:
        # Keep the application usable without Ollama, but make the limitation clear.
        return (
            f"本地模型暂时无法生成完整回答（{exc}）。\n\n"
            f"**从《{source_name}》中检索到的相关内容：**\n\n" +
            "\n\n".join(f"{i+1}. {item}" for i, item in enumerate(hits))
        )


# --------------------------- Summary -----------------------

def extract_sections(text: str) -> Dict[str, str]:
    cleaned = clean_text(text)
    # Normalize known Chinese section headings.
    matches = []
    for label, variants in SECTION_MARKERS:
        for marker in variants:
            pos = cleaned.find(marker)
            if pos >= 0:
                matches.append((pos, label, marker))
                break
    matches.sort(key=lambda x: x[0])
    sections = {}
    for i, (pos, label, marker) in enumerate(matches):
        start = pos + len(marker)
        end = matches[i+1][0] if i + 1 < len(matches) else len(cleaned)
        sections[label] = cleaned[start:end].strip(" ：:、\n")
    return sections


def format_bullets(text: str, limit: Optional[int] = None) -> str:
    items = split_sentences(text)
    if not items:
        # preserve formula lines and short structured text
        items = [x.strip() for x in text.splitlines() if x.strip()]
    if limit:
        items = items[:limit]
    return "\n".join(f"- {item}" for item in items if item)


def local_summary(text: str, style: str) -> str:
    sections = extract_sections(text)
    formulas = extract_formula_lines(text)
    fallback_sentences = split_sentences(text)
    result = []

    if style == "简明摘要":
        core = sections.get("核心知识与公式", "")
        if not core:
            core = "\n".join(fallback_sentences[:8])
        result.append("## 核心摘要\n\n" + format_bullets(core, 8))
        if formulas:
            result.append("## 重点公式\n\n" + "\n\n".join(f"`{f}`" for f in formulas[:8]))

    elif style == "关键概念与定义":
        core = sections.get("核心知识与公式", "") or "\n".join(fallback_sentences[:15])
        result.append("## 核心概念与定义\n\n" + format_bullets(core, 18))
        if formulas:
            result.append("## 相关公式\n\n" + "\n\n".join(f"`{f}`" for f in formulas[:15]))

    else:
        title_map = [
            ("学习目标", "## 学习目标"),
            ("核心知识与公式", "## 核心知识与公式"),
            ("例题与解题思路", "## 例题与解题思路"),
            ("自我检查", "## 自我检查"),
            ("重要关键词", "## 重要关键词"),
        ]
        for key, title in title_map:
            body = sections.get(key, "")
            if body:
                result.append(title + "\n\n" + format_bullets(body, 30))
        if not result:
            result.append("## 资料重点\n\n" + format_bullets("\n".join(fallback_sentences[:25])))
        if formulas and not sections.get("核心知识与公式"):
            result.append("## 识别到的公式\n\n" + "\n\n".join(f"`{f}`" for f in formulas[:20]))

    if not result:
        return "未能从资料中提取足够的重点内容。请确认 PDF 中包含可复制的文字，而不是只有扫描图片。"
    return "\n\n---\n\n".join(result)


def generate_study_summary(text: str, style: str, model: str = "qwen2.5:3b") -> str:
    """Create a coherent summary with Qwen; fall back to deterministic extraction."""
    source_map = split_document_sources(text)
    if len(source_map) > 1:
        source_text = "\n\n".join(f"【文件：{name}】\n{body}" for name, body in source_map.items())
    else:
        source_text = text
    excerpt = source_text[:24000]
    prompt = f"""你是一名大学课程助教。请根据下面的 PDF 学习资料，生成一份中文{style}。
要求：结构清晰、内容连贯；完整保留重要公式、上下标、条件和单位；解释公式中的符号；保留并讲解资料中的例题；不要把页眉页脚或文件名当作知识点；不要编造资料没有提供的事实。若资料中有多个文件，请分别标明来源并分开整理不同章节，不要混淆学科。

学习资料：
{excerpt}

请直接输出可供学生复习的完整内容，使用 Markdown 和 LaTeX 数学公式。"""
    try:
        return call_ollama(prompt, model=model, timeout=240)
    except Exception:
        return local_summary(text, style) + "\n\n---\n\n> 注：本次未能连接 Ollama，以上为本地规则生成的提纲版本。"


# --------------------- Offline question maker ----------------

FALSE_PAIRS = [
    ("大于", "小于"), ("小于", "大于"), ("增加", "减少"), ("减少", "增加"),
    ("相等", "不相等"), ("平行", "垂直"), ("正比", "反比"), ("连续", "不连续"),
    ("收敛", "发散"), ("非零", "为零"), ("非负", "为负"), ("等于", "不等于"),
    ("相同", "不同"), ("最大", "最小"), ("相加", "相减"), ("乘积", "商"),
    ("三分之一", "二分之一"), ("平方", "立方"), ("有理数", "无理数"),
]



def make_false_variants(
    sentence: str,
    other_facts: Optional[List[str]] = None
) -> List[str]:
    """Create incorrect options without mixing unrelated concepts."""

    variants = []

    # Only use controlled substitutions within the same statement.
    for a, b in FALSE_PAIRS:
        if a in sentence:
            candidate = sentence.replace(a, b, 1)

            if candidate != sentence and candidate not in variants:
                variants.append(candidate)

        if len(variants) >= 3:
            break

    # Formula-specific substitutions.
    if len(variants) < 3 and "=" in sentence:
        replacements = [
            ("+", "-"),
            ("-", "+"),
            ("²", "³"),
            ("³", "²"),
            ("1/2", "1/3"),
            ("1/3", "1/2"),
            ("180", "90"),
            ("360", "180"),
        ]

        for old, new in replacements:
            if old in sentence:
                candidate = sentence.replace(old, new, 1)

                if candidate != sentence and candidate not in variants:
                    variants.append(candidate)

            if len(variants) >= 3:
                break

    # Do not fill missing options with unrelated facts.
    return variants[:3]



def infer_concept(sentence: str) -> str:
    """Extract a concise concept label from a knowledge statement."""

    s = clean_text(sentence).strip()

    if not s:
        return "本节知识点"

    # Prefer an explicit label before a Chinese colon.
    if "：" in s or ":" in s:
        left = re.split(r"[：:]", s, maxsplit=1)[0].strip()

        if 2 <= len(left) <= 24:
            return left

    # Find common definition structures.
    markers = [
        "是指",
        "是描述",
        "是表示",
        "是",
        "指",
        "称为",
        "表示",
        "包括",
        "分为",
        "等于",
        "为",
    ]

    for marker in markers:
        pos = s.find(marker)

        if 2 <= pos <= 24:
            candidate = s[:pos].strip(" ，,：:；;。")

            if 2 <= len(candidate) <= 18:
                return candidate

    # Use the first meaningful clause.
    first = re.split(r"[，,：:；;。]", s)[0].strip()

    if 2 <= len(first) <= 18:
        return first

    return s[:18].strip() or "本节知识点"


def _get_core_text(text: str) -> str:
    sections = extract_sections(text)
    core = sections.get("核心知识与公式", "")
    if core and len(core) > 80:
        return core
    return text or ""



def generate_local_questions(
    text: str,
    count: int,
    level: str,
    subject: Optional[str] = None
) -> Tuple[List[dict], int]:
    """Generate questions primarily from uploaded PDF content."""

    if not subject or subject == "自动识别 / 自动选择":
        subject = detect_subject(text)

    # Curated questions are only supplementary.
    curated_bank = CURATED_QUESTION_BANK.get(subject, [])[:]

    core_text = _get_core_text(text)
    facts = split_sentences(core_text)

    filtered = []
    seen_facts = set()

    skip_phrases = [
        "测试文件", "测试材料", "重要关键词", "学习目标", "自我检查",
        "知学AI", "说明：本资料", "原创测试学习材料", "用于检查",
        "本资料为", "测试用PDF", "课程学习材料", "关键词",
    ]

    for fact in facts:
        fact = fact.strip()

        if len(fact) < 10 or len(fact) > 220:
            continue
        if any(x in fact for x in skip_phrases):
            continue
        if any(x in fact for x in ["题目：", "思路：", "结果：", "例题"]):
            continue
        if "=" in fact and not re.search(
            r"[\u4e00-\u9fff]{2,}", fact.split("=", 1)[0]
        ):
            continue
        if re.fullmatch(r"[\W\d_]+", fact):
            continue

        if fact not in seen_facts:
            seen_facts.add(fact)
            filtered.append(fact)

    candidates = []
    seen_questions = set()

    # Generate questions from facts extracted from the uploaded PDF.
    for idx, fact in enumerate(filtered):
        concept = infer_concept(fact)

        other_facts = [
            f for j, f in enumerate(filtered)
            if j != idx and infer_concept(f) != concept
        ]

        variants = make_false_variants(fact, other_facts)

        if len(variants) < 3:
            continue

        if level == "提高":
            question = f"结合本章内容，以下哪一项对“{concept}”的表述最准确？"
        elif level == "中等":
            question = f"根据本章资料，关于“{concept}”的哪项说法正确？"
        else:
            question = f"根据学习资料，关于“{concept}”，以下哪项表述正确？"

        if question in seen_questions:
            question = (
                f"根据学习资料，关于“{concept}”的"
                f"第 {idx + 1} 项知识，哪项表述正确？"
            )

        if question in seen_questions:
            continue

        options = [fact] + variants[:3]
        unique_options = list(dict.fromkeys(options))

        if len(unique_options) != 4:
            continue

        random.shuffle(unique_options)

        candidates.append({
            "question": question,
            "options": unique_options,
            "answer": unique_options.index(fact),
            "explanation": "资料依据：" + fact,
            "source": fact,
        })

        seen_questions.add(question)

   
    
    # Generate formula questions using formulas of the same physical category.
    labelled_formulas = []

    for line in (core_text or "").splitlines():
        line = line.strip()

        if not line or len(line) > 150:
            continue
        if not re.search(r"[=＝]", line):
            continue
        if any(x in line for x in ["题目", "思路", "结果", "例题", "测试"]):
            continue

        parts = re.split(r"[：:]", line, maxsplit=1)

        if len(parts) != 2:
            continue

        label, formula = parts[0].strip(), parts[1].strip()

        if not (2 <= len(label) <= 24 and 2 <= len(formula) <= 100):
            continue

        if not re.search(r"[A-Za-z\u4e00-\u9fff]", formula):
            continue

        item = (label, formula)

        if item not in labelled_formulas:
            labelled_formulas.append(item)

    def formula_category(label: str) -> str:
        name = label.lower()

        categories = {
            "运动学": [
                "速度", "加速度", "位移", "运动", "时间"
            ],
            "力学": [
                "力", "摩擦", "压强", "弹力", "重力"
            ],
            "能量": [
                "动能", "势能", "能量", "功", "功率"
            ],
            "动量": [
                "动量", "冲量"
            ],
            "热学": [
                "热量", "温度", "内能"
            ],
            "电学": [
                "电流", "电压", "电阻", "电功", "电功率"
            ],
        }

        for category, keywords in categories.items():
            if any(word in name for word in keywords):
                return category

        return "其他"

    # Group formulas by category.
    formulas_by_category = {}

    for label, formula in labelled_formulas:
        category = formula_category(label)
        formulas_by_category.setdefault(category, []).append(
            (label, formula)
        )

    for label, formula in labelled_formulas:
        category = formula_category(label)

        # Only use formulas from the same category.
        related_formulas = [
            other_formula
            for other_label, other_formula
            in formulas_by_category.get(category, [])
            if other_formula != formula
        ]

        variants = make_false_variants(formula)

        for other_formula in related_formulas:
            if other_formula not in variants:
                variants.append(other_formula)

            if len(variants) >= 3:
                break

        variants = list(dict.fromkeys(variants))[:3]

        if len(variants) < 3:
            continue

        question = f"根据资料，“{label}”对应的公式是什么？"

        if question in seen_questions:
            continue

        options = list(dict.fromkeys([formula] + variants))

        if len(options) != 4:
            continue

        random.shuffle(options)

        candidates.append({
            "question": question,
            "options": options,
            "answer": options.index(formula),
            "explanation": f"资料中的对应公式：{label}：{formula}",
            "source": formula,
        })

        seen_questions.add(question)

    # Keep PDF-based questions first.
    pdf_question_count = len(candidates)

    # Supplement only if the PDF does not provide enough questions.
    if len(candidates) < count and curated_bank:
        random.shuffle(curated_bank)

        for q_text, correct, distractors, explanation in curated_bank:
            if q_text in seen_questions:
                continue

            correct = str(correct).strip()
            options = [correct] + [
                str(option).strip() for option in distractors
            ]
            options = list(dict.fromkeys(options))

            if len(options) != 4:
                continue

            random.shuffle(options)

            candidates.append({
                "question": q_text,
                "options": options,
                "answer": options.index(correct),
                "explanation": explanation,
                "source": f"补充题库：{subject}",
            })

            seen_questions.add(q_text)

            if len(candidates) >= count:
                break

    random.shuffle(candidates)

    return candidates[:count], len(candidates)




def generate_with_ollama(text: str, count: int, level: str, subject: str, model: str) -> List[dict]:
    """Use an optional local Ollama model. No cloud API key is used."""
    source_excerpt = (text or "")[:18000]
    prompt = f"""
你是一名严谨的大学课程命题教师。请只根据下面的学习资料，为学科“{subject}”生成恰好 {count} 道不重复的四选一题目。
难度：{level}。
要求：每题只有一个正确答案；三个干扰项必须合理但错误；题目不能重复；不要考察资料中没有出现的知识；题目应覆盖不同知识点；不要把目录、页眉、学习目标或“例题/思路/结果”等排版标签当作知识点。
只输出合法 JSON 数组，不要输出 Markdown 代码围栏。每个对象必须包含：question（中文题干）、options（恰好四个字符串选项）、answer（正确选项的 0-3 索引）、explanation（简短中文解析）。

学习资料：
{source_excerpt}
"""
    payload = json.dumps({
        "model": model.strip(),
        "prompt": prompt,
        "stream": False,
        "format": "json",
        "options": {"temperature": 0.25},
    }).encode("utf-8")
    request = urllib.request.Request(
        "http://127.0.0.1:11434/api/generate",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            body = json.loads(response.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        raise RuntimeError("无法连接 Ollama。本地服务可能未启动，或尚未安装模型。") from exc

    raw = body.get("response", "")
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise RuntimeError("本地模型返回的内容不是有效 JSON，请重试或更换模型。") from exc

    if isinstance(parsed, dict):
        if isinstance(parsed.get("questions"), list):
            parsed = parsed["questions"]
        elif all(key in parsed for key in ("question", "options", "answer")):
            parsed = [parsed]
        else:
            # Some model builds wrap the array in a single arbitrary property.
            list_values = [value for value in parsed.values() if isinstance(value, list)]
            parsed = list_values[0] if list_values else []
    if not isinstance(parsed, list):
        raise RuntimeError("本地模型返回的数据结构不正确。")

    validated = []
    seen = set()
    for item in parsed:
        if not isinstance(item, dict):
            continue
        question = str(item.get("question", "")).strip()
        options = item.get("options", [])
        explanation = str(item.get("explanation", "")).strip()
        answer = item.get("answer", None)
        if not question or not isinstance(options, list) or len(options) != 4:
            continue
        options = [str(x).strip() for x in options]
        if len(set(options)) != 4 or any(not x for x in options):
            continue
        try:
            answer = int(answer)
        except (TypeError, ValueError):
            continue
        if answer not in range(4) or question in seen:
            continue
        seen.add(question)
        validated.append({
            "question": question,
            "options": options,
            "answer": answer,
            "explanation": explanation or "请根据学习资料核对该题。",
            "source": "Ollama 本地模型",
        })
        if len(validated) >= count:
            break
    if len(validated) < count:
        raise RuntimeError(f"本地模型只生成并通过校验 {len(validated)} 道题，未达到要求的 {count} 道。请重试或减少题量。")
    return validated


# ------------------------ Streamlit state -------------------

for key, default in {
    "doc_text": "",
    "doc_name": "",
    "doc_pages": 0,
    "chat": [],
    "quiz_questions": [],
    "quiz_submitted": False,
    "quiz_subject": "",
    "course_name": "",
    "last_quiz_count": 0,
    "subject_choice": "自动识别 / 自动选择",
    "course_title": "",
    "last_summary": "",
    "doc_sources": {},
    "quiz_history": [],
}.items():
    if key not in st.session_state:
        st.session_state[key] = default


# --------------------------- Sidebar ------------------------

with st.sidebar:
    st.markdown("<div style='font-size:1.55rem;font-weight:800;letter-spacing:-.04em;'>📚 知学 AI</div>", unsafe_allow_html=True)
    st.caption("智能大学生学习助手 · 本地增强版")
    st.divider()
    st.markdown("**学习空间**")
    st.markdown("📄 资料库  ·  💬 智能问答")
    st.markdown("📝 学习总结  ·  🎯 随堂测验")
    st.divider()
    st.markdown("**本地功能说明**")
    st.caption("无需 OpenAI API Key。PDF 检索、摘要和自动组题均在本地运行。")
    st.caption("问答与学习总结可调用本机 Ollama / Qwen；资料检索和基础计算在本地完成，不使用云端 API。")
    st.divider()
    st.caption("建议：每次大改代码前，先复制一份 app_backup.py。")


# ----------------------------- Header -----------------------

st.markdown(
    """
<div class="hero">
  <div class="hero-pill">LOCAL STUDY WORKSPACE · NO API KEY REQUIRED</div>
  <h1>知学 AI · 智能学习助手</h1>
  <p>
    上传课程资料，提取知识重点，询问课程问题，并生成基于教材的练习题。
  </p>
</div>
    """,
    unsafe_allow_html=True,
)


# ----------------------------- Tabs ------------------------

tabs = st.tabs(["📄 资料库", "💬 智能问答", "📝 学习总结", "🎯 随堂测验"])

with tabs[0]:
    st.markdown('<div class="section-title">建立你的课程资料库</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="info-card"><h3>导入课程 PDF</h3><p>可以一次上传多个 PDF。系统会提取可复制文本，并根据内容建议学科分类。</p></div>',
        unsafe_allow_html=True,
    )
    uploaded_files = st.file_uploader(
        "选择一个或多个 PDF 文件",
        type=["pdf"],
        accept_multiple_files=True,
        help="扫描版 PDF 若没有可复制文字，需要先进行 OCR。",
    )
    col_load, col_clear = st.columns([3, 1])
    with col_load:
        load_clicked = st.button("解析并载入资料", type="primary", use_container_width=True)
    with col_clear:
        clear_clicked = st.button("清空资料", use_container_width=True)

    if clear_clicked:
        st.session_state.doc_text = ""
        st.session_state.doc_sources = {}
        st.session_state.doc_name = ""
        st.session_state.doc_pages = 0
        st.session_state.chat = []
        st.session_state.quiz_questions = []
        st.session_state.quiz_submitted = False
        st.session_state.quiz_history = []
        st.session_state.subject_choice = "自动识别 / 自动选择"
        st.session_state.course_title = ""
        st.session_state.last_summary = ""
        st.rerun()

    if load_clicked:
        if not uploaded_files:
            st.warning("请先选择 PDF 文件。")
        else:
            all_text, total_pages, names, errors = [], 0, [], []
            source_texts = {}
            progress = st.progress(0, text="正在读取 PDF…")
            for i, file in enumerate(uploaded_files):
                try:
                    reader = PdfReader(file)
                    page_texts = [(page.extract_text() or "").strip() for page in reader.pages]
                    extracted = clean_text("\n\n".join(p for p in page_texts if p))
                    if extracted:
                        all_text.append(f"\n\n【资料文件：{file.name}】\n{extracted}")
                        source_texts[file.name] = extracted
                        total_pages += len(reader.pages)
                        names.append(file.name)
                    else:
                        errors.append(f"{file.name}：没有提取到可复制文字")
                except Exception as exc:
                    errors.append(f"{file.name}：{exc}")
                progress.progress((i + 1) / len(uploaded_files), text=f"已处理 {i+1}/{len(uploaded_files)} 个文件")
            progress.empty()
            combined = clean_text("\n\n".join(all_text))
            if combined:
                st.session_state.doc_text = combined
                st.session_state.doc_sources = source_texts
                st.session_state.doc_name = "、".join(names)
                st.session_state.doc_pages = total_pages
                st.session_state.chat = []
                st.session_state.quiz_questions = []
                st.session_state.quiz_submitted = False
                detected = detect_subject(combined)
                st.session_state.detected_subject = detected
                st.session_state.subject_choice = detected
                st.session_state.last_summary = ""
                st.markdown(
                    f'<div class="upload-success"><span class="upload-success-icon">✓</span>'
                    f'<span>资料载入成功：{len(names)} 个文件，{total_pages} 页，约 {len(combined):,} 个字符。系统初步识别为：{detected}。</span></div>',
                    unsafe_allow_html=True,
                )
            else:
                st.error("没有成功提取到文字。若 PDF 是扫描件，请先进行 OCR，再重新上传。")
            for err in errors:
                st.warning(err)

    if st.session_state.doc_text:
        detected_subject = detect_subject(st.session_state.doc_text)
        st.markdown("### 当前课程资料")
        m1, m2, m3 = st.columns(3)
        with m1:
            st.markdown(f'<div class="metric-card"><div class="metric-label">文件</div><div class="metric-value">{len(st.session_state.doc_name.split("、"))}</div></div>', unsafe_allow_html=True)
        with m2:
            st.markdown(f'<div class="metric-card"><div class="metric-label">页数</div><div class="metric-value">{st.session_state.doc_pages}</div></div>', unsafe_allow_html=True)
        with m3:
            st.markdown(f'<div class="metric-card"><div class="metric-label">文本字符</div><div class="metric-value">{len(st.session_state.doc_text):,}</div></div>', unsafe_allow_html=True)
        st.write("")
        st.markdown(f"<span class='status-chip'>自动识别：{detected_subject}</span>", unsafe_allow_html=True)
        current_subject = st.session_state.get("subject_choice", detected_subject)
        if current_subject not in SUBJECTS:
            current_subject = detected_subject
        current_index = SUBJECTS.index(current_subject)
        st.selectbox(
            "课程 / 学科分类（可手动调整）",
            SUBJECTS,
            index=current_index,
            key="subject_choice",
        )
        st.text_input(
            "课程名称 / 章节名称（可选）",
            key="course_title",
            placeholder="例如：大学物理 · 第三章 力学",
        )
        with st.expander("查看已提取的资料文本", expanded=False):
            st.text_area("PDF 文本预览", st.session_state.doc_text[:20000], height=360, disabled=True)


with tabs[1]:
    st.markdown('<div class="section-title">围绕课程资料提问</div>', unsafe_allow_html=True)
    if not st.session_state.doc_text:
        st.info("请先在「资料库」标签中上传并解析 PDF。")
    else:
        qa_sources = st.session_state.get("doc_sources") or split_document_sources(st.session_state.doc_text)
        qa_names = list(qa_sources.keys())
        qa_choice = st.selectbox("选择提问所依据的 PDF", ["自动匹配最相关文件"] + qa_names, key="qa_source_choice")
        qa_document = st.session_state.doc_text if qa_choice == "自动匹配最相关文件" else qa_sources[qa_choice]
        st.caption("问答使用本机 Ollama（Qwen）组织完整解释；支持数学计算器，并优先检索所选 PDF。")
        question = st.text_area(
            "输入你的问题",
            placeholder="例如：请解释本章的核心概念，并给出公式和例子。\n也可以输入：求函数 f(x)=x³−2x²+5x 的导数。",
            height=110,
            key="qa_input",
        )
        if st.button("生成回答", type="primary", key="answer_btn"):
            if not question.strip():
                st.warning("请先输入问题。")
            else:
                with st.spinner("正在分析问题并检索资料…"):
                    answer = local_answer(question, qa_document)
                st.session_state.chat.append((question, answer))
        for q, answer in reversed(st.session_state.chat):
            with st.container(border=True):
                st.markdown("**🙋 问题**")
                st.write(q)
                st.markdown("**🤖 回答**")
                st.markdown(answer)


with tabs[2]:
    st.markdown('<div class="section-title">自动整理复习重点</div>', unsafe_allow_html=True)
    if not st.session_state.doc_text:
        st.info("请先上传并解析 PDF。")
    else:
        summary_sources = st.session_state.get("doc_sources") or split_document_sources(st.session_state.doc_text)
        summary_names = list(summary_sources.keys())
        summary_choice = st.selectbox("总结范围", ["全部 PDF"] + summary_names, key="summary_source_choice")
        summary_document = st.session_state.doc_text if summary_choice == "全部 PDF" else summary_sources[summary_choice]
        summary_style = st.selectbox(
            "总结形式",
            ["考试复习提纲", "章节重点", "关键概念与定义", "简明摘要"],
        )
        if st.button("生成学习总结", type="primary", key="summary_btn"):
            with st.spinner("正在整理课程内容…"):
                summary = generate_study_summary(summary_document, summary_style)
            st.session_state.last_summary = summary
        if st.session_state.get("last_summary"):
            st.markdown(format_math_markdown(st.session_state.last_summary))


with tabs[3]:
    st.markdown('<div class="section-title">生成自测题，检查学习效果</div>', unsafe_allow_html=True)
    if not st.session_state.doc_text:
        st.info("请先上传并解析 PDF。")
    else:
        quiz_sources = st.session_state.get("doc_sources") or split_document_sources(st.session_state.doc_text)
        quiz_names = list(quiz_sources.keys())
        quiz_choice = st.selectbox("测验资料范围", ["全部 PDF"] + quiz_names, key="quiz_source_choice")
        quiz_document = st.session_state.doc_text if quiz_choice == "全部 PDF" else quiz_sources[quiz_choice]
        subject_guess = detect_subject(quiz_document) if quiz_choice != "全部 PDF" else st.session_state.get("subject_choice", detect_subject(st.session_state.doc_text))
        if subject_guess == "自动识别 / 自动选择":
            subject_guess = detect_subject(st.session_state.doc_text)
        col_a, col_b = st.columns([1, 1])
        with col_a:
            count = st.selectbox("题目数量", options=list(range(5, 16)), index=3, format_func=lambda n: f"{n} 道题")
        with col_b:
            level = st.selectbox("难度", ["基础", "中等", "提高"], index=0)
        quiz_mode = st.radio(
            "出题模式",
            ["本地智能组题（无需模型、无需 API）", "Ollama 本地大模型（无需云端 API Key）"],
            horizontal=True,
            help="默认模式直接从 PDF 提取知识点并按模板组题。Ollama 模式需要你先在本机安装 Ollama 并下载模型。",
        )
        ollama_model = "qwen2.5:3b"
        if quiz_mode.startswith("Ollama"):
            ollama_model = st.text_input("Ollama 模型名称", value="qwen2.5:3b", help="填写本机已下载的模型名称，例如 qwen2.5:3b。")
        st.markdown(
            '<div class="info-card"><h3>本地智能出题</h3><p>默认模式不调用云端服务：从 PDF 提取知识点和公式，自动组成选择题。若启用 Ollama，可使用本机语言模型基于教材重新生成题目；两种模式都不需要 OpenAI API Key。</p></div>',
            unsafe_allow_html=True,
        )
        if st.button("生成测验", type="primary", key="quiz_btn"):
            for i in range(30):
                st.session_state.pop(f"quiz_answer_{i}", None)
            try:
                if quiz_mode.startswith("Ollama"):
                    with st.spinner("正在调用本机 Ollama 模型生成新题…"):
                        generated = generate_with_ollama(
                            quiz_document, count, level, subject_guess, ollama_model
                        )
                    available_count = len(generated)
                else:
                    with st.spinner("正在从学习资料中提取知识点并组题…"):
                        generated, available_count = generate_local_questions(
                            quiz_document, count, level, subject_guess
                        )
            except Exception as exc:
                generated, available_count = [], 0
                st.error(f"出题失败：{exc}")
            prior_questions = set(st.session_state.get("quiz_history", []))
            generated = [item for item in generated if item.get("question") not in prior_questions]
            # Balance correct answer positions across the test rather than letting random shuffles cluster.
            target_positions = [i % 4 for i in range(len(generated))]
            random.shuffle(target_positions)
            for item, target in zip(generated, target_positions):
                options = list(item["options"])
                correct = options.pop(int(item["answer"]))
                distractors = options[:]
                random.shuffle(distractors)
                rebuilt = distractors[:]
                rebuilt.insert(target, correct)
                item["options"] = rebuilt
                item["answer"] = target
            st.session_state.quiz_history = list(prior_questions | {item.get("question") for item in generated})
            st.session_state.quiz_questions = generated
            st.session_state.quiz_submitted = False
            st.session_state.last_quiz_count = len(generated)
            st.session_state.quiz_subject = subject_guess
            st.session_state.quiz_pool_count = available_count
            if len(generated) < count:
                st.warning(
                    f"当前资料可用题目约 {available_count} 道；排除本次学习过程中已做过的重复题后，生成 {len(generated)} 道。"
                    "请上传更完整的教材或讲义，避免重复或凭空编造题目。"
                )
            else:
                st.markdown(
                    f"""
                    <div class="upload-success">
                        <span class="upload-success-icon">✓</span>
                        <span>已生成 {len(generated)} 道不同题目，主题识别为：{subject_guess}。</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
    )
                

        questions = st.session_state.quiz_questions
        if questions:
            st.divider()
            st.markdown(f"### {st.session_state.quiz_subject or subject_guess} · 练习测验")
            with st.form("interactive_quiz_form"):
                for i, item in enumerate(questions):
                    st.markdown(f'<div class="quiz-question"><strong>{i+1}. {item["question"]}</strong></div>', unsafe_allow_html=True)
                    labels = [f"{letter}. {option}" for letter, option in zip(["A", "B", "C", "D"], item["options"])]
                    st.radio(
                        "请选择答案",
                        labels,
                        index=None,
                        key=f"quiz_answer_{i}",
                        label_visibility="collapsed",
                    )
                submitted = st.form_submit_button("提交答案", type="primary", use_container_width=True)
            if submitted:
                st.session_state.quiz_submitted = True
            if st.session_state.quiz_submitted:
                score = 0
                for i, item in enumerate(questions):
                    selected = st.session_state.get(f"quiz_answer_{i}")
                    correct_index = item["answer"]
                    answer_letters = ["A", "B", "C", "D"]
                    correct_label = f"{answer_letters[correct_index]}. {item['options'][correct_index]}"
                    if selected == correct_label:
                        score += 1
                total = len(questions)
                st.divider()
                r1, r2 = st.columns(2)
                with r1:
                    st.metric("本次得分", f"{score} / {total}")
                with r2:
                    st.metric("正确率", f"{score/total:.0%}" if total else "0%")
                st.progress(score / total if total else 0)
                if score == total:
                    st.markdown(
                        '<div class="quiz-result-summary quiz-result-good"><strong>太棒了！全部回答正确！</strong></div>',
                        unsafe_allow_html=True,
                    )
                elif score >= total / 2:
                    st.markdown(
                        '<div class="quiz-result-summary quiz-result-mid"><strong>做得不错！复习错题后再挑战一次。</strong></div>',
                        unsafe_allow_html=True,
                    )
                else:
                    st.markdown(
                        '<div class="quiz-result-summary quiz-result-review"><strong>建议回到学习总结复习相关知识点。</strong></div>',
                        unsafe_allow_html=True,
                    )
                st.markdown("### 答案与解析")
                for i, item in enumerate(questions):
                    selected = st.session_state.get(f"quiz_answer_{i}")
                    idx = item["answer"]
                    answer_letters = ["A", "B", "C", "D"]
                    correct_option = str(item["options"][idx])
                    correct_label = f"{answer_letters[idx]}. {correct_option}"
                    if selected == correct_label:
                        st.markdown(
                            f'<div class="quiz-answer-card quiz-answer-correct"><strong>第 {i+1} 题：回答正确</strong></div>',
                            unsafe_allow_html=True,
                        )
                    else:
                        st.markdown(
                            f'<div class="quiz-answer-card quiz-answer-wrong"><strong>第 {i+1} 题：回答错误</strong></div>',
                            unsafe_allow_html=True,
                        )
                        if "=" in correct_option:
                            math_option = correct_option.replace("−", "-").replace("²", "^2").replace("³", "^3")
                            answer_display = f"{answer_letters[idx]}. ${math_option}$"
                        else:
                            answer_display = correct_label
                        st.markdown("**正确答案：** " + answer_display)
                    st.markdown(format_math_markdown(item["explanation"]))


st.markdown(
    '<div class="footer">知学 AI · 大学生课程学习辅助工具 ｜ 本地 PDF 检索与自动组题 ｜ 请结合教材和教师要求核对学习内容</div>',
    unsafe_allow_html=True,
)
