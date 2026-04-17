import pandas as pd
from extension import db
from datetime import datetime
today=datetime.today()

df = pd.read_sql("SELECT * FROM student",db.engine)
df=df.drop_duplicates()
df=df.dropna()

#converstion Date_of_Birth --->  Age
df["date_of_birth"]=pd.to_datetime(df["date_of_birth"])
df["Age"]=df["date_of_birth"].apply(
lambda dob: today.year - dob.year -((today.month,today.day)<(dob.month,dob.day))
)


# convertion (University_GPA_/20)-->(University_GPA_/4)
df=df.rename(columns={"university_gpa":"University_GPA"}).fillna(0)
df["University_GPA_4"]=df["University_GPA"]/20*4
df["University_GPA_bin"]=pd.cut(
    df["University_GPA_4"],
    bins=[0, 2.5, 3, 3.5, 4],
    labels=["low", "medium", "good", "excellent"]
)


df_projects=pd.read_sql(""" SELECT student_id, COUNT(*) AS projects_completed FROM project GROUP BY student_id""",db.engine)
df_internships=pd.read_sql(""" SELECT student_id, COUNT(*) AS internships_completed FROM internship GROUP BY student_id""",db.engine)

df=df.merge(df_projects,on="student_id",how="left")
df=df.merge(df_internships,on="student_id",how="left")


# count 
df["projects_completed"]=df["projects_completed"].fillna(0)
df["internships_completed"]=df["internships_completed"].fillna(0)

