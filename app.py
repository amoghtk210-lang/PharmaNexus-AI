import streamlit as st
import pandas as pd
from dotenv import load_dotenv
from database.db import ROOT, init_db, list_leads, list_representatives, get_dashboard_metrics, connect
from views.design import style, counts, pipeline, table, chart
import plotly.express as px

load_dotenv(ROOT / '.env')
st.set_page_config(page_title='PharmaNexus AI', page_icon='💊', layout='wide')
style()
init_db()

import os
from database.seed import seed_db

if os.getenv("AUTO_SEED_DEMO", "false").lower() == "true":
    seed_db()
PAGES = {'Home':'Introduction to PharmaNexus AI','Overview':'Management intelligence and operational priorities','Lead Inbox':'Capture, import and manage business inquiries','Lead Intelligence':'Extract, review and qualify leads','Smart Assignment':'Optimize representative capacity and review allocations','Opportunities':'Track the sales lifecycle and follow-up deadlines','AI Copilot':'Grounded internal preparation and next actions','Compliance Center':'Review policies, permissions and audit decisions','Settings':'Local environment and representative directory'}
st.sidebar.title('PharmaNexus AI')
st.sidebar.caption('INTELLIGENT SALES OPERATIONS')
st.sidebar.divider()
page = st.sidebar.radio('Navigation', list(PAGES), key='pn_navigation')
st.sidebar.divider()
st.sidebar.caption('V1.3.0 • Local demonstration')
st.sidebar.caption('Fictional records only · No external messaging · No authentication')

