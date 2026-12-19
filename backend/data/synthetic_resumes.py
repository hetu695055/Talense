from __future__ import annotations

from backend.schemas import ExperienceItem, Resume


def get_synthetic_resumes() -> list[Resume]:
    """Return 35 synthetic resumes covering strong fits, hidden gems, keyword traps, and India fields."""
    archetypes = [
        # --- 8 Strong Fits ---
        {
            "id": "syn-001",
            "name": "Aarav Mehta",
            "email": "aarav.mehta.synth@example.com",
            "location": "Bengaluru",
            "notice_period": "15 days",
            "ctc": "16 LPA",
            "is_fresher": False,
            "skills": ["React", "TypeScript", "FastAPI", "Python", "PostgreSQL", "Docker", "Pytest", "AWS"],
            "exp": [
                ("Full-Stack Engineer", "FinFlow Labs", "2023-01", "Present",
                 "Built React + TypeScript invoice dashboard reducing load time by 42% for 18k SMBs; designed FastAPI + PostgreSQL microservices with 88% pytest coverage."),
                ("Software Engineer", "CloudCraft India", "2021-07", "2022-12",
                 "Shipped REST APIs in Python and automated Docker CI/CD pipelines on AWS ECS."),
            ],
            "projects": ["OpenLedger: open-source React + FastAPI expense parser with 600+ GitHub stars"],
        },
        {
            "id": "syn-002",
            "name": "Priya Nair",
            "email": "priya.nair.synth@example.com",
            "location": "Bengaluru",
            "notice_period": "Immediate",
            "ctc": "18 LPA",
            "is_fresher": False,
            "skills": ["React", "TypeScript", "Node.js", "Express", "PostgreSQL", "Jest", "Docker", "CI/CD"],
            "exp": [
                ("Senior Product Engineer", "KitePay", "2022-05", "Present",
                 "Owned checkout UI in React + TypeScript and Node.js settlement APIs; cut checkout drop-off by 19% and wrote integration tests in Jest."),
                ("Frontend Engineer", "ZestGrid", "2020-08", "2022-04",
                 "Migrated legacy portal to TypeScript and PostgreSQL-backed REST endpoints."),
            ],
            "projects": ["PulseBoard: real-time analytics dashboard using React, WebSockets, and PostgreSQL"],
        },
        {
            "id": "syn-003",
            "name": "Rohan Kulkarni",
            "email": "rohan.kulkarni.synth@example.com",
            "location": "Pune",
            "notice_period": "30 days",
            "ctc": "14.5 LPA",
            "is_fresher": False,
            "skills": ["React", "TypeScript", "Python", "Django", "PostgreSQL", "Docker", "GitHub Actions", "LLM"],
            "exp": [
                ("Software Engineer II", "DocuMint AI", "2022-03", "Present",
                 "Developed React + TypeScript contract reviewer and Python/Django APIs; integrated LLM extraction with automated pytest regression suite."),
            ],
            "projects": ["QueryTune: PostgreSQL slow-query analyzer with interactive React flamegraphs"],
        },
        {
            "id": "syn-004",
            "name": "Ananya Sharma",
            "email": "ananya.sharma.synth@example.com",
            "location": "Bengaluru",
            "notice_period": "30 days",
            "ctc": "15 LPA",
            "is_fresher": False,
            "skills": ["React", "TypeScript", "Node.js", "NestJS", "PostgreSQL", "Docker", "Playwright", "GCP"],
            "exp": [
                ("Full-Stack Developer", "ScaleCart", "2022-06", "Present",
                 "Built multi-tenant catalog editor in React/TypeScript and NestJS + PostgreSQL backend; added Playwright E2E tests and GCP Cloud Run CI/CD."),
            ],
            "projects": ["ShipFast CLI: zero-downtime Docker deployment helper for Node.js + Postgres apps"],
        },
        {
            "id": "syn-005",
            "name": "Vikramaditya Rao",
            "email": "vikram.rao.synth@example.com",
            "location": "Hyderabad",
            "notice_period": "15 days (Buyout available)",
            "ctc": "19 LPA",
            "is_fresher": False,
            "skills": ["React", "TypeScript", "FastAPI", "PostgreSQL", "Redis", "Docker", "Pytest", "SQL"],
            "exp": [
                ("Product Engineer", "TraceOps", "2021-09", "Present",
                 "Architected React + TypeScript observability console and FastAPI + PostgreSQL ingestion service handling 4M events/day with unit/integration tests."),
            ],
            "projects": ["SQLite-to-Postgres migrator and schema diff tool in Python"],
        },
        {
            "id": "syn-006",
            "name": "Sneha Iyer",
            "email": "sneha.iyer.synth@example.com",
            "location": "Chennai",
            "notice_period": "Immediate",
            "ctc": "13 LPA",
            "is_fresher": False,
            "skills": ["React", "TypeScript", "Python", "FastAPI", "PostgreSQL", "Unit Testing", "AWS"],
            "exp": [
                ("Full-Stack Engineer", "MedBridge", "2022-01", "Present",
                 "Shipped patient scheduling app in React + TypeScript and FastAPI + PostgreSQL; improved API p95 latency from 620ms to 140ms."),
            ],
            "projects": ["CareSync: open-source FastAPI + React appointment engine with 92% test coverage"],
        },
        {
            "id": "syn-007",
            "name": "Karthik Reddy",
            "email": "karthik.reddy.synth@example.com",
            "location": "Bengaluru",
            "notice_period": "30 days",
            "ctc": "17 LPA",
            "is_fresher": False,
            "skills": ["React", "TypeScript", "Node.js", "PostgreSQL", "Docker", "AWS", "Vitest", "REST API"],
            "exp": [
                ("Software Engineer", "PayOrbit", "2021-11", "Present",
                 "Delivered merchant analytics in React/TypeScript and Node.js + PostgreSQL; maintained 85%+ Vitest coverage and zero-downtime Docker deploys."),
            ],
            "projects": ["PromptEval: lightweight LLM evaluation dashboard built with React and FastAPI"],
        },
        {
            "id": "syn-008",
            "name": "Meera Krishnan",
            "email": "meera.krishnan.synth@example.com",
            "location": "Bengaluru",
            "notice_period": "Immediate",
            "ctc": "12.5 LPA",
            "is_fresher": False,
            "skills": ["React", "TypeScript", "Python", "FastAPI", "SQL", "PostgreSQL", "Docker", "Pytest"],
            "exp": [
                ("Junior Full-Stack Engineer", "Nirmaan Tech", "2023-02", "Present",
                 "Built vendor portal in React + TypeScript backed by FastAPI and PostgreSQL; wrote automated pytest suites and Dockerfiles."),
            ],
            "projects": ["SplitBill SaaS: full-stack TypeScript + FastAPI app deployed on AWS"],
        },

        # --- 6 Hidden Gems (low exact JD keyword density, high transferable engineering depth) ---
        {
            "id": "syn-009",
            "name": "Siddharth Verma",
            "email": "siddharth.verma.synth@example.com",
            "location": "Bengaluru",
            "notice_period": "Immediate",
            "ctc": "11 LPA",
            "is_fresher": False,
            "skills": ["Vue 3", "JavaScript", "Go", "Flask", "MySQL", "Kubernetes", "Automated Testing"],
            "exp": [
                ("Product Builder", "Veloce Systems", "2022-04", "Present",
                 "Sole engineer for B2B fleet telemetry portal in Vue 3 + Go/Flask; designed relational MySQL schemas, cut p99 query latency by 65%, and built end-to-end automated test suites."),
                ("Backend Intern", "ByteForge", "2021-06", "2021-12",
                 "Built REST microservices and containerized deployments for internal tools."),
            ],
            "projects": ["Built an interactive canvas workflow editor from scratch in modern JS and Go"],
        },
        {
            "id": "syn-010",
            "name": "Divya Deshmukh",
            "email": "divya.deshmukh.synth@example.com",
            "location": "Pune",
            "notice_period": "15 days",
            "ctc": "10.5 LPA",
            "is_fresher": False,
            "skills": ["Angular", "RxJS", "Ruby on Rails", "SQLite", "Linux", "CI/CD", "TDD"],
            "exp": [
                ("Full-Stack Craftsman", "ClearLedger", "2022-01", "Present",
                 "Owned accounting reconciliation UI in Angular and Rails REST backend; practiced strict TDD with 90% automated spec coverage and zero-downtime releases."),
            ],
            "projects": ["Open-source GST invoice validator with 1,200+ weekly downloads and full test suite"],
        },
        {
            "id": "syn-011",
            "name": "Arjun Sengupta",
            "email": "arjun.sengupta.synth@example.com",
            "location": "Kolkata",
            "notice_period": "Immediate",
            "ctc": "9 LPA",
            "is_fresher": False,
            "skills": ["SvelteKit", "Rust", "Python", "DuckDB", "WebSockets", "Unit Tests"],
            "exp": [
                ("Founding Engineer", "MetricPulse", "2023-01", "Present",
                 "Built 0-to-1 customer analytics studio in SvelteKit + Python/Rust; scaled data ingestion 10x, wrote comprehensive unit tests, and onboarded 40 paying teams."),
            ],
            "projects": ["StreamDiff: real-time JSON diff viewer and schema validator built in 48 hours"],
        },
        {
            "id": "syn-012",
            "name": "Neha Chawla",
            "email": "neha.chawla.synth@example.com",
            "location": "Gurugram",
            "notice_period": "Immediate",
            "ctc": "12 LPA",
            "is_fresher": False,
            "skills": ["Next.js", "GraphQL", "Java", "Spring Boot", "Oracle SQL", "JUnit", "Docker"],
            "exp": [
                ("Software Engineer", "CrediFlow", "2021-08", "Present",
                 "Built loan underwriting workbench with component-driven UI and Spring Boot + relational SQL services; reduced manual review time by 50% with automated JUnit checks."),
            ],
            "projects": ["Built a personal finance rule engine with GraphQL subscriptions and Docker Compose"],
        },
        {
            "id": "syn-013",
            "name": "Tarun Malhotra",
            "email": "tarun.malhotra.synth@example.com",
            "location": "Delhi NCR",
            "notice_period": "15 days",
            "ctc": "8.5 LPA",
            "is_fresher": False,
            "skills": ["Python", "Flask", "HTMX", "Tailwind", "SQLite", "Pytest", "Linux"],
            "exp": [
                ("Solo SaaS Maker", "FormCraft (Bootstrapped)", "2022-06", "Present",
                 "Designed, coded, tested, and operated a SaaS form-to-webhook platform serving 3,500 active users; wrote 200+ automated tests and optimized SQLite/SQL queries."),
            ],
            "projects": ["FormCraft: bootstrapped profitable micro-SaaS with Stripe billing and webhook retries"],
        },
        {
            "id": "syn-014",
            "name": "Ishita Banerjee",
            "email": "ishita.banerjee.synth@example.com",
            "location": "Bengaluru",
            "notice_period": "Immediate",
            "ctc": "11.5 LPA",
            "is_fresher": False,
            "skills": ["Preact", "JavaScript", "Elixir", "Phoenix", "Relational DB", "Docker", "Playwright"],
            "exp": [
                ("Product Engineer", "ChatLoop", "2022-02", "Present",
                 "Built low-latency support inbox in Preact and Phoenix; tuned relational DB indexes for 10x faster search and maintained Playwright regression tests."),
            ],
            "projects": ["Built an offline-first markdown knowledge graph with IndexedDB sync"],
        },

        # --- 4 Keyword-Stuffed Traps (lots of buzzwords, shallow/no real shipped proof or deal-breaker issues) ---
        {
            "id": "syn-015",
            "name": "Kunal Kapoor",
            "email": "kunal.kapoor.synth@example.com",
            "location": "Mumbai",
            "notice_period": "90 days",
            "ctc": "24 LPA",
            "is_fresher": False,
            "skills": ["React", "TypeScript", "Node.js", "Python", "FastAPI", "PostgreSQL", "Docker", "AWS", "GCP", "LLM", "CI/CD", "Kubernetes"],
            "exp": [
                ("Technical Coordinator", "OmniCorp Services", "2022-01", "Present",
                 "Coordinated agile standups and vendor meetings for React, TypeScript, Node.js, FastAPI, PostgreSQL, Docker, AWS, and LLM initiatives."),
            ],
            "projects": ["Followed online tutorials for React, TypeScript, FastAPI, PostgreSQL, and Docker"],
        },
        {
            "id": "syn-016",
            "name": "Riya Malhotra",
            "email": "riya.malhotra.synth@example.com",
            "location": "Noida",
            "notice_period": "120 days (Non-negotiable)",
            "ctc": "22 LPA",
            "is_fresher": False,
            "skills": ["React", "TypeScript", "Python", "Django", "PostgreSQL", "Docker", "Pytest", "CI/CD"],
            "exp": [
                ("Associate Consultant", "MegaConsult", "2021-06", "Present",
                 "Assisted client teams with documentation and ticket triage across React, TypeScript, Python, PostgreSQL, and Docker environments."),
            ],
            "projects": ["Created slide decks on CI/CD pipelines and LLM adoption"],
        },
        {
            "id": "syn-017",
            "name": "Aditya Joshi",
            "email": "aditya.joshi.synth@example.com",
            "location": "Pune",
            "notice_period": "95 days",
            "ctc": "20 LPA",
            "is_fresher": False,
            "skills": ["React", "TypeScript", "Node.js", "FastAPI", "PostgreSQL", "AWS", "Jest", "Docker"],
            "exp": [
                ("Senior Lead Architect Ninja", "Stealth Startup", "2023-08", "Present",
                 "Spearheaded synergy and scalable cloud-native transformation leveraging React, TypeScript, Node.js, FastAPI, PostgreSQL, Docker, and AWS."),
                ("Junior Intern", "LocalWeb", "2023-05", "2023-07",
                 "Updated static HTML pages and CSS."),
            ],
            "projects": ["Built a todo list app using React and Node.js"],
        },
        {
            "id": "syn-018",
            "name": "Pooja Verma",
            "email": "pooja.verma.synth@example.com",
            "location": "Hyderabad",
            "notice_period": "30 days",
            "ctc": "14 LPA",
            "is_fresher": False,
            "skills": ["React", "TypeScript", "Python", "FastAPI", "PostgreSQL", "Docker", "CI/CD", "LLM"],
            "exp": [
                ("Project Analyst", "InfoEdge Solutions", "2022-05", "Present",
                 "Prepared status reports and Jira boards for teams using React, TypeScript, FastAPI, PostgreSQL, and Docker. No direct coding responsibilities."),
            ],
            "projects": ["None listed"],
        },
    ]

    # --- Add 17 more diverse mid-tier, fresher, analyst, and timeline-flag profiles to reach 35 ---
    extra_specs = [
        ("syn-019", "Nikhil Gupta", "Bengaluru", "30 days", "10 LPA", False,
         ["React", "JavaScript", "Node.js", "MongoDB", "Express"],
         [("Frontend Developer", "ShopEase", "2022-09", "Present", "Built React storefront components and integrated Node.js/MongoDB cart APIs.")],
         ["E-commerce UI kit in React"]),
        ("syn-020", "Tanvi Kulkarni", "Mumbai", "Immediate", "6 LPA", True,
         ["Python", "SQL", "Pandas", "Streamlit", "PostgreSQL", "React"],
         [("Data & Web Intern", "GrowthLoop", "2024-01", "2024-06", "Built SQL cohort queries, Python/pandas ETL scripts, and an internal Streamlit dashboard.")],
         ["Churn Predictor: Python + SQL + Streamlit dashboard for SaaS retention"]),
        ("syn-021", "Saurabh Mishra", "Noida", "45 days", "12 LPA", False,
         ["Python", "SQL", "Power BI", "Pandas", "NumPy", "A/B Testing"],
         [("Product Data Analyst", "PayZapp", "2022-04", "Present", "Wrote complex SQL window-function queries and Python/pandas notebooks; built Power BI funnel dashboards.")],
         ["Funnel Drop-off Analyzer in Python and SQL"]),
        ("syn-022", "Kavya Menon", "Kochi", "15 days", "9.5 LPA", False,
         ["React", "TypeScript", "SQL", "Python", "Figma"],
         [("UI Engineer", "PixelCraft", "2022-07", "Present", "Built accessible React + TypeScript design system used across 4 internal apps.")],
         ["Design token generator in TypeScript"]),
        ("syn-023", "Harshvardhan Singh", "Jaipur", "Immediate", "5.5 LPA", True,
         ["Python", "FastAPI", "SQL", "Docker", "HTML", "CSS"],
         [("Backend Trainee", "CodeNest", "2024-02", "2024-08", "Built FastAPI CRUD services with SQLite/PostgreSQL and Docker Compose.")],
         ["URL shortener API in FastAPI with pytest"]),
        ("syn-024", "Shreya Chatterjee", "Kolkata", "30 days", "11 LPA", False,
         ["Node.js", "Express", "PostgreSQL", "React", "Jest"],
         [("Backend Engineer", "LogiTrack", "2022-01", "Present", "Designed PostgreSQL schemas and Node.js REST APIs; wrote Jest unit tests.")],
         ["Fleet webhook dispatcher in Node.js"]),
        ("syn-025", "Manish Tiwari", "Bengaluru", "60 days", "15 LPA", False,
         ["React", "TypeScript", "Python", "AWS", "PostgreSQL"],
         [("Software Engineer", "CloudNine", "2023-06", "Present", "Maintained React + TypeScript billing pages and Python lambdas on AWS."),
          ("Developer", "EarlyTech", "2020-01", "2021-05", "Built internal CRUD tools in Python.")],
         ["AWS cost alert bot in Python"]),  # Note: 2-year gap 2021-05 to 2023-06 for red flag test
        ("syn-026", "Deepika Rao", "Hyderabad", "Immediate", "13 LPA", False,
         ["SQL", "Python", "Pandas", "Metabase", "dbt", "Amplitude"],
         [("Growth Analyst", "ZingMedia", "2021-10", "Present", "Owned SQL/dbt models, Python retention scripts, and Metabase growth dashboards; ran 18 A/B tests.")],
         ["Self-serve cohort explorer in Streamlit + DuckDB"]),
        ("syn-027", "Gaurav Bansal", "Gurugram", "30 days", "16 LPA", False,
         ["React", "Node.js", "PostgreSQL", "Docker", "TypeScript"],
         [("Full-Stack Engineer", "AlphaWave", "2022-06", "Present", "Built React/TypeScript admin console and Node.js APIs."),
          ("Full-Stack Consultant", "BetaSoft", "2022-03", "2023-02", "Developed PostgreSQL reporting APIs in Node.js.")],  # Overlapping dates
         ["Automated invoice PDF generator"]),
        ("syn-028", "Nandini Joshi", "Pune", "Immediate", "7 LPA", True,
         ["React", "TypeScript", "Node.js", "SQL", "Git"],
         [("Software Intern", "TechSpark", "2024-03", "2024-09", "Implemented React + TypeScript forms and Node.js REST endpoints.")],
         ["Campus placement tracker in React + Node.js"]),
        ("syn-029", "Abhishek Yadav", "Lucknow", "15 days", "8 LPA", False,
         ["Python", "Django", "SQL", "Bootstrap", "Celery"],
         [("Python Developer", "AgriTech", "2022-08", "Present", "Built Django + PostgreSQL inventory APIs and Celery background workers.")],
         ["Crop price scraper and alert service in Python"]),
        ("syn-030", "Swati Deshpande", "Pune", "30 days", "14 LPA", False,
         ["SQL", "Tableau", "Python", "Pandas", "Mixpanel"],
         [("Senior Data Analyst", "ShopVista", "2021-05", "Present", "Built SQL attribution queries, Python automation scripts, and Tableau executive dashboards.")],
         ["Marketing attribution simulator in Python"]),
        ("syn-031", "Rajeshwari Iyer", "Chennai", "Immediate", "12 LPA", False,
         ["React", "TypeScript", "FastAPI", "PostgreSQL", "Docker"],
         [("Full-Stack Developer", "EduPulse", "2022-11", "Present", "Built quiz builder in React + TypeScript and FastAPI + PostgreSQL backend.")],
         ["Flashcard spaced-repetition app"]),
        ("syn-032", "Varun Khanna", "Delhi", "45 days", "11 LPA", False,
         ["Java", "Spring", "MySQL", "HTML", "JavaScript"],
         [("Backend Developer", "BankCore", "2021-09", "Present", "Developed Spring Boot REST APIs and MySQL queries for internal banking workflows.")],
         ["Ledger audit CLI in Java"]),
        ("syn-033", "Aishwarya Patel", "Ahmedabad", "Immediate", "6.5 LPA", True,
         ["Python", "Pandas", "SQL", "Power BI", "Excel"],
         [("Analytics Intern", "RetailIQ", "2024-01", "2024-07", "Cleaned sales datasets with Python/pandas and built SQL + Power BI reports.")],
         ["IPL match outcome exploratory notebook"]),
        ("syn-034", "Pranav Kulkarni", "Bengaluru", "15 days", "15.5 LPA", False,
         ["React", "TypeScript", "Node.js", "PostgreSQL", "AWS", "Pytest"],
         [("Product Engineer", "DevFlow", "2022-02", "Present", "Built collaborative kanban in React/TypeScript and Node.js + PostgreSQL APIs; deployed on AWS.")],
         ["Open-source webhook inspector"]),
        ("syn-035", "Zoya Khan", "Mumbai", "Immediate", "10 LPA", False,
         ["React", "JavaScript", "Python", "FastAPI", "PostgreSQL"],
         [("Software Engineer", "HealthSync", "2023-01", "Present", "Developed React patient intake UI and FastAPI + PostgreSQL endpoints.")],
         ["Symptom triage form builder"]),
    ]

    for item in extra_specs:
        rid, name, loc, np, ctc, fresher, skills, exp, projs = item
        archetypes.append({
            "id": rid,
            "name": name,
            "email": f"{name.lower().replace(' ', '.')}.synth@example.com",
            "location": loc,
            "notice_period": np,
            "ctc": ctc,
            "is_fresher": fresher,
            "skills": skills,
            "exp": exp,
            "projects": projs,
        })

    resumes: list[Resume] = []
    for a in archetypes:
        exp_items = [
            ExperienceItem(title=t, company=c, start=s, end=e, summary=sm)
            for t, c, s, e, sm in a["exp"]
        ]
        exp_lines = "\n".join(
            f"- {e.title} at {e.company} ({e.start} - {e.end}): {e.summary}"
            for e in exp_items
        )
        proj_lines = "\n".join(f"- {p}" for p in a["projects"])
        raw_text = (
            f"{a['name']}\n"
            f"Location: {a['location']} | Notice Period: {a['notice_period']} | "
            f"CTC: {a['ctc']} | Status: {'Fresher' if a['is_fresher'] else 'Experienced'}\n"
            f"Email: {a['email']}\n"
            f"Skills: {', '.join(a['skills'])}\n\n"
            f"Experience:\n{exp_lines}\n\n"
            f"Projects:\n{proj_lines}\n"
        )
        resumes.append(
            Resume(
                id=a["id"],
                name=a["name"],
                email=a["email"],
                skills=a["skills"],
                experience=exp_items,
                projects=a["projects"],
                notice_period=a["notice_period"],
                ctc=a["ctc"],
                location=a["location"],
                is_fresher=a["is_fresher"],
                raw_text=raw_text,
                is_synthetic=True,
            )
        )
    return resumes
