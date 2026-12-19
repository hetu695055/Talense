from __future__ import annotations

CURATED_PLATFORMS = [
    {
        "platform": "LinkedIn",
        "audience_type": "Professionals, tech & corporate talent across India and global hubs",
        "free_or_paid": "Freemium (1 free slot / promoted pay-per-click)",
        "fresher_vs_experienced": "Best for 1-10+ years experienced; good for early-career tech",
        "best_for": ["tech", "non-tech", "startup", "product", "experienced"],
        "approximate_cost": "Free basic slot; ~INR 800-2,500/day approximate for promoted posts",
    },
    {
        "platform": "Naukri",
        "audience_type": "Largest active Indian job-seeker pool across IT, engineering, and operations",
        "free_or_paid": "Paid plans (free trial/limited SMB tiers available)",
        "fresher_vs_experienced": "Strongest for 1-12 years experienced in India; supports notice-period filters",
        "best_for": ["tech", "non-tech", "experienced", "india"],
        "approximate_cost": "~INR 1,650-5,000 per job post approximate (varies by pack)",
    },
    {
        "platform": "Wellfound",
        "audience_type": "Startup-oriented engineers, designers, and product builders",
        "free_or_paid": "Free basic listing; paid promote/boost",
        "fresher_vs_experienced": "0-6 years; high signal for product startups",
        "best_for": ["startup", "tech", "product", "early-career"],
        "approximate_cost": "Free standard post; ~USD 99-250/month approximate for boosted reach",
    },
    {
        "platform": "Internshala",
        "audience_type": "College students, freshers, and 0-1 year early-career applicants in India",
        "free_or_paid": "Free basic internship/fresher posts; paid fast-track",
        "fresher_vs_experienced": "Best for internships and freshers (0-1 year)",
        "best_for": ["internship", "fresher", "tech", "non-tech", "startup"],
        "approximate_cost": "Free basic tier; ~INR 1,000-3,000/month approximate for premium",
    },
    {
        "platform": "Indeed",
        "audience_type": "Broad aggregator across metro and Tier-2/3 Indian cities",
        "free_or_paid": "Free organic post; optional sponsored CPC",
        "fresher_vs_experienced": "Both freshers and experienced (0-8 years)",
        "best_for": ["non-tech", "tech", "operations", "fresher", "experienced"],
        "approximate_cost": "Free organic; ~INR 300-1,200/day approximate when sponsored",
    },
    {
        "platform": "foundit",
        "audience_type": "Mid-to-senior corporate & IT professionals in India/APAC",
        "free_or_paid": "Paid listing & database access",
        "fresher_vs_experienced": "2-10 years experienced",
        "best_for": ["tech", "non-tech", "experienced", "enterprise"],
        "approximate_cost": "~INR 2,000-6,000 per posting approximate",
    },
    {
        "platform": "Company Careers Page",
        "audience_type": "High-intent direct applicants, referrals, and employer-brand followers",
        "free_or_paid": "Free (owned channel)",
        "fresher_vs_experienced": "All levels (fresher to senior)",
        "best_for": ["tech", "non-tech", "startup", "internship", "fresher", "experienced"],
        "approximate_cost": "Free (INR 0 direct media cost; ATS/hosting only, approximate)",
    },
]

TRUSTED_SKILL_SOURCES = {
    "react": ("Official React Docs", "https://react.dev/learn"),
    "typescript": ("TypeScript Handbook", "https://www.typescriptlang.org/docs/"),
    "node.js": ("Node.js Official Guides", "https://nodejs.org/en/learn/getting-started/introduction-to-nodejs"),
    "python": ("Python Official Tutorial", "https://docs.python.org/3/tutorial/"),
    "fastapi": ("FastAPI Official Docs", "https://fastapi.tiangolo.com/tutorial/"),
    "sql": ("freeCodeCamp Relational Databases", "https://www.freecodecamp.org/learn/relational-database/"),
    "postgresql": ("PostgreSQL Official Docs", "https://www.postgresql.org/docs/current/tutorial.html"),
    "docker": ("Docker Getting Started", "https://docs.docker.com/get-started/"),
    "testing": ("Testing Library Docs", "https://testing-library.com/docs/"),
    "system design": ("NPTEL Software Engineering", "https://nptel.ac.in/"),
    "default": ("freeCodeCamp Curriculum", "https://www.freecodecamp.org/learn/"),
}