if page == "Overview":
    st.html("""
    <style>
    .pn-hero {
        position: relative;
        isolation: isolate;
        overflow: hidden;
        text-align: center;
        padding: 65px 20px 50px;
        margin-bottom: 25px;
        border: 1px solid rgba(243,231,211,0.15);
        border-radius: 28px;
        background: #0E2A22;
    }

    .pn-hero::before {
        content: "";
        position: absolute;
        inset: 0;
        z-index: -1;
        background-image: radial-gradient(
            rgba(243,231,211,.25) .8px,
            transparent .8px
        );
        background-size: 16px 16px;
        animation: pnParticles 18s linear infinite;
    }

    .pn-hero::after {
        content: "";
        position: absolute;
        z-index: -1;
        width: 120%;
        height: 120%;
        left: -10%;
        bottom: -60%;
        background: radial-gradient(
            ellipse,
            rgba(147,51,234,.85),
            rgba(124,58,237,.25) 40%,
            transparent 70%
        );
        animation: pnGlow 5s ease-in-out infinite alternate;
    }

    .pn-badge {
        display: inline-block;
        border: 1px solid rgba(243,231,211,.25);
        background: rgba(243,231,211,.08);
        color: #F3E7D3;
        padding: 9px 20px;
        border-radius: 50px;
        font-size: 11px;
        letter-spacing: 3px;
        backdrop-filter: blur(10px);
        animation: pnRise .7s ease both;
    }

    .pn-hero h1 {
        font-size: clamp(32px,5.5vw,68px) !important;
        line-height: 1.08;
        font-weight: 800 !important;
        letter-spacing: -2.5px;
        margin: 25px 0 18px;
        color: #F3E7D3 !important;
        animation: pnRise .9s ease both;
    }

    .pn-hero p {
        color: #E8DAC3;
        font-size: 16px;
        line-height: 1.7;
        animation: pnRise 1.1s ease both;
    }

    .pn-orbit {
        position: absolute;
        right: 8%;
        top: 22%;
        width: 65px;
        height: 65px;
        border: 1px solid #C4B5FD;
        border-radius: 35%;
        box-shadow: 0 0 30px #A855F766;
        animation: pnSpin 12s linear infinite;
    }

    .pn-orbit::after {
        content: "";
        position: absolute;
        inset: 10px;
        border: 1px solid #C4B5FD;
        border-radius: 35%;
        animation: pnSpin 7s linear infinite reverse;
    }

    .pn-star {
        position: absolute;
        left: 9%;
        top: 34%;
        font-size: 30px;
        color: #C4B5FD;
        text-shadow: 0 0 25px #A855F7;
        animation: pnFloat 4s ease-in-out infinite;
    }

    .pn-features {
        display: flex;
        justify-content: center;
        flex-wrap: wrap;
        gap: 12px;
        margin-top: 35px;
    }

    .pn-chip {
        padding: 12px 20px;
        border-radius: 50px;
        background: rgba(243,231,211,.10);
        border: 1px solid rgba(243,231,211,.22);
        color: #F3E7D3;
        font-size: 13px;
        backdrop-filter: blur(12px);
        transition: .3s ease;
        animation: pnRise 1.2s ease both;
    }

    .pn-chip:nth-child(2) {
        background: linear-gradient(135deg,#7C3AED,#A855F7);
        box-shadow: 0 0 25px #A855F755;
    }

    .pn-chip:hover {
        transform: translateY(-5px);
        box-shadow: 0 0 25px #A855F788;
    }

    @keyframes pnSpin {
        to {transform: rotate(360deg);}
    }

    @keyframes pnFloat {
        50% {transform: translateY(-12px);}
    }

    @keyframes pnParticles {
        to {background-position: 32px 48px;}
    }

    @keyframes pnGlow {
        to {transform: scale(1.35); opacity: .7;}
    }

    @keyframes pnRise {
        from {opacity: 0; transform: translateY(20px);}
        to {opacity: 1; transform: translateY(0);}
    }

    @media(max-width:700px) {
        .pn-orbit, .pn-star {display:none;}
        .pn-hero {padding:40px 15px;}
    }

    @media(prefers-reduced-motion: reduce) {
        .pn-hero, .pn-hero *, .pn-hero::before,
        .pn-hero::after, .pn-orbit::after {
            animation: none !important;
            transition: none !important;
        }
    }
    </style>

    <div class="pn-hero">
<div class="pn-badge">PHARMANEXUS AI</div>
<div class="pn-orbit"></div>
<div class="pn-star">&#10022;</div>
<h1>Smarter leads.<br>Stronger connections.</h1>
<p>Intelligent pharmaceutical sales operations.<br>From opportunity to impact.</p>
<div class="pn-features">
<div class="pn-chip">Lead Intelligence</div>
<div class="pn-chip">Smart Optimization</div>
<div class="pn-chip">Compliance First</div>
</div>
</div>
""")
else:
    st.title(page)
    st.caption(PAGES[page])

st.warning('Demonstration only. No authenticated roles or real customer data.')

