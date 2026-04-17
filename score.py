
def employability_score(nb_internships,nb_projects,nb_certafications,nb_language,nb_soft,nb_technical,university_gpa):

    university_gpa=university_gpa or 0
    technical_score=min(nb_technical/10, 1)*0.4
    soft_score=min(nb_soft/10, 1)*0.4
    language_score=min(nb_language/5 ,1)*0.2
    skills_score=(technical_score + soft_score + language_score)

    projects_score=min(nb_projects/5, 1)*0.15
    internships_score=min(nb_internships/5, 1)*0.20
    certafications_score=min(nb_certafications/5, 1)*0.10
    university_gpa_score=min(university_gpa /20, 1)*0.05

    score=(skills_score + projects_score + internships_score + certafications_score  +university_gpa_score)*100

    return round(score,2)