from flask_wtf import FlaskForm
from wtforms import StringField,PasswordField,SubmitField,FloatField,TextAreaField,SelectField,IntegerField,DateField,FileField
from wtforms.validators import DataRequired,Email,Length,ValidationError,Regexp,NumberRange
from flask_login import current_user
from models import Student
from werkzeug.security import generate_password_hash, check_password_hash
from flask_wtf.file import FileField,FileAllowed
from datetime import date


class Home(FlaskForm):
    subscribe=SubmitField("Subscribe now")

class LoginStudent(FlaskForm):
    register_number=StringField("Register Number",validators=[DataRequired(message="Register number is required")])
    password=PasswordField('Password',validators=[DataRequired(message="Password is required")])
    submit=SubmitField("Login")



class AdminLogin(FlaskForm):
    email = StringField("Email", validators=[DataRequired(message="Email is required"), Email()])
    codeacces = PasswordField("Access code", validators=[DataRequired(message="Acces code is required")])
    submit = SubmitField("Login")


class CompanyLogin(FlaskForm):
    email=StringField("Email",validators=[DataRequired(message="Email is required"),Email()])    
    password=PasswordField("Password",validators=[DataRequired(message="Password is required")])
    submit = SubmitField("Login")


class AdminSignUp(FlaskForm):
    fullname=StringField("Full Name",validators=[DataRequired(message="Full Name is required"),Length(min=3,message="Fullname must be at least 3 characters")])
    email=StringField("Email",validators=[DataRequired(message="Email is required"),Email()])
    codeacces=PasswordField("Access code",validators=[DataRequired(message="Access code is required"),Length(min=5,message="Access code must be at least 5 characters")])
    signup=SubmitField("Sign Up")



class CompanySignUp(FlaskForm):
    email=StringField("Email",validators=[DataRequired(message="Email is required"),Email()])    
    password=PasswordField("Password",validators=[DataRequired(message="Password is required")])
    company_name=StringField("company_name",validators=[DataRequired(message="Name is required")])  
    profile_picture=FileField("Add picture",validators=[FileAllowed(['jpg','png'],"Only png and jpg file allowed" )])
    submit = SubmitField("Sign Up")



class StudentProfile(FlaskForm):

    # -------- Personnelle Information --------
    fullname = StringField("Full Name", validators=[DataRequired()],render_kw={"readonly": True} )
    sexe = SelectField("Sexe", choices=[("Male", "Male"), ("Female", "Female")],render_kw={"readonly": True} )
    email = StringField("Email", validators=[DataRequired(), Email()],)
    residence = StringField("Residence", validators=[DataRequired()])
    phone_number= StringField("Phone Number", validators=[DataRequired()])

    # -------- Academic Information --------
    degree_obtained = StringField("Degree Obtained",render_kw={"readonly": True} )
    field = StringField("Field / Major",render_kw={"readonly": True} )
    year_of_study= StringField("Year of Study",render_kw={"readonly": True} )
    student_id = StringField("Student ID",render_kw={"readonly": True} )
    group_name = StringField("Group", validators=[DataRequired()],render_kw={"readonly":True})
    overall_gpa = FloatField("Overall GPA",render_kw={"readonly": True})
    class_rank= StringField("Class Rank",render_kw={"readonly": True} )
    register_number=StringField("registerNumber",render_kw={"readonly":True})
    skill_name=StringField('Name')
    skill_type=SelectField("Type",choices=[('technical','Technical'),('soft','Soft'),('language','Language')])
    # -------- Professional Experience --------
    
    # -------- Professional Experience --------
    internshipe = TextAreaField("Internship Description")
    internship_Duration = StringField("Internship Duration")
    internship_Field = StringField("Internship Field")
    project_Completed = TextAreaField("Projects Completed")

    # -------- Employability Data --------
    post_graduation_employment= StringField("Employment after Graduation")
    company_name = StringField("Company Name")
    universtity_gpa=FloatField("University GPA")


    def validate_register_number(self,register_number):
        student=Student.query.filter_by(register_number=register_number.data).first()
        if student:
         raise ValidationError("register number already exist")
        


    submit = SubmitField("Save Profile")