if page == 'Home':

    st.html("""
    <style>
    .pn-reveal {
        transition: opacity 0.7s ease,
                    transform 0.7s cubic-bezier(0.22, 1, 0.36, 1);
    }

    .pn-reveal.pn-waiting {
        opacity: 0;
        transform: translateY(35px) scale(0.94);
    }

    .pn-premium-tile {
        position: relative;
        overflow: hidden;
        padding: 26px;
        border-radius: 22px;
        background: linear-gradient(145deg, #FFF8EC, #E8DAC3);
        border: 1px solid rgba(139, 92, 246, 0.25);
        color: #173B30;
        min-height: 200px;
        transition: transform 0.3s ease,
                    box-shadow 0.3s ease;
    }

    .pn-premium-tile:hover {
        box-shadow: 0 12px 40px rgba(168, 85, 247, 0.45);
        border-color: #A855F7;
    }

    .pn-premium-tile h3 {
        color: #173B30 !important;
        font-size: 22px;
        margin: 12px 0;
    }

    .pn-premium-tile p {
        color: #365447 !important;
        line-height: 1.6;
        font-size: 15px;
    }

    .pn-premium-icon {
        display: inline-block;
        font-size: 36px;
        transition: transform 0.4s ease;
    }

    .pn-premium-tile:hover .pn-premium-icon {
        transform: translateY(-5px) scale(1.15);
    }

    .pn-premium-grid {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 22px;
        margin: 25px 0;
    }

    @media (max-width: 700px) {
        .pn-premium-grid {
            grid-template-columns: 1fr;
        }
    }

    @media (prefers-reduced-motion: reduce) {
        .pn-reveal,
        .pn-premium-tile,
        .pn-premium-icon {
            transition: none !important;
            transform: none !important;
            opacity: 1 !important;
        }
    }
    </style>
    """)

    st.title("Welcome to PharmaNexus AI")
    st.subheader("Smarter leads. Stronger connections.")

    st.write("""
    PharmaNexus AI is an intelligent pharmaceutical sales
    operations platform designed to simplify lead management,
    optimize representative allocation and support
    compliance-aware business decisions.
    """)

    def open_dashboard():
        st.session_state['pn_navigation'] = 'Overview'

    st.button(
        "Explore Dashboard →",
        type="primary",
        on_click=open_dashboard
    )

    st.divider()
    st.header("Our Vision")

    st.write("""
    To transform pharmaceutical sales operations through
    explainable intelligence, efficient resource allocation
    and transparent decision-making.
    """)

    st.header("Why PharmaNexus?")

    st.write("""
    Pharmaceutical companies face challenges in managing
    customer inquiries, identifying valuable opportunities,
    assigning suitable representatives and ensuring
    compliance-aware engagement.

    PharmaNexus brings these processes together into
    one integrated platform.
    """)

    st.divider()
    st.header("Core Features")

    features = [
        ("🧠 Lead Intelligence",
         "Capture, enrich, detect duplicates and qualify leads using explainable scoring."),

        ("🎯 Smart Assignment",
         "Optimize representative allocation based on expertise, territory, priority and capacity."),

        ("🛡️ Compliance Firewall",
         "Seven policy checks and human review before simulated customer engagement."),

        ("📈 Opportunity Management",
         "Manage sales opportunities, interactions and follow-up deadlines."),

        ("👥 Executive Planning",
         "Identify workforce shortages and simulate alternative staffing decisions."),

        ("✨ Grounded AI Copilot",
         "Offline lead summaries, meeting preparation and rule-based next-action recommendations.")
    ]

    
    from html import escape

    tiles_html = '<div class="pn-premium-grid">'

    for i, (title, description) in enumerate(features):
        icon, name = title.split(" ", 1)

        tiles_html += f"""
        <div class="pn-reveal"
             style="transition-delay: {(i % 2) * 120}ms;">
            <div class="pn-premium-tile">
                <div class="pn-premium-icon">
                    {escape(icon)}
                </div>
                <h3>{escape(name)}</h3>
                <p>{escape(description)}</p>
            </div>
        </div>
        """

    tiles_html += '</div>'

    st.html(tiles_html)

    st.html("""
    <script>
    (() => {
        const cards = document.querySelectorAll(
            '.pn-premium-grid .pn-reveal'
        );

        const reducedMotion = window.matchMedia(
            '(prefers-reduced-motion: reduce)'
        ).matches;

        if (reducedMotion) return;

        const observer = new IntersectionObserver(
            (entries) => {
                entries.forEach(entry => {
                    if (entry.isIntersecting) {
                        entry.target.classList.remove(
                            'pn-waiting'
                        );
                        observer.unobserve(entry.target);
                    }
                });
            },
            { threshold: 0.12 }
        );

        cards.forEach(card => {
            if (card.dataset.pnReady) return;

            card.dataset.pnReady = 'true';
            card.classList.add('pn-waiting');
            observer.observe(card);

            const tile = card.querySelector(
                '.pn-premium-tile'
            );

            if (!tile) return;

            tile.addEventListener('pointermove', e => {
                if (e.pointerType !== 'mouse') return;

                const rect = tile.getBoundingClientRect();

                const x = (e.clientX - rect.left)
                          / rect.width - 0.5;

                const y = (e.clientY - rect.top)
                          / rect.height - 0.5;

                tile.style.transform =
                    `perspective(900px)
                     rotateX(${-y * 12}deg)
                     rotateY(${x * 12}deg)
                     scale(1.025)`;
            });

            tile.addEventListener('pointerleave', () => {
                tile.style.transform = '';
            });
        });
    })();
    </script>
    """, unsafe_allow_javascript=True)


    st.divider()
    st.header("How It Works")

    
    st.html("""
    <style>
    .pn-timeline {
        max-width: 650px;
        margin: 35px auto;
    }

    .pn-flow-node {
        position: relative;
        padding: 20px;
        border-radius: 18px;
        text-align: center;
        background: rgba(243,231,211,0.06);
        border: 1px solid rgba(168,85,247,0.45);
        color: #F3E7D3;
        font-size: 18px;
        font-weight: 600;
        transition: transform .3s, box-shadow .3s;
    }

    .pn-flow-node:hover {
        transform: scale(1.035);
        box-shadow: 0 0 35px #A855F766;
        border-color: #A855F7;
    }

    .pn-flow-number {
        color: #C4B5FD;
        font-size: 12px;
        letter-spacing: 3px;
        margin-bottom: 8px;
    }

    .pn-flow-line {
        width: 3px;
        height: 32px;
        margin: auto;
        background: repeating-linear-gradient(
            180deg,
            #A855F7 0px,
            #C4B5FD 10px,
            transparent 10px,
            transparent 20px
        );
        animation: pnFlowMove 1s linear infinite;
    }

    @keyframes pnFlowMove {
        from {background-position: 0 0;}
        to {background-position: 0 40px;}
    }

    @media (prefers-reduced-motion: reduce) {
        .pn-flow-line {
            animation: none;
        }

        .pn-flow-node {
            transition: none;
        }

        .pn-flow-node:hover {
            transform: none;
        }
    }
    </style>

    <div class="pn-timeline">

        <div class="pn-flow-node">
            <div class="pn-flow-number">01</div>
            📥 Lead Capture
        </div>

        <div class="pn-flow-line"></div>

        <div class="pn-flow-node">
            <div class="pn-flow-number">02</div>
            🔍 Lead Enrichment
        </div>

        <div class="pn-flow-line"></div>

        <div class="pn-flow-node">
            <div class="pn-flow-number">03</div>
            🧠 Qualification
        </div>

        <div class="pn-flow-line"></div>

        <div class="pn-flow-node">
            <div class="pn-flow-number">04</div>
            🎯 Smart Assignment
        </div>

        <div class="pn-flow-line"></div>

        <div class="pn-flow-node">
            <div class="pn-flow-number">05</div>
            🛡️ Compliance Review
        </div>

        <div class="pn-flow-line"></div>

        <div class="pn-flow-node">
            <div class="pn-flow-number">06</div>
            📈 Opportunity Management
        </div>

        <div class="pn-flow-line"></div>

        <div class="pn-flow-node">
            <div class="pn-flow-number">07</div>
            📊 Analytics
        </div>

    </div>
    """)

    st.header("PharmaNexus at a Glance")

    a, b, c = st.columns(3)
    a.metric("Automated Tests Passed", 152)
    b.metric("Core Functional Pages", 8)
    c.metric("Compliance Checks", 7)

    st.divider()
    st.header("Technology Stack")

    st.write("""
    Python · Streamlit · SQLite · SciPy · NumPy ·
    Pandas · RapidFuzz · Plotly
    """)

    st.caption("""
    PharmaNexus AI is a synthetic-data hackathon prototype.
    Live generative AI and trained conversion prediction
    are not enabled. No external messages are sent.
    """)

    st.html("""
    <style>
    #pn-scroll-progress {
        position: fixed;
        top: 0;
        left: 0;
        width: 0%;
        height: 4px;
        background: linear-gradient(
            90deg, #7C3AED, #A855F7, #C4B5FD
        );
        box-shadow: 0 0 15px #A855F7;
        z-index: 999999;
        pointer-events: none;
        transition: width 0.1s linear;
    }

    @media (prefers-reduced-motion: reduce) {
        #pn-scroll-progress {
            transition: none;
        }
    }
    </style>

    <div id="pn-scroll-progress"></div>

    <script>
    (() => {
        const bar = document.getElementById(
            'pn-scroll-progress'
        );

        if (!bar) return;

        const main = document.querySelector(
            '[data-testid="stMain"]'
        ) || document.scrollingElement;

        if (!main) return;

        const updateProgress = () => {
            if (!bar.isConnected) {
                document.removeEventListener(
                    'scroll', updateProgress, true
                );
                window.removeEventListener(
                    'resize', updateProgress
                );
                return;
            }

            const distance =
                main.scrollHeight - main.clientHeight;

            const progress = distance > 0
                ? (main.scrollTop / distance) * 100
                : 0;

            bar.style.width =
                Math.max(0, Math.min(100, progress)) + '%';
        };

        document.addEventListener(
            'scroll', updateProgress, true
        );

        window.addEventListener(
            'resize', updateProgress
        );

        requestAnimationFrame(updateProgress);
    })();
    </script>
    """, unsafe_allow_javascript=True)


