import streamlit as st
import matplotlib.pyplot as plt
import re
import PyPDF2

#new nlp
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from fuzzywuzzy import fuzz

st.set_page_config(page_title="PathFinder AI - AI Skills Gap Analyzer", layout="centered")

# -------------------------
# 🎨 Custom UI Styling
# -------------------------

st.markdown("""
<style> 
html, body, [class*="css"]  {
    font-family: 'Poppins', sans-serif;
}

.stApp {
    background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);
    color: white;
}

div[data-testid="stVerticalBlock"] {
    background: rgba(255, 255, 255, 0.08);
    backdrop-filter: blur(20px);
    border-radius: 20px;
    padding: 30px;
    box-shadow: 0 0 40px rgba(0, 0, 0, 0.4);
}

.stButton>button {
    width: 100%;
    padding: 14px;
    border-radius: 12px;
    background: linear-gradient(45deg, #00c6ff, #0072ff);
    color: white;
    font-size: 16px;
    font-weight: 600;
    border: none;
}

.stButton>button:hover {
    transform: scale(1.05);
    box-shadow: 0 0 20px #00c6ff;
}

.matched {
    background-color: #00c853;
    padding: 6px 12px;
    border-radius: 20px;
    margin: 5px;
    display: inline-block;
}

.missing {
    background-color: #d50000;
    padding: 6px 12px;
    border-radius: 20px;
    margin: 5px;
    display: inline-block;
}
</style>
""", unsafe_allow_html=True)

# -------------------------
# 🎯 Title Section
# -------------------------

st.markdown("<h1 style='text-align:center;'>🎯 PathFinder AI</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center;'>AI-Powered Career Navigation System</p>", unsafe_allow_html=True)

# -------------------------
# 1️⃣ Student Input
# -------------------------

name = st.text_input("Enter your Name")
cgpa = st.slider("Select your CGPA", 0.0, 10.0)

student_skills_input = st.text_area("Enter your Skills (comma or new line separated)")

uploaded_cert_pdf = st.file_uploader("Upload Certificate PDF", type=["pdf"])

job_role = st.selectbox(
    "Select Job Role",
    ["Data Analyst", "Software Developer", "AI Engineer",
     "Machine Learning Engineer", "Data Scientist",
     "Cloud Engineer", "Cybersecurity Analyst", "DevOps Engineer",
     "Generative AI Engineer","Data Engineer","Full Stack Developer",
     "Business Intelligence Analyst","Ethical Hacker","Site Reliability Engineer",
     "AI Research Engineer","Mobile App Developer"]
)

# -------------------------
# 2️⃣ Job Role Skill Database
# -------------------------

job_roles = {
    "Data Analyst": ["python", "sql", "excel", "power bi", "statistics"],
    "Software Developer": ["python", "java", "dsa", "git", "sql"],
    "AI Engineer": ["python", "machine learning", "deep learning", "nlp", "tensorflow"],
    "Machine Learning Engineer": ["python", "machine learning", "deep learning", "sql", "model deployment", "probability", "statistics"],
    "Data Scientist": ["python","r", "machine learning", "statistics & probability", "sql", "data visualization"],
    "Cloud Engineer": ["cloud fundamentals","aws basics","linux basics","networking basics",
                       "virtual machines", "docker basics", "basic scripting",
                       "devops fundamentals","cloud security basics","monitoring tools"],
    "Cybersecurity Analyst": ["cybersecurity basics","network fundamentals","linux basics",
                              "security tools basics","vulnerability scanning",
                              "ethical hacking basics", "incident handling basics",
                              "firewall basics","cryptography basics","risk awareness"],
    "DevOps Engineer": ["linux basics","cloud fundamentals","docker basics",
                        "kubernetes basics","ci/cd basics","scripting basics",
                        "monitoring tools", "devops culture"],
    "Generative AI Engineer": [    
    "python",
    "llm",
    "transformers",
    "prompt engineering",
    "langchain",
    "fine tuning",
    "pytorch",
    "openai api"],
    
    "Data Engineer": [
    "python",
    "sql",
    "spark",
    "hadoop",
    "etl pipelines",
    "data warehousing",
    "airflow",
    "aws"],
    
    "Full Stack Developer": [
    "html",
    "css",
    "javascript",
    "react",
    "node.js",
    "mongodb",
    "api development",
    "git"],
    
    "Business Intelligence Analyst": [
    "power bi",
    "tableau",
    "sql",
    "data modeling",
    "excel",
    "dashboard design"],
    
    "Ethical Hacker": [
    "penetration testing",
    "kali linux",
    "network security",
    "metasploit",
    "vulnerability assessment",
    "cryptography"],
    
    "Site Reliability Engineer": [
    "linux",
    "docker",
    "kubernetes",
    "monitoring tools",
    "cloud platforms",
    "scripting",
    "ci/cd"],
    
    "AI Research Engineer": [
    "python",
    "deep learning",
    "neural networks",
    "research papers",
    "tensorflow",
    "pytorch",
    "mathematics"],
    
    "Mobile App Developer": [
    "flutter",
    "react native",
    "android development",
    "swift",
    "firebase",
    "api integration"]
    
    
    
    
}
def suggest_best_role(user_text):

    user_skills = re.split(r"[,\n]+", user_text)
    user_skills = [s.strip() for s in user_skills if s.strip() != ""]

    best_role = None
    best_score = 0

    for role, skills in job_roles.items():
        match_count = 0

        for skill in skills:

            if len(skill) <= 2:
                continue

            if skill in user_skills:
                match_count += 1

            elif len(skill) > 2 and fuzz.partial_ratio(skill, user_text) > 90:
                match_count += 1

        score = (match_count / len(skills)) * 100

        if score > best_score:
            best_score = score
            best_role = role

    if best_score < 40:
        return None, 0

    return best_role, best_score