class StudentDashbord(FlaskForm):

    dashbord=SubmitField("Dashbord")
    profile=SubmitField('Profile')
    chatbot=SubmitField('Chat Boat')
    logout=SubmitField('Log Out')


class StudentProfileAdminSide(FlaskForm):
        # -------- Personnelle Information --------
    fullname = StringField("Full Name", validators=[DataRequired()] )
    sexe = SelectField("Sexe", choices=[("Male", "Male"), ("Female", "Female")] ,validators=[DataRequired()])
    email = StringField("Email", validators=[DataRequired(), Email()])
    residence = StringField("Residence", validators=[DataRequired()])
    phone_number= StringField("Phone Number", validators=[DataRequired()])
    date_of_birth=DateField("Date Of Birth",format="%Y-%m-%d",validators=[DataRequired()])

    # -------- Academic Information --------
    degree_obtained = SelectField("Degree obtained",choices=[('bachelors_degree',"Bachelor's degree"),('master_dgree','Master degree'),('doctorate','Doctorate (PhD)')])
    field = SelectField("Field / Major",choices=[('computer_science','Computer Science'),('civil_engineering','Civil Engineering'),('economics','Economics'),('management','Management'),('languages','Languages'),('law','Law'),],validators=[DataRequired()],    coerce=str
)
    year_of_study= IntegerField("Year of Study",validators=[DataRequired()] )
    register_number=StringField("Register Number",validators=[DataRequired()],)
    password=PasswordField('Password',validators=[DataRequired()])
    
    # -------- Professional Experience --------
    internship = TextAreaField("Internship Description")
    internship_duration = StringField("Internship Duration")
    internship_field = StringField("Internship Field")
    add=SubmitField('Add')    
    university_gpa=FloatField("University GPA")

    def validate_register_number(self,register_number):
        student=Student.query.filter_by(register_number=register_number.data).first()
        if student:
         raise ValidationError("register number already exist")
        
    def  validate_email(self,email):
        student=Student.query.filter_by(email=email.data).first()
        if student:
            raise ValidationError("email already exists")
        
    def validate_date_of_birth(self,field):
        today=date.today()    
        if field.data>today:
         raise ValidationError("Invalid date(date in the futur)")
        age=today.year - field.data.year -((today.month,today.day)< (field.data.month,field.data.day))
        if age<18 :
         raise ValidationError("At least you should obatained 18")

class SearchForm(FlaskForm):
 searched=StringField("Register number",validators=[DataRequired()])
 submit=SubmitField("Search")

class SkillForm(FlaskForm):

    skill_name=StringField('Name',validators=[DataRequired()])
    skill_type=SelectField("Type",choices=[('Technical','Technical'),('Soft','Soft'),('Language','Language')],validators=[DataRequired()])
    submit=SubmitField("Add skill")
    cancel=SubmitField("Cancel")

class SearchTalentStudent(FlaskForm):
    searched=StringField("Skills",validators=[DataRequired()])
    submit=SubmitField("Search")

class InternshipForm(FlaskForm):
    internship=StringField("Intership",validators=[DataRequired()])
    internship_field=StringField("Intership Field",validators=[DataRequired()])
    internship_duration=StringField("Intership Duration",validators=[DataRequired()])
    submit=SubmitField("Add internship")
    cancel=SubmitField("Cancel")

class CompanyMangment(FlaskForm):

    company_name=StringField("Name",validators={DataRequired()})
    company_email=StringField("Email",validators={Email(),DataRequired()})
    company_adress=StringField("Adress",validators={DataRequired()})
    compay_accesCode=PasswordField("Acces Code(leave empty if no change)")

class UpdateProfile(FlaskForm):
 
 register_number=StringField("Register Number",render_kw={"readonly":True})
 password=PasswordField("Password (leave if no change)")
 fullname=StringField("Full Name",validators=[DataRequired(),Length(min=3,max=100,message=("Full Name must be between 3 and 100 characters"))])
 sexe=SelectField("Sexe",choices=[('Male','Male'),('Female','Female')],validators=[DataRequired()])
 email=StringField("Email",validators=[DataRequired(),Email(message='invalid email')])
 residence=StringField("Residence",validators=[DataRequired()])
 phone_number=StringField("Phone Number",validators=[DataRequired(),Regexp(r'^\+?[0-9]{8,15}$',message="Invalid phone number")])
 date_of_birth=DateField("Date of birth",validators=[DataRequired()],format='%Y-%m-%d')
 profile_picture=FileField("Add picture",validators=[FileAllowed(['jpg','png'],"Only images allowed" )])
 degree_obtained = SelectField("Degree obtained",choices=[('bachelors_degree',"Bachelor's degree"),('master_dgree','Master degree'),('doctorate','Doctorate (PhD)')])
 field = SelectField("Field / Major",choices=[('computer_science','Computer Science'),('civil_engineering','Civil Engineering'),('economics','Economics'),('management','Management'),('languages','Languages'),('law','Law')])
 year_of_study= IntegerField("Year of Study",validators=[DataRequired(),NumberRange(min=1,max=7)] )
 post_graduation_employment=StringField("Post-Graduation-Employment")
 company_name=StringField("Company Name")
 university_gpa=FloatField("University GPA")
 update=SubmitField("Update")

class Update_Profile_Student_Side(FlaskForm):
     register_number=StringField("Register Number",render_kw={"readonly":True})
     fullname=StringField("Full Name",validators=[Length(min=3,max=100,message=("Full Name must be between 3 and 100 characters"))],render_kw={"readonly":True})
     email=StringField("Email",validators=[DataRequired(),Email(message='invalid email')])
     sexe=SelectField("Sexe",choices=[('Female,Female'),('Male,Male')])
     phone_number=StringField("Phone Number",validators=[DataRequired(),Regexp(r'^\+?[0-9]{8,15}$',message="Invalid phone number")])
     residence=StringField("Residence",validators=[DataRequired()])
     date_of_birth=DateField("Date of birth",validators=[DataRequired()],format='%Y-%m-%d')
     degree_obtained = SelectField("Degree obtained",choices=[('bachelors_degree',"Bachelor's degree"),('master_dgree','Master degree'),('doctorate','Doctorate (PhD)')])
     field = SelectField("Field / Major",choices=[('computer_science','Computer Science'),('civil_engineering','Civil Engineering'),('economics','Economics'),('management','Management'),('languages','Languages'),('law','Law')])
     year_of_study= IntegerField("Year of Study",validators=[DataRequired(),NumberRange(min=1,max=7)],render_kw={"readonly":True})
     post_graduation_employment=StringField("Post-Graduation-Employment")
     university_gpa=FloatField("University GPA")
     company_name=StringField("Company Name")
     profile_picture=FileField("Add picture",validators=[FileAllowed(['jpg','png'],"Only images allowed" )])
     update=SubmitField("Update")

class JobForm(FlaskForm):
         title=StringField("Title",validators=[DataRequired()])
         description=StringField("Desscription",validators=[DataRequired()])
         required_skills=StringField("RequiredSkills",validators=[DataRequired()])
         add=SubmitField("Add")
         search=SubmitField("Search")
         update=SubmitField("Update")

class ProjectForm(FlaskForm):
     title=StringField("Title",validators=[DataRequired()])
     description=StringField("Desscription",validators=[DataRequired()])
     technologies=StringField("Technologies",validators=[DataRequired()])
     add=SubmitField("Add")   
   

    
class CompanyProfile(FlaskForm):
    # -------- company Information --------
    company_name=StringField("Company Name ",validators=[DataRequired()])
    email=StringField("Email",validators=[DataRequired()])
    phone_number=IntegerField("Phone Number",validators=[DataRequired()])
    adress=StringField("Adress",validators=[DataRequired()])
    facebook=StringField("Facebook",validators=[DataRequired()])
    linkedin=StringField("Linkedin",validators=[DataRequired()])
    website=StringField("Web_Site",validators=[DataRequired()])

class CertaficationForm(FlaskForm):

    name=StringField("Name",validators={DataRequired()})
    organization=StringField("Organization",validators={DataRequired()})
  
    