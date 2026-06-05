from nltk.stem import PorterStemmer
from nltk.corpus import stopwords
import time
import openai
import os

openai.api_key = os.getenv("OPENAI_API_KEY")


def extract_titles(paragraph, word_threshold=4):
    lines = paragraph.split("\n")
    titles = []
    for i, line in enumerate(lines):
        # Check if the line ends with a colon and has a new line after it
        line = line.strip()
        if len(line) > 0 and not line[0].isalpha():
            continue
        colon_pos = line.find(":")
        if colon_pos != -1 and i + 1 < len(lines) and lines[i + 1].strip() == "":
            if line:
                titles.append(line[:colon_pos])
        # Check if the number of words in the line is less than the word_threshold
        elif len(line.split()) < word_threshold:
            if line:
                titles.append(line)
    return titles


def get_json(jd_dict, paragraph):
    lines = paragraph.split("\n")
    #     title_iter = 0
    curr = None
    for line in lines:
        line = line.strip()
        colon_pos = line.find(":")
        if colon_pos != -1:
            line = line[:colon_pos]
        if line in jd_dict:
            #             title_iter += 1
            curr = line
        else:
            if curr:
                jd_dict[curr] += line
            else:
                jd_dict["Other"] += line
    return jd_dict


def get_gpt_response(prompt, model="gpt-3.5-turbo"):
    response_json = openai.ChatCompletion.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": "You wrote the job description for the company, and you can summarize and extract\
      soft and hard skills needed for that job from a given job description",
            },
            {"role": "user", "content": prompt},
        ],
        temperature=0.01,
    )
    return response_json


def get_job_skills(desc_data):
    # Model 1
    chat_cost = 0.002
    sample_data = "Senior Software Engineer\
Birmingham, AL \
6 Month CTH \
Our largest Auto, Property and Casualty Insurance client is seeking an experienced Java Developer \
that is capable of providing technical consulting for application software development or computing \
technologies within areas of expertise. This person will need to demonstrate a thorough knowledge of programming languages, \
identify and resolve complex technical problems, while working collaboratively with team members and mentoring junior developers.\
Our client offers an annual discretionary bonus along with benefits including Medical, Dental, Vision, 401k etc. \
If this is something you are interested in, please apply! \
Responsibilities: \
  * Keeps manager, project teams/managers and business customers informed of activities and problems within assigned areas of responsibility; refers matters beyond limits of authority to manager for direction. \
  * Recommends improvements to existing processes or proposes new ones, to improve the quality of project deliverables. \
  * Leads projects within specified technical disciplines; plans for the appropriate resources needed.\
  * Researches, evaluates, and recommends new technologies independently or with the architect's implementation. \
  * Establish or fine tune CI/CD pipelines and practices.\
Qualifications: \
  * 5+ Years of experience in software development. \
  * Software development experience (core languages: Java and JavaScript) in an agile environment using Test Driven Development methodology \
  * Ability to develop/refactor clean, and well-designed code \
  * Experience with developing/consuming Web Services (REST, SOAP) and APIs \
  * Experience with Data (SQL or similar query language) and data constructs (XML, JSON) \
  * Expert in JavaScript framework (Angular/React), NPM, HTML, CSS, Angular CLI, Git, RxJS, Responsive Design, Debugging, and Testing \
  * Expert in Java/Spring framework (Spring and Spring Boot) \
  * Bachelor's degree preferred"

    user_prompt = (
        'Question: Classify each paragraph into one of the three categories "Others", "Soft Skills", "Technical Skills". A paragraph will belong to category "Soft Skills" \
    if the text has many words about the soft skills preferred or required for the job. A paragraph will belong to category "Technical Skills" \
    if the text has many words about the Technical skills preferred or required for the job. Any paragraph that does not belong to these \
    two categories will be classified as "Others". And for each output, extract only the main keywords and summarize in one to three words. Here is the job description: '
        + sample_data
    )
    user_prompt += "\n Answer: Soft Skills: \n - Collaborative \n - Mentoring \n - Communication \n - Problem-solving \n - Leadership \n\n Technical Skills: \n - Programming languages \n - Technical problem-solving \n - CI/CD pipelines \n- Software development \n- Web Services (REST, SOAP) and APIs \n- Data (SQL or similar query language) and data constructs (XML, JSON) \n- JavaScript framework (Angular/React) \n- NPM \n- HTML \n- CSS \n- Angular \n- CLI \n- Git \n- RxJS \n- Responsive Design  \n- Debugging \n- Testing \n- Java/Spring framework (Spring and Spring Boot) \n\n Others: \n- Birmingham, AL location \n- 6 Month CTH contract \n- Auto, Property and Casualty Insurance industry \n- Annual discretionary bonus and benefits including Medical, Dental, Vision, 401k"
    user_prompt += "\n\n Question: Here is the job description:" + desc_data
    user_prompt += "Please note in the case the job description is an incomplete sentence, dont try to complete it."
    response = get_gpt_response(user_prompt)

    while not response.get("choices"):
        time.sleep(5)
        response = get_gpt_response(user_prompt, model="gpt-3.5-turbo")

    text_response = response["choices"][0]["message"]["content"]
    #     print(text_response)
    cost_1 = response["usage"]["total_tokens"] * chat_cost / 1000

    soft_skills = (
        text_response.split("Soft Skills:")[-1]
        .split("Technical Skills:")[0]
        .replace("- ", " ")
        .strip()
        .split("\n")
    )
    #     print(tech_skills)

    tech_skills = (
        text_response.split("Soft Skills:")[-1]
        .split("Technical Skills:")[-1]
        .split("Others")[0]
        .replace("- ", " ")
        .strip()
        .split("\n")
    )
    print(cost_1)

    return soft_skills, tech_skills