# -------------------------
# 3️⃣ Recommendations
# -------------------------

recommendations = {
    "Data Scientist": {
        "advanced_skills": ["tableau", "pandas", "numpy", "scikit-learn"],
        "certifications": ["Google Data Analytics", "IBM Data Science"],
    },
    "Cloud Engineer": {
        "advanced_skills": ["aws solution architect", "terraform", "kubernetes"],
        "certifications": ["AWS Certified Solutions Architect", "Azure Administrator"],
    },
    "AI Engineer": {
        "advanced_skills": ["transformers", "pytorch", "llms"],
        "certifications": ["DeepLearning.AI Certification"],
    },
    "Machine Learning Engineer": {
        "advanced_skills": ["mlops", "docker", "model monitoring"],
        "certifications": ["TensorFlow Developer Certificate"],
    },
    "Cybersecurity Analyst": {
        "advanced_skills": ["penetration testing", "siem tools", "soc operations"],
        "certifications": ["CEH", "CompTIA Security+"],
    },
    "DevOps Engineer": {
        "advanced_skills": ["ansible", "jenkins", "terraform"],
        "certifications": ["Docker Certified Associate"],
    },
    "Software Developer": {
        "advanced_skills": ["system design", "api development", "microservices"],
        "certifications": ["Oracle Java Certification"],
    },
    "Data Analyst": {
        "advanced_skills": ["tableau", "advanced excel", "data cleaning"],
        "certifications": ["Google Data Analytics"],
    },
    "Generative AI Engineer": {
    "advanced_skills": ["rag systems","vector databases","model deployment","ai agents"],
    "certifications": ["DeepLearning.AI Generative AI","OpenAI API Developer Certification"],
    },
    "Data Engineer": {
    "advanced_skills": ["big data architecture","snowflake","databricks","kafka"],
    "certifications": ["Google Professional Data Engineer","AWS Data Analytics Certification"],
    },
    "Full Stack Developer": {
    "advanced_skills": [
        "system design",
        "microservices",
        "authentication systems",
        "cloud deployment"
    ],
    "certifications": [
        "Meta Front-End Developer",
        "Full Stack Web Development Certification"
    ],
    },
    "Business Intelligence Analyst": {
    "advanced_skills": [
        "advanced dax",
        "data storytelling",
        "predictive analytics"
    ],
    "certifications": [
        "Microsoft Power BI Certification",
        "Tableau Data Analyst Certification"
    ],
    },
    "Ethical Hacker": {
    "advanced_skills": [
        "red teaming",
        "soc operations",
        "advanced exploit development"
    ],
    "certifications": [
        "CEH",
        "CompTIA Security+"
    ],
    },
    "Site Reliability Engineer": {
    "advanced_skills": [
        "terraform",
        "cloud security",
        "observability tools"
    ],
    "certifications": [
        "AWS Certified DevOps Engineer",
        "Google Cloud DevOps Engineer"
    ],
    },
    "AI Research Engineer": {
    "advanced_skills": [
        "model optimization",
        "research publication",
        "advanced mathematics"
    ],
    "certifications": [
        "TensorFlow Developer Certificate",
        "DeepLearning Specialization"
    ],
    },
    "Mobile App Developer": {
    "advanced_skills": [
        "app security",
        "state management",
        "mobile ui/ux"
    ],
    "certifications": [
        "Google Associate Android Developer",
        "Flutter Developer Certification"
    ],
    },
    
}
# -------------------------
# 4 Job Application Links
# -------------------------