elif page == 'Overview':

    from core import opportunities as op
    from core.compliance import metrics as compliance_metrics
    from core.assignment import snapshot
    op.refresh_alerts()
    om=op.metrics(); m=get_dashboard_metrics(); cm=compliance_metrics()
    leads=pd.DataFrame(list_leads()); reps=pd.DataFrame(list_representatives())
    with connect() as conn: affected,_,_,_=snapshot(conn,'reassign')
    from core.planning import coverage, risks
    with connect() as conn:
        conn.execute('BEGIN')
        pending_leads, planning_reps, _, _ = snapshot(conn,'new')
        gaps = coverage(pending_leads, planning_reps)
        risk_rows = risks(conn)
    st.subheader('Executive decision support')

    total = int(m['total_leads'])
    assigned = int(m['assigned'])
    high = int(m['high_priority'])

    assigned_pct = assigned / max(total, 1) * 100
    high_pct = high / max(total, 1) * 100

    st.html("""
    <style>
    .pn-live-cards {
        display: flex;
        justify-content: center;
        align-items: center;
        gap: 18px;
        padding: 35px 15px 50px;
        perspective: 1000px;
        background: radial-gradient(
            ellipse at center,
            rgba(139,92,246,.35),
            transparent 72%
        );
    }

    .pn-live-card {
        flex: 1;
        min-width: 0;
        padding: 25px 15px;
        text-align: center;
        border-radius: 22px;
        background: linear-gradient(
            145deg,#FFF8EC,#E8DAC3
        );
        color: #173B30;
        border: 1px solid #F3E7D3;
        box-shadow: 0 20px 45px #00000040;
        transition: filter .3s, box-shadow .3s;
    }

    .pn-live-left {
        animation: pnLeftFloat 5s ease-in-out infinite;
    }

    .pn-live-right {
        animation: pnRightFloat 5s ease-in-out infinite;
    }

    .pn-live-center {
        background: linear-gradient(
            145deg,#A855F7,#6D28D9
        );
        color: #FFF8EC;
        border-color: #C4B5FD;
        padding-top: 35px;
        padding-bottom: 35px;
        box-shadow: 0 0 50px #A855F766;
        animation: pnCenterFloat 4s ease-in-out infinite;
        z-index: 2;
    }

    .pn-live-card:hover {
        animation-play-state: paused;
        filter: brightness(1.07);
        box-shadow: 0 0 35px #A855F788;
    }

    .pn-live-label {
        font-size: 13px;
        font-weight: 600;
    }

    .pn-live-number {
        font-size: clamp(30px,5vw,52px);
        font-weight: 800;
        letter-spacing: -2px;
        margin: 10px 0;
    }

    


    .pn-live-footer {
        font-size: 12px;
        opacity: .85;
        margin-top: 12px;
    }

    .pn-live-track {
        height: 8px;
        background: #173B3020;
        border-radius: 20px;
        overflow: hidden;
        margin-top: 14px;
    }

    .pn-live-fill {
        height: 100%;
        background: linear-gradient(
            90deg,#7C3AED,#A855F7
        );
        border-radius: 20px;
        transform-origin: left;
        animation: pnFill 1.5s ease-out both;
    }

    @keyframes pnLeftFloat {
        0%,100% {
            transform: rotateY(12deg) rotateZ(-5deg);
        }
        50% {
            transform: rotateY(5deg) rotateZ(-3deg)
                       translateY(-12px);
        }
    }

    @keyframes pnRightFloat {
        0%,100% {
            transform: rotateY(-12deg) rotateZ(5deg);
        }
        50% {
            transform: rotateY(-5deg) rotateZ(3deg)
                       translateY(-12px);
        }
    }

    @keyframes pnCenterFloat {
        0%,100% {transform: translateY(-5px);}
        50% {transform: translateY(-18px);}
    }

    @keyframes pnFill {
        from {transform: scaleX(0);}
        to {transform: scaleX(1);}
    }

    @media(max-width:700px) {
        .pn-live-cards {
            gap: 8px;
            padding: 20px 5px 30px;
        }
        .pn-live-card {
            padding: 16px 8px;
            border-radius: 15px;
        }
        .pn-live-label, .pn-live-footer {
            font-size: 10px;
        }
    }

    @media(prefers-reduced-motion: reduce) {
        .pn-live-cards * {
            animation: none !important;
            transition: none !important;
        }
    }
    </style>
    """)

    st.html(f"""
    <div class="pn-live-cards">

        <div class="pn-live-card pn-live-left">
            <div class="pn-live-label">Lead Intelligence</div>
            
<div class="pn-live-number" id="pn-total-count" data-target="{total}">{total}</div>

            <div class="pn-live-track">
                <div class="pn-live-fill"
                     style="width:{100 if total else 0}%">
                </div>
            </div>
            <div class="pn-live-footer">Total leads</div>
        </div>

        <div class="pn-live-card pn-live-center">
            <div class="pn-live-label">Smart Assignment</div>

            
<div style="position:relative;
            width:100%;
            max-width:180px;
            aspect-ratio:2/1;
            overflow:hidden;
            margin:24px auto 10px;">

    <div style="position:absolute;
                top:0;
                left:0;
                width:100%;
                aspect-ratio:1;
                border-radius:50%;
                background:conic-gradient(
                    from 270deg,
                    #FFF8EC 0deg {assigned_pct * 1.8:.2f}deg,
                    #FFFFFF35 {assigned_pct * 1.8:.2f}deg 180deg,
                    transparent 180deg
                );
                mask:radial-gradient(
                    transparent 58%,
                    black 59%
                );">
    </div>

    <div style="position:absolute;
                bottom:0;
                left:0;
                width:100%;
                font-size:42px;
                font-weight:800;
                line-height:1;
                color:#FFF8EC;">
       <span id="pn-assigned-count" data-target="{assigned}">{assigned}</span>
    </div>

</div>

            <div class="pn-live-footer">
                Active assignments: {assigned}
                <br>{assigned_pct:.1f}% of total leads
            </div>
        </div>

        <div class="pn-live-card pn-live-right">
            <div class="pn-live-label">Priority Intelligence</div>
            
<div class="pn-live-number" id="pn-high-count" data-target="{high}">{high}</div>

            <div class="pn-live-track">
                <div class="pn-live-fill"
                     style="width:{high_pct:.2f}%">
                </div>
            </div>
            <div class="pn-live-footer">
                {high_pct:.1f}% high priority
            </div>
        </div>

    </div>
    """)

    st.html("""
   
<script>
(() => {
    const ids = [
        'pn-total-count',
        'pn-assigned-count',
        'pn-high-count'
    ];

    const counters = ids
        .map(id => document.getElementById(id))
        .filter(el => el !== null)
        .map(el => ({
            el: el,
            target: Number(el.dataset.target)
        }))
        .filter(item => Number.isFinite(item.target));

    if (!counters.length) return;

    if (window.matchMedia(
        '(prefers-reduced-motion: reduce)'
    ).matches) {
        counters.forEach(item => {
            item.el.textContent = item.target;
        });
        return;
    }

    const duration = 2000;
    const start = performance.now();

    function animate(now) {
        const progress = Math.min(
            (now - start) / duration, 1
        );

        const eased = 1 - Math.pow(1 - progress, 3);

        counters.forEach(item => {
            item.el.textContent =
                Math.round(item.target * eased);
        });

        if (progress < 1) {
            requestAnimationFrame(animate);
        }
    }

    requestAnimationFrame(animate);
})();
</script>

    """, unsafe_allow_javascript=True)


    x,y=st.columns(2); x.metric('Qualified demand without capacity',sum(g['gap'] for g in gaps)); y.metric('Active leads with attention flags',sum(r['flag_count']>0 for r in risk_rows))
    st.caption('Open Smart Assignment → Executive planning for explanations and read-only scenarios.')
    st.subheader('Lead intelligence')
    for col,label,key in zip(st.columns(4),['Total leads','High priority','Assigned','Pending assignment'],['total_leads','high_priority','assigned','pending']): col.metric(label,m[key])
    a,b,c=st.columns(3); a.metric('Unscored',m['unscored']); b.metric('Reassignment needed',len(affected)); c.metric('Unread alerts',om['unread'])
    left,right=st.columns(2)
    with left:
        st.subheader('Priority distribution')
        if not leads.empty: counts(leads['priority'].fillna('Unscored').value_counts().to_dict(),'Leads',['High','Medium','Low','Unscored'])
        else: st.info('No leads. Run python -m database.seed to load sample records.')
    with right:
        st.subheader('Sales lifecycle'); pipeline(om['stages'])
    st.subheader('Opportunity overview')
    for col,label,key in zip(st.columns(3),['Active opportunities','Overdue follow-ups','Estimated open pipeline (INR)'],['active','overdue','pipeline_value']): col.metric(label,f"₹{om[key]:,.0f}" if key=='pipeline_value' else om[key])
    st.subheader('Compliance overview')
    for col,label,key in zip(st.columns(4),['Unverified or denied consent','Blocked checks (history)','Pending reviews','Approvals (history)'],['unverified','blocked','pending','approved']): col.metric(label,cm[key])
    st.subheader('Representative workload')
    if not reps.empty:
        r=reps.assign(remaining=(reps.capacity-reps.workload).clip(lower=0))
        fig=px.bar(r,x='name',y=['workload','remaining'],color_discrete_sequence=['#2DD4BF','#475569'],labels={'value':'Slots','name':'Representative','variable':'Capacity'})
        chart(fig); table(reps,['name','workload','capacity','available','authorized'])
    else: st.info('No representatives yet.')
    st.subheader('Product interests')
    if not leads.empty: counts(leads['product_interest'].fillna('Unknown').value_counts().to_dict(),'Leads')
    st.subheader('Recent leads'); table(leads.tail(10).iloc[::-1],['id','organization','city','product_interest','score','priority','status','consent_status'])
    st.caption('Scores indicate rule-based priority, not conversion probability. Pipeline values are estimates.')
