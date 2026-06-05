import json

def create_mappings(json_file):
    with open(json_file, 'r') as f:
        data = json.load(f)
    print(len(data))
    job_to_skills = {}
    skills_to_jobs = {}

    for entry in data:
        job_title = entry["jobTitle"]
        soft_skills = entry["softSkils"]
        hard_skills = entry["hardSkills"]
        
        all_skills = soft_skills + hard_skills
        
        # Creating the job_to_skills mapping
        job_to_skills[job_title] = {
            "soft skills": soft_skills,
            "hard skills": hard_skills
        }

        # Updating the skills_to_jobs mapping
        for skill in all_skills:
            if skill not in skills_to_jobs:
                skills_to_jobs[skill] = []
            skills_to_jobs[skill].append(job_title)

    return job_to_skills, skills_to_jobs

json_file = 'path_to_the_json_file'
job_to_skills, skills_to_jobs = create_mappings(json_file)

print(job_to_skills)
print(skills_to_jobs)