job_links = {
    "Data Scientist": {
        "LinkedIn": "https://www.linkedin.com/jobs/search/?keywords=Data%20Scientist",
        "Indeed": "https://www.indeed.com/jobs?q=Data+Scientist",
        "Naukri": "https://www.naukri.com/data-scientist-jobs"
    },
    "Cloud Engineer": {
        "LinkedIn": "https://www.linkedin.com/jobs/search/?keywords=Cloud%20Engineer",
        "Indeed": "https://www.indeed.com/jobs?q=Cloud+Engineer",
        "Naukri": "https://www.naukri.com/cloud-engineer-jobs"
    },
    "AI Engineer": {
        "LinkedIn": "https://www.linkedin.com/jobs/search/?keywords=AI%20Engineer",
        "Indeed": "https://www.indeed.com/jobs?q=AI+Engineer",
        "Naukri": "https://www.naukri.com/ai-engineer-jobs"
    },
    "Machine Learning Engineer": {
        "LinkedIn": "https://www.linkedin.com/jobs/search/?keywords=Machine%20Learning%20Engineer",
        "Indeed": "https://www.indeed.com/jobs?q=Machine+Learning+Engineer",
        "Naukri": "https://www.naukri.com/machine-learning-engineer-jobs"
    },
    "Cybersecurity Analyst": {
        "LinkedIn": "https://www.linkedin.com/jobs/search/?keywords=Cybersecurity%20Analyst",
        "Indeed": "https://www.indeed.com/jobs?q=Cybersecurity+Analyst",
        "Naukri": "https://www.naukri.com/cyber-security-analyst-jobs"
    },
    "DevOps Engineer": {
        "LinkedIn": "https://www.linkedin.com/jobs/search/?keywords=DevOps%20Engineer",
        "Indeed": "https://www.indeed.com/jobs?q=DevOps+Engineer",
        "Naukri": "https://www.naukri.com/devops-engineer-jobs"
    },
    "Software Developer": {
        "LinkedIn": "https://www.linkedin.com/jobs/search/?keywords=Software%20Developer",
        "Indeed": "https://www.indeed.com/jobs?q=Software+Developer",
        "Naukri": "https://www.naukri.com/software-developer-jobs"
    },
    "Data Analyst": {
        "LinkedIn": "https://www.linkedin.com/jobs/search/?keywords=Data%20Analyst",
        "Indeed": "https://www.indeed.com/jobs?q=Data+Analyst",
        "Naukri": "https://www.naukri.com/data-analyst-jobs"
    },
    "Generative AI Engineer": {
    "LinkedIn": "https://www.linkedin.com/jobs/search/?keywords=Generative%20AI%20Engineer",
    "Indeed": "https://www.indeed.com/jobs?q=Generative+AI+Engineer",
    "Naukri": "https://www.naukri.com/generative-ai-engineer-jobs"
    },
    "Data Engineer": {
    "LinkedIn": "https://www.linkedin.com/jobs/search/?keywords=Data%20Engineer",
    "Indeed": "https://www.indeed.com/jobs?q=Data+Engineer",
    "Naukri": "https://www.naukri.com/data-engineer-jobs"
    },
    "Full Stack Developer": {
    "LinkedIn": "https://www.linkedin.com/jobs/search/?keywords=Full%20Stack%20Developer",
    "Indeed": "https://www.indeed.com/jobs?q=Full+Stack+Developer",
    "Naukri": "https://www.naukri.com/full-stack-developer-jobs"
    },
    "Business Intelligence Analyst": {
    "LinkedIn": "https://www.linkedin.com/jobs/search/?keywords=Business%20Intelligence%20Analyst",
    "Indeed": "https://www.indeed.com/jobs?q=Business+Intelligence+Analyst",
    "Naukri": "https://www.naukri.com/business-intelligence-analyst-jobs"
    },
    "Ethical Hacker": {
    "LinkedIn": "https://www.linkedin.com/jobs/search/?keywords=Ethical%20Hacker",
    "Indeed": "https://www.indeed.com/jobs?q=Ethical+Hacker",
    "Naukri": "https://www.naukri.com/ethical-hacker-jobs"
    },
    "Site Reliability Engineer": {
    "LinkedIn": "https://www.linkedin.com/jobs/search/?keywords=Site%20Reliability%20Engineer",
    "Indeed": "https://www.indeed.com/jobs?q=Site+Reliability+Engineer",
    "Naukri": "https://www.naukri.com/site-reliability-engineer-jobs"
    },
    "AI Research Engineer": {
    "LinkedIn": "https://www.linkedin.com/jobs/search/?keywords=AI%20Research%20Engineer",
    "Indeed": "https://www.indeed.com/jobs?q=AI+Research+Engineer",
    "Naukri": "https://www.naukri.com/ai-research-engineer-jobs"
    },
    "Mobile App Developer": {
    "LinkedIn": "https://www.linkedin.com/jobs/search/?keywords=Mobile%20App%20Developer",
    "Indeed": "https://www.indeed.com/jobs?q=Mobile+App+Developer",
    "Naukri": "https://www.naukri.com/mobile-app-developer-jobs"
    },   
}