def flatten_list(lst):
    flattened = []
    for item in lst:
        if isinstance(item, list):
            flattened.extend(flatten_list(item))
        else:
            to_app = item.strip()
            if to_app:
                flattened.append(to_app.lower())
    return flattened


def create_skills():
    ps = PorterStemmer()
    stop_words = set(stopwords.words("english"))
    skills = set()
    others = set()
    skills_keys = [
        "Responsibility",
        "Duties",
        "Leadership",
        "Management",
        "Required",
        "Skills",
        "Qualifications",
        "Knowledge",
        "Abilities",
        "Education",
        "Key responsibilities include",
        "About you",
        "Job Description",
        "Primary Responsibilities Include",
        "Skills And Experience",
        "It would be a bonus if you’re familiar with",
        r"What you'll do",
        "Requirements",
        "What you need to bring",
        "Job Responsibilities",
        "Strong Plusses",
        r"What you'll bring",
        "Preferred Qualifications",
        "Ideal Profile",
        r"What you'll bring to the table",
        "Bonus points if you have",
        "What you’ll need",
        "Qualifications Needed",
        "Bonus points if you have",
    ]
    skills_keys = [key.split(" ") for key in skills_keys]
    skills_keys = flatten_list(skills_keys)
    # print(skills_keys)
    skills_keys = [ps.stem(key) for key in skills_keys if key not in stop_words]
    skills.update(skills_keys)
    print(skills)
    return skills


def check_keys(li_keys, skills):
    ps = PorterStemmer()
    for key in li_keys:
        #         print(key)
        key = ps.stem(key)
        if key in skills:
            return "skills"
    return "other"


def get_skills(json, skills):
    soft_skills = []
    hard_skills = []
    extracted_keys = set()
    for key in json.keys():
        if check_keys(key.split(), skills) == "skills":
            #             if len(json[key].split())>10:
            soft_skill, hard_skill = get_job_skills(json[key])
            print(json[key])
            print(soft_skill)
            print(hard_skill)
            soft_skills.append(soft_skill)
            hard_skills.append(hard_skill)
            extracted_keys.add(key)
    return flatten_list(soft_skills), flatten_list(hard_skills), extracted_keys


# print(json)
# get_skills(json, skills)


def evaluate(skills_dice, skills):
    count = 0
    if not skills_dice:
        return 1
    print(skills)
    string = ""
    for key in skills:
        string += f"{key} "
    # Add key split
    skills_dice = [skill_dice.strip().split() for skill_dice in skills_dice]
    skills_dice = flatten_list(skills_dice)
    print(skills_dice)
    for i in range(len(skills_dice)):
        if string.find(skills_dice[i].lower()) != -1:
            count += 1
    #             print("here")
    #         print(count)
    return count / len(skills_dice)
