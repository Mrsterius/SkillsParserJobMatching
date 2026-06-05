employment_types = {
    "FULL_TIME": r"full[-_ ]?time",
    "CONTRACTOR": r"contractor",
    "TEMPORARY": r"temporary",
    "PART_TIME": r"part[-_ ]?time",
    "INTERN": r"intern",
    # 'OTHER': r'other',
    "Third_Party": r"third[-_ ]?party",
}

employer_types = {
    "Direct_Hire": r"direct[-_ ]?hire",
    "Recruiter": r"recruiter",
    "OTHER": r"other",
}

job_types = {
    "On-Site": r"on[-_ ]?site",
    "Remote": r"remote",
    "Hybrid": r"hybrid",
    # 'Third-Party': r'third[-_ ]?party',
}

required_cols = [
    "aboutCompany",
    "address",
    "applyLink",
    "companyName",
    "companyWebsite",
    # "jobDescription",
    "industry",
    "jobLink",
    "jobLocation",
    "jobTitle",
    "postedDate",
    "searchedJobTitle",
    "source",
    "country",
    "employerType",
    "employmentType",
    "experienceLevel",
    "jobType",
    "minSalary",
    "maxSalary",
    "payCurrency",
    "minExperience",
    "maxExperience",
]


columns_to_fill = {
    "jobDescription": "string",
    "experienceLevel": "list",
    "country": "string",
    "employmentType": "list",
    "jobType": "list",
    "employerType": "list",
    "minSalary": "string",
    "minExperience": "string",
}
