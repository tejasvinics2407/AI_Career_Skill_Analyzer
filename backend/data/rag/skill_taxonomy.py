
# Seven-category skill taxonomy for the RAG job matcher.
# Mappings are curated from the extracted job requirements.
# Related/foundation mappings are suggestions, not guaranteed equivalences.

SKILL_ALIASES = {
    # BUSINESS & MANAGEMENT
    "project management": ["program management"],
    "recruitment": [
        "full recruiting cycle management",
        "recruiting outreach and networking",
    ],
    "talent acquisition": [
        "talent sourcing strategies",
        "full recruiting cycle management",
    ],
    "applicant tracking systems": [
        "applicant tracking system",
        "applicant tracking system (ats)",
        "ats",
    ],
    "requirements management": [
        "requirements definition and management systems and methodologies",
    ],
    "business analysis": [
        "customer business needs interpretation and translation into application and operational requirements",
    ],
    "market research": ["market analysis"],
    "stakeholder communication": [
        "influencing key stakeholders",
        "written and oral communication skills",
    ],
    "financial projections": ["financial projections"],
    "excel": ["microsoft excel"],
    "sql": ["sql"],

    # EDUCATION & RESEARCH
    "teaching": ["strong content knowledge"],
    "classroom management": ["classroom management"],
    "subject knowledge": ["strong content knowledge"],
    "collaboration": ["collaboration"],
    "lesson planning": ["preparing lessons"],

    # ENGINEERING & MANUFACTURING
    "six sigma": ["6 sigma tools", "six-sigma techniques"],
    "root cause analysis": [
        "root cause analysis (rca)",
        "define problems and drive to root cause and effective corrective action",
    ],
    "preventive maintenance": ["preventive maintenance optimization"],
    "predictive maintenance": ["predictive maintenance (pdm)"],
    "plc": ["basic understanding of plc"],
    "industrial electrical systems": ["industrial electrical"],
    "instrumentation": [
        "instrumentation setup, programming, and troubleshooting",
    ],
    "troubleshooting": [
        "integrated controls design and troubleshooting",
        "instrumentation setup, programming, and troubleshooting",
    ],
    "mechanical maintenance": [
        "rotating equipment maintenance and efficiency",
        "reliability centered maintenance",
    ],
    "precision machining": [
        "precision machining",
        "machining/metal removal/heat treatment/chemical treatment/metrology/ndt",
    ],
    "blueprint reading": ["ability to read blue prints"],
    "iso standards": [
        "iso standards",
        "iso 14001/ohsas 18001 management system development and administration",
    ],
    "reliability centered maintenance": [
        "reliability centered maintenance",
    ],

    # FINANCE & BANKING
    "financial modelling": ["develop robust financial models"],
    "financial modeling": ["develop robust financial models"],
    "quantitative analysis": [
        "numerical and statistical tools",
        "empirical analysis using large data sets",
    ],
    "statistics": ["numerical and statistical tools"],
    "financial data analysis": [
        "financial analysis",
        "empirical analysis using large data sets",
    ],
    "risk assessment": ["risk management", "credit risk evaluation"],
    "risk analysis": ["risk management", "credit risk evaluation"],
    "credit risk": ["credit risk evaluation"],
    "bookkeeping": [
        "bookkeeping",
        "accounts receivable and payable",
        "bank reconciliations",
    ],
    "accounts payable": ["accounts receivable and payable"],
    "accounts receivable": ["accounts receivable and payable"],
    "payroll": ["payroll processing"],
    "financial reporting": ["financial reporting"],
    "tax filing": ["sales tax filing"],
    "vba": ["vba programming"],

    # HEALTHCARE & LIFE SCIENCES
    "pharmaceutical sales": ["outside sales", "target development"],
    "pharmaceutical knowledge": [
        "ability to comprehend complex products of a scientific nature as well as mastering technical knowledge",
    ],
    "medical product knowledge": [
        "ability to study, retain, and present product information",
    ],
    "product presentation": [
        "deliver informative presentations based on targeted customer needs",
    ],
    "healthcare sales": [
        "outside sales",
        "customer base development and sustainment",
    ],
    "healthcare professional engagement": [
        "customer base development and sustainment",
        "influencing",
    ],
    "outside sales": ["outside sales"],
    "target development": ["target development"],

    # MARKETING, DESIGN & MEDIA
    "digital marketing": ["digital strategy", "search & social marketing"],
    "seo": ["search & social marketing"],
    "sem": ["google adwords", "facebook ads manager"],
    "social media marketing": [
        "social media management",
        "social media platforms management",
    ],
    "social media management": [
        "social media management",
        "social media platforms management",
    ],
    "content marketing": [
        "content curation",
        "content design",
        "web content development",
    ],
    "content creation": [
        "content design",
        "web content development",
        "content curation",
    ],
    "content writing": ["web copywriting", "writing for the web"],
    "digital analytics": [
        "digital analytics",
        "analytics dashboard development",
    ],
    "google analytics": ["google analytics"],
    "campaign management": [
        "campaign optimization",
        "site and campaign marketing metrics definition",
    ],
    "campaign optimization": ["campaign optimization"],
    "ab testing": ["a/b testing", "mvt testing"],
    "a/b testing": ["a/b testing", "mvt testing"],
    "user experience design": [
        "designing and documenting user experiences",
        "understanding of user experience design and creative",
    ],
    "ui design": ["user interface and visual design"],
    "ux research": ["user research"],
    "wireframing": ["wireframing and prototyping"],
    "web design": [
        "web design understanding",
        "web and mobile design principles",
    ],
    "graphic design": [
        "graphic, ux/ui and/or transmedia design",
        "design visual theory",
    ],
    "data analysis": [
        "data analysis",
        "marketing and acquisition metrics analysis (cpa, cpl, cpc, ltv, churn)",
    ],

    # TECHNOLOGY & IT
    "c sharp": ["c#"],
    "dotnet": [".net"],
    "javascript": ["javascript"],
    "web development": [
        "web development",
        "database and web development and optimization",
    ],
    "database development": [
        "database design",
        "database and web development and optimization",
    ],
    "database design": ["database design"],
    "gis": [
        "arcgis background",
        "gis system implementation and deployment",
        "qgis and open source gis development",
    ],
    "arcgis": [
        "arcgis background",
        "arcgis",
        "arcgis sde/server",
    ],
    "qgis": ["qgis and open source gis development", "qgis"],
    "spatial analysis": ["spatial analysis and map composition"],
    "remote sensing": ["photogrammetric / remote sensing knowledge"],
    "software testing": [
        "quality assurance testing",
        "testing & debugging software",
    ],
    "data modeling": ["data modeling"],
    "sql server": ["sql server"],
    "python": ["python"],
    "html": ["html5", "html (web authoring)"],
    "css": ["css", "html/css"],
    "php": ["php experience"],
}

