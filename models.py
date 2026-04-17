from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from extension import db


class Student(db.Model,UserMixin):
    #- - - - - - - - - - - - - - PERSONNEL INFORMATION - -  - - - - - - 

    id = db.Column(db.Integer, primary_key=True)
    register_number = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    fullname = db.Column(db.String(255), nullable=False)
    sexe = db.Column(db.String(10), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    residence = db.Column(db.String(255), nullable=False)
    phone_number = db.Column(db.String(20), nullable=False)
    date_of_birth=db.Column(db.Date)
    profile_pic=db.Column(db.String(),nullable=True)
    university_gpa=db.Column(db.Float,nullable=True)
    #- - - - - - - - - - - - - - ACADEMIC INFORMATION - -  - - - - - - 
    # models.py - Add these fields to Student class if not present
    # ... existing fields ...
    
  
    sat_score = db.Column(db.Integer, nullable=True)
    degree_obtained = db.Column(db.String(150), nullable=False)
    field = db.Column(db.String(150), nullable=False)
    year_of_study = db.Column(db.Integer, nullable=False)

    post_graduation_employment = db.Column(db.String(150), nullable=True)
    company_name = db.Column(db.String(150), nullable=True)
    role=db.Column(db.String(50), default = "student")
     
    skills=db.relationship('Skills',backref='student',lazy=True,cascade="all,delete") 
    internships=db.relationship('Internships',backref='student',lazy=True,cascade="all,delete")
    projects=db.relationship('Project',backref='student',lazy=True,cascade="all,delete")
    certafication=db.relationship('Certafication',backref='student',lazy=True,cascade="all,delete")
    soft_skills_score = db.Column(db.Float, default=0)
    networking_score = db.Column(db.Float, default=0)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
   
    
class Skills(db.Model):
    id=db.Column(db.Integer,primary_key=True)
    student_id=db.Column(db.Integer,db.ForeignKey('student.id'),nullable=False)
    skill_name=db.Column(db.String(255))
    skill_type=db.Column(db.String(60))

class Internships(db.Model):
        id=db.Column(db.Integer,primary_key=True)
        student_id=db.Column(db.Integer,db.ForeignKey('student.id'),nullable=False)
        internship=db.Column(db.String(255))
        internship_duration=db.Column(db.String(255))
        internship_field=db.Column(db.String(255))



class Admin(db.Model,UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(50),unique=True, nullable=False)
    accescode_hash = db.Column(db.String(512), nullable=False)
    fullname=db.Column(db.String(50),nullable=False)
    role =db.Column(db.String(50),default="admin")

    login_attempts=db.Column(db.Integer,default=0)
    is_blocked=db.Column(db.Boolean,default=False)

    def set_password(self,accescode):
        self.accescode_hash = generate_password_hash(accescode)

    def check_password(self,accescode):
        return check_password_hash(self.accescode_hash,accescode)
    @property
    def is_active(self):
        return  not self.is_blocked
  



class Company(db.Model,UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255),unique=True, nullable=False)
    password = db.Column(db.String(512), nullable=False)
    company_name=db.Column(db.String(255),nullable=False)
    role =db.Column(db.String(255),default="company")
    status = db.Column(db.String(255), default="pending") 
    jobs = db.relationship('Job', backref='Company', lazy=True)
    phone_number=db.Column(db.Integer,nullable=True)
    facebook=db.Column(db.String(255),nullable=True)
    linkedin=db.Column(db.String(255),nullable=True)
    website=db.Column(db.String(255),nullable=True)


    def set_password(self, password):
        self.password= generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password,password)

  
class Job(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('company.id'), nullable=False)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.String(255), nullable=False)
    required_skills = db.Column(db.String(255), nullable=False)
    company_name = db.Column(db.String(100))



class Project(db.Model):
    id=db.Column(db.Integer, primary_key=True)
    student_id=db.Column(db.Integer,db.ForeignKey('student.id'),nullable=False)
    title=db.Column(db.String(255),nullable=False)
    description=db.Column(db.Text,nullable=False)
    technologies=db.Column(db.String(255),nullable=False)


class Certafication(db.Model):
    id=db.Column(db.Integer,primary_key=True)
    student_id=db.Column(db.Integer,db.ForeignKey('student.id'),nullable=False)
    name = db.Column(db.String(255), nullable=False)
    organization=db.Column(db.String(255), nullable=False)
    
class Applicants(db.Model):
     id = db.Column(db.Integer, primary_key=True)
     name = db.Column(db.String(255), nullable=False)
     status=db.Column(db.String(30), default="pending")
     job_id=db.Column(db.Integer,db.ForeignKey('job.id'))