elif page == 'Settings':
    st.subheader('Environment'); st.info('SQLite · SciPy · Streamlit · Offline Copilot with optional local model')
    st.caption('For a fresh demonstration, stop Streamlit and run python -m docs.demo_setup --run.')
    st.subheader('Representative directory'); table(list_representatives())
else:
    modules={'Lead Inbox':'lead_inbox','Lead Intelligence':'intelligence','Smart Assignment':'assignment','Opportunities':'opportunities','AI Copilot':'copilot','Compliance Center':'compliance'}
    from importlib import import_module
    import_module('views.'+modules[page]).render()

if page != 'Home':
    st.html("""
    <div id="pn-global-progress"></div>

    <script>
    (() => {
        const bar = document.getElementById(
            'pn-global-progress'
        );

        if (!bar) return;

        if (window.pnGlobalCleanup) {
            window.pnGlobalCleanup();
        }

        const main = document.querySelector(
            '[data-testid="stMain"]'
        ) || document.scrollingElement;

        const reducedMotion = window.matchMedia(
            '(prefers-reduced-motion: reduce)'
        ).matches;

        const controller = new AbortController();
        const signal = controller.signal;
        const processed = new WeakSet();

        const observer = new IntersectionObserver(
            entries => {
                entries.forEach(entry => {
                    if (entry.isIntersecting) {
                        entry.target.classList.remove(
                            'pn-global-waiting'
                        );
                        observer.unobserve(entry.target);
                    }
                });
            },
            { threshold: 0.05 }
        );

        function activateAnimations() {
            if (!bar.isConnected || reducedMotion) return;

            
const elements = main.querySelectorAll(
    '[data-testid="stMetric"],' +
    '[data-testid="stPlotlyChart"],' +
    '[data-testid="stDataFrame"],' +
    '[data-testid="stTable"]'
);


            elements.forEach((element, index) => {
                if (processed.has(element)) return;
                processed.add(element);

                element.classList.add(
                    'pn-global-reveal'
                );

                const rect = element.getBoundingClientRect();

                if (rect.top > window.innerHeight) {
                    element.classList.add(
                        'pn-global-waiting'
                    );

                    element.style.transitionDelay =
                        `${(index % 3) * 80}ms`;

                    observer.observe(element);
                }

                if (element.dataset.testid === 'stMetric') {
                    element.addEventListener(
                        'pointermove', e => {
                            if (e.pointerType !== 'mouse') return;

                            const r =
                                element.getBoundingClientRect();

                            const x =
                                (e.clientX-r.left)/r.width-0.5;

                            const y =
                                (e.clientY-r.top)/r.height-0.5;

                            element.style.transform =
                                `perspective(900px)
                                rotateX(${-y*10}deg)
                                rotateY(${x*10}deg)
                                scale(1.025)`;
                        }, {signal}
                    );

                    element.addEventListener(
                        'pointerleave', () => {
                            element.style.transform = '';
                        }, {signal}
                    );
                }
            });
        }

        function updateProgress() {
            if (!bar.isConnected) {
                cleanup();
                return;
            }

            const distance =
                main.scrollHeight-main.clientHeight;

            const percent = distance > 0
                ? main.scrollTop/distance*100 : 0;

            bar.style.width =
                Math.max(0,Math.min(100,percent))+'%';
        }

        const mutationObserver = new MutationObserver(() => {
            if (!bar.isConnected) {
                cleanup();
                return;
            }

            activateAnimations();
            updateProgress();
        });

        function cleanup() {
            observer.disconnect();
            mutationObserver.disconnect();
            controller.abort();

            main.querySelectorAll(
                '.pn-global-reveal'
            ).forEach(element => {
                element.classList.remove(
                    'pn-global-reveal',
                    'pn-global-waiting'
                );

                element.style.transform = '';
                element.style.transitionDelay = '';
            });
        }

        window.pnGlobalCleanup = cleanup;

        mutationObserver.observe(document.body, {
            childList: true,
            subtree: true
        });

        document.addEventListener(
            'scroll', updateProgress,
            {capture:true, signal}
        );

        window.addEventListener(
            'resize', updateProgress, {signal}
        );

        requestAnimationFrame(() => {
            activateAnimations();
            updateProgress();
        });

    })();
    </script>
    """, unsafe_allow_javascript=True)

st.divider(); st.caption('PharmaNexus AI • Explainable decisions • Fictional hackathon prototype')