# Related skills are not identical to the query skill.
# Values are relevance weights, not probabilities.

RELATED_SKILLS = {
    "financial modelling": {"develop robust financial models": 1.0},
    "financial modeling": {"develop robust financial models": 1.0},
    "quantitative analysis": {
        "numerical and statistical tools": 0.9,
        "empirical analysis using large data sets": 0.8,
    },
    "statistics": {"numerical and statistical tools": 0.9},
    "risk assessment": {
        "risk management": 0.9,
        "credit risk evaluation": 0.9,
    },
    "pharmaceutical knowledge": {
        "ability to comprehend complex products of a scientific nature as well as mastering technical knowledge": 0.9,
    },
    "medical product knowledge": {
        "ability to study, retain, and present product information": 0.9,
    },
    "product presentation": {
        "deliver informative presentations based on targeted customer needs": 1.0,
    },
    "seo": {"search & social marketing": 0.9},
    "digital marketing": {"digital strategy": 0.9},
    "social media marketing": {"social media management": 1.0},
    "social media management": {
        "social media platforms management": 1.0,
    },
    "user experience design": {
        "designing and documenting user experiences": 1.0,
        "usability principles": 0.8,
    },
    "software testing": {
        "quality assurance testing": 1.0,
        "testing & debugging software": 1.0,
    },
    "root cause analysis": {
        "define problems and drive to root cause and effective corrective action": 1.0,
    },
    "six sigma": {
        "six-sigma techniques": 1.0,
        "6 sigma tools": 1.0,
    },
    "gis": {
        "arcgis background": 0.9,
        "qgis and open source gis development": 0.9,
    },
}

# Foundation matches are deliberately conservative and receive
# a lower score than exact or related matches.

FOUNDATION_SKILLS = {
    "statistics": ["quantitative analysis"],
    "html": ["web development"],
    "css": ["web development"],
    "communication": ["product presentation"],
    "data analysis": ["digital analytics"],
    "bookkeeping": ["financial reporting"],
}

GENERIC_SKILLS = {
    "communication",
    "interpersonal skills",
    "leadership",
    "teamwork",
    "time management",
    "excel",
    "microsoft office",
}