def is_skill_matched(user_text, skill, threshold=0.3):
    vectorizer = TfidfVectorizer().fit([user_text, skill])
    vectors = vectorizer.transform([user_text, skill])
    similarity = cosine_similarity(vectors[0:1], vectors[1:2])
    return similarity[0][0] > threshold
# -------------------------
# 4️⃣ Analyze Button
# -------------------------
if st.button("Analyze My Profile"):
    if not name.strip():
        st.error("⚠ Name is required to analyze profile")
        st.stop()
    
    certificate_skill_map = {
    "ibm data science": ["python", "machine learning", "data visualization"],
    "google data analytics": ["sql", "excel", "statistics"],
    "aws certified solutions architect": ["aws basics", "cloud fundamentals"],
    "tensorflow developer": ["deep learning", "machine learning"]
}
    # -------------------------
    # 📄 Extract text from uploaded PDF
    # -------------------------
    pdf_text = ""
    detected_cert_title = None
    cert_skills_from_pdf = []

    if uploaded_cert_pdf is not None:
        pass
    else:
        try:
            pdf_reader = PyPDF2.PdfReader(uploaded_cert_pdf)
            for page in pdf_reader.pages:
                text = page.extract_text()
                if text:
                    pdf_text += text

            pdf_text = pdf_text.lower()
            # -------------------------
            # 🎓 Detect Certificate Title
            # -------------------------
            detected_cert_title = None
            cert_skills_from_pdf = []

            for cert_title, skills_list in certificate_skill_map.items():
                similarity = fuzz.partial_ratio(cert_title, pdf_text)
                if similarity > 80:
                    detected_cert_title = cert_title
                    cert_skills_from_pdf.extend(skills_list)
                    break
                
            if detected_cert_title:
                st.success(f"🎓 Detected Certificate: {detected_cert_title.title()}")
            else:
                st.error("❌ Certificate uploaded but not recognized.")
        except:
            st.error("❌ Error reading the upload ")

    # Process Skills
    student_skill_list = re.split(r"[,\n]+", student_skills_input)
    student_skill_list = [skill.strip().lower() for skill in student_skill_list if skill.strip() != ""]

    # Process Certifications
    

    required_skills = [skill.lower() for skill in job_roles[job_role]]
    required_certs = [cert.lower() for cert in recommendations[job_role]["certifications"]]

    matched_skills = []
    missing_skills = []

    user_full_text = student_skills_input.lower()
    # 🔥 AUTO ROLE SUGGESTION
    suggested_role, role_score = suggest_best_role(user_full_text)
    st.info(f"🤖 Suggested Role Based On Skills: {suggested_role} ({round(role_score,1)}% match)")
    if role_score > 60:
        job_role = suggested_role
    required_skills = [skill.lower() for skill in job_roles[job_role]]
    required_certs = [cert.lower() for cert in recommendations[job_role]["certifications"]]
    
    for skill in required_skills:
        # Exact skill match only
        if skill in student_skill_list:
            matched_skills.append(skill)

        # Fuzzy only for longer skills (avoid "r" issue)
        elif len(skill) > 2 and fuzz.partial_ratio(skill, user_full_text) > 90:
            matched_skills.append(skill)

        else:
            missing_skills.append(skill)
        
        
        
        # Add skills detected from certificate
        for cert_skill in cert_skills_from_pdf:
            if cert_skill in required_skills and cert_skill not in matched_skills:
                matched_skills.append(cert_skill)
                if cert_skill in missing_skills:
                    missing_skills.remove(cert_skill)

        # Combine typed certifications + PDF text
    combined_cert_text = pdf_text

    matched_certs = []
    missing_certs = []

    for cert in required_certs:
        if cert.lower() in combined_cert_text:
            matched_certs.append(cert)
        else:
            missing_certs.append(cert)

    # Weighted Score
    skill_score = (len(matched_skills) / len(required_skills)) * 100
    cgpa_score = (cgpa / 10) * 100
    cert_score = (len(matched_certs) / len(required_certs)) * 100 if required_certs else 0

    readiness_score = (0.6 * skill_score) + (0.2 * cgpa_score) + (0.2 * cert_score)

    # -------------------------
    # 📊 Display Results
    # -------------------------

    st.markdown(f"<h2 style='text-align:center;'>Hello {name} 👋</h2>", unsafe_allow_html=True)

    st.markdown(f"""
    <h2 style='text-align:center;'>Career Readiness Score</h2>
    <h1 style='text-align:center; color:#00ffcc;'>{round(readiness_score,2)} %</h1>
    """, unsafe_allow_html=True)

    # Skills
    st.write("### ✅ Matched Skills")
    for skill in matched_skills:
        st.markdown(f"<span class='matched'>{skill}</span>", unsafe_allow_html=True)

    st.write("### ❌ Missing Skills")
    for skill in missing_skills:
        st.markdown(f"<span class='missing'>{skill}</span>", unsafe_allow_html=True)

    # Certifications
    st.write("### 🎓 Matched Certifications")
    for cert in matched_certs:
        st.markdown(f"<span class='matched'>{cert}</span>", unsafe_allow_html=True)

    st.write("### 📌 Missing Certifications")
    for cert in missing_certs:
        st.markdown(f"<span class='missing'>{cert}</span>", unsafe_allow_html=True)

    # Pie Chart
    fig, ax = plt.subplots()
    ax.pie([readiness_score, 100 - readiness_score],
            labels=["Career Readiness", "Gap"],
           autopct="%1.1f%%")
    st.pyplot(fig)

    # Roadmap
    st.write("### 📚 Personalized Learning Roadmap")
    if missing_skills:
        for skill in missing_skills:
            st.write(f"🔹 Learn {skill} through projects & courses.")
    else:
        st.success("🎉 You are job ready!")

    # Advanced Skills
    st.write("### 🚀 Recommended Advanced Skills")
    for skill in recommendations[job_role]["advanced_skills"]:
        st.write("⭐", skill)

    # Recommended Certifications
    st.write("### 🏆 Recommended Certifications")
    for cert in recommendations[job_role]["certifications"]:
        st.write("🎓", cert)

    # Final Message
    if readiness_score >= 70:
        st.success("🔥 Highly Job Ready! Start Applying.")
    else:
        st.warning("📈 Improve missing skills & certifications.")
        
          # -------------------------
    # 10 Job Application Links
    # -------------------------

    st.write("### 💼 Apply for Jobs")

    st.markdown(f"[🔗 Apply on LinkedIn]({job_links[job_role]['LinkedIn']})")
    st.markdown(f"[🔗 Apply on Indeed]({job_links[job_role]['Indeed']})")
    st.markdown(f"[🔗 Apply on Naukri]({job_links[job_role]['Naukri']})")

    # Extra Message Based on Score
    if readiness_score >= 70:
        st.success("🔥 You are highly job ready! Start applying immediately.")
    else:
        st.warning("📈 Improve missing skills before applying.")