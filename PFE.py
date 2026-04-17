from flask import (
    Flask,
    render_template,
    url_for,
    redirect,
    request,
    session,
    flash,
    make_response,
    Response,
)
from forms import (
    LoginStudent,
    AdminLogin,
    CompanyLogin,
    AdminSignUp,
    CompanySignUp,
    StudentProfile,
    StudentDashbord,
    StudentProfileAdminSide,
    UpdateProfile,
    SkillForm,
    InternshipForm,
    Update_Profile_Student_Side,
    JobForm,
    SearchForm,
    ProjectForm,
    SearchTalentStudent,
    CertaficationForm,
    CompanyProfile,
)
from models import (
    Student,
    Admin,
    Company,
    Internships,
    Skills,
    Job,
    Project,
    Certafication,
    Applicants,
)
from config import Config
from extension import db
from flask_login import (
    LoginManager,
    login_user,
    current_user,
    login_required,
    logout_user,
)
from flask_limiter import Limiter
import secrets
import os
from werkzeug.utils import secure_filename
import pdfkit
from sqlalchemy import func
from flask_socketio import SocketIO, emit, join_room
import uuid as uuid
from agents.pattern_discovery_agent import PatternDiscoveryAgent
from threading import Thread
import json
import pandas as pd
from ai_services import ai 



app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
limiter = Limiter(app)
socketio = SocketIO(app)
agent_instance = None
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "images")
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
CODE_ADMIN = "ADMIN2025"


@login_manager.user_loader  # POUR RECUPERER LA PERSONNE CONNECTER
def load_user(user_id):
    user = db.session.get(Admin,user_id)
    if user:
        return user
    user = db.session.get(Student,user_id)
    if user:
        return user
    user = db.session.get(Company,user_id)
    if user:
        return user
    return None


@app.route("/home")
def home():
    return render_template("home.html")


@app.route("/secondpage")
def secondpage():
    return render_template("secondpage.html")


# ---------------------STUDENT LOGIN----------------------------#


@app.route("/studentlogin", methods=["GET", "POST"])
def studentlogin():
    form = LoginStudent()
    if current_user.is_authenticated:
        return redirect(url_for("studentdashboard"))
    if form.validate_on_submit():
        student = Student.query.filter_by(
            register_number=form.register_number.data
        ).first()
        if student and student.check_password(form.password.data):
            login_user(student, remember=True)
            return redirect(url_for("studentdashboard"))
        else:
            form.password.errors.append("Invalid credentials")
    return render_template("studentlogin.html", form=form)


# ---------------------ADMIN LOGIN----------------------------#


@app.route("/adminlogin", methods=["GET", "POST"])
@limiter.limit("3 per minute")
def adminlogin():
    form = AdminLogin()
    # VRIFICATION SI ADMIN EST DEJA CONNECTER
    if current_user.is_authenticated:
        return redirect(url_for("adminprofile"))

    if form.validate_on_submit():
        # VERIFICATION DES INFORMATION DE ADMIN
        admin = Admin.query.filter_by(email=form.email.data).first()

        if not admin or admin.is_blocked:
            flash("Invalid credentials", "danger")
            return render_template("adminlogin.html", form=form)

        if admin.check_password(form.codeacces.data):
            login_user(admin)
            admin.login_attempts = 0
            db.session.commit()
            return redirect(url_for("adminprofile"))

        else:
            admin.login_attempts += 1
            if admin.login_attempts >= 3:
                admin.is_blocked = True
                flash("Account locked", "danger")
            else:
                flash("Invalid credentials", "danger")
            db.session.commit()

    return render_template("adminlogin.html", form=form)


# ---------------------COMPANY LOGIN----------------------------#


@app.route("/companylogin", methods=["GET", "POST"])
def companylogin():
    form = CompanyLogin()
    if form.validate_on_submit():
        company = Company.query.filter_by(email=form.email.data).first()
        if company and company.check_password(form.password.data):
            login_user(company)
            return redirect(url_for("CompanyDashbored"))
        else:
            return redirect(url_for("home"))
    return render_template("companylogin.html", form=form)


# ---------------------ADMIN SIGNUP----------------------------#


@app.route("/AdminSignUp", methods=["GET", "POST"])
def adminsignup():
    form = AdminSignUp()

    if form.validate_on_submit():
        fullname = form.fullname.data
        email = form.email.data
        codeacces = form.codeacces.data

        existing_admin = Admin.query.filter_by(email=email).first()

        if existing_admin:
            flash("Email already exists")
            return render_template("adminsignup.html", form=form)

        if codeacces != CODE_ADMIN:
            flash("Invalid admin access code")
            return render_template("adminsignup.html", form=form)

        new_admin = Admin(fullname=fullname, email=email)
        new_admin.set_password(codeacces)
        db.session.add(new_admin)
        db.session.commit()
        flash("Admin created successfully. Please login")
        return redirect(url_for("adminlogin"))

    return render_template("adminsignup.html", form=form)


# ---------------------COMPANY SIGNUP----------------------------#


@app.route("/CompanySignUp", methods=["GET", "POST"])
def companysignup():
    form = CompanySignUp()

    if form.validate_on_submit():
        company_name = form.company_name.data
        email = form.email.data
        password = form.password.data
        existing_company = Company.query.filter_by(email=email).first()
        if existing_company:
            form.email.errors.append("Email already exists")
            return render_template("companysignup.html", form=form)

        new_company = Company(company_name=company_name, email=email)
        new_company.set_password(password)

        db.session.add(new_company)
        db.session.commit()

        return redirect(url_for("companylogin"))

    return render_template("companysignup.html", form=form)


# ---------------------STUDENT PROFILE----------------------------#


@app.route("/studentprofile", methods=["GET", "POST"])
@login_required
def studentprofile():
    if current_user.role != "student":
        flash("Access denied")
        return redirect(url_for("secondpage"))

    student = Student.query.filter_by(
        register_number=current_user.register_number
    ).first()
    if not student:
        flash("Student not found")
        return redirect(url_for("secondpage"))
    internship_form = InternshipForm()
    skill_form = SkillForm()
    project_form = ProjectForm()
    certafication_form = CertaficationForm()
    skills = Skills.query.filter_by(student_id=student.id).all()
    internships = Internships.query.filter_by(student_id=student.id).all()
    projects = Project.query.filter_by(student_id=student.id).all()
    certafications = Certafication.query.filter_by(student_id=student.id).all()

    form = Update_Profile_Student_Side(obj=student)
    if request.method == "POST":

        student.phone_number = form.phone_number.data
        student.email = form.email.data.strip()
        student.residence = form.residence.data
        student.date_of_birth = form.date_of_birth.data
        student.post_graduation_employment = form.post_graduation_employment.data
        student.company_name = form.company_name.data

        # ---------- IMAGE UPLOAD ----------
        file = form.profile_picture.data

        if file and file.filename != "":
            filename = secure_filename(file.filename)
            pic_name = str(uuid.uuid4()) + "_" + filename

            upload_path = os.path.join(app.config["UPLOAD_FOLDER"], pic_name)
            file.save(upload_path)

            student.profile_pic = pic_name

        db.session.commit()
        flash("Updated successfully")

        return redirect(url_for("studentprofile"))

    return render_template(
        "studentprofile.html",
        form=form,
        skill_form=skill_form,
        internship_form=internship_form,
        skills=skills,
        internships=internships,
        project_form=project_form,
        projects=projects,
        student=student,
        certafication_form=certafication_form,
        certafications=certafications,
    )


# ---------------------Log Out----------------------------#


@app.route("/logout")
def logout():
    logout_user()
    session.pop("role", None)
    flash("Log out successfully")
    return redirect(url_for("home"))


# ---------------------Admin profile----------------------------#
@app.route("/adminprofile")
@login_required
def adminprofile():
    if current_user.role != "admin":
        flash("Access denied", "danger")
        return redirect(url_for("home"))
    return render_template("adminprofile.html")



@app.route("/studentdashboard", methods=["GET"])
@login_required
def studentdashboard():

    if current_user.role != "student":
        flash("Access denied")
        return redirect(url_for("home"))

    counts = {
        "nb_internships": Internships.query.filter_by(student_id=current_user.id).count(),
        "nb_skills": Skills.query.filter_by(student_id=current_user.id).count(),
        "nb_projects": Project.query.filter_by(student_id=current_user.id).count(),
        "nb_certifications": Certafication.query.filter_by(student_id=current_user.id).count(),
    }

    score = 0
    insights = ["Add profile data for AI insights"]

    percentage = 0
    verdict = "low"

    if ai.is_ready():
        try:
            # 🔥 1. Transform data
            student_data = ai.transform(current_user, counts)

            # 🔥 2. Evaluate score
            percentage, matched = ai.evaluate(student_data)

            # 🔥 3. Get insights (IMPORTANT FIX)
            insights = ai.get_insights(matched, student_data)

            # 🔥 4. Verdict
            verdict = (
                "high" if percentage >= 70
                else "medium" if percentage >= 40
                else "low"
            )

        except Exception as e:
            app.logger.warning("AI error: %s", e)

    return render_template(
        "studentdashboard.html",
        student=current_user,
        **counts,
        insights=insights,
        percentage=int(percentage),
        verdict=verdict,
    )
# -------------MANAGE STUDENT-------------- #
@app.route("/managestudents", methods=["GET", "POST"])
@login_required
def managestudents():

    if current_user.role != "admin":
        flash("Access denied", "danger")
        return redirect(url_for("home"))

    form = StudentProfileAdminSide()
    search_form = SearchForm()
    students = Student.query.all()
    return render_template(
        "studentmanagement.html", form=form, students=students, search_form=search_form
    )


# -------------ADD STUDENT-------------- #
@app.route("/add_student", methods=["GET", "POST"])
@login_required
def add_student():
    if current_user.role != "admin":
        flash("Access refused", "danger")
        return redirect(url_for("home"))

    form = StudentProfileAdminSide()
    student = None
    if form.validate_on_submit():

        student_exist = Student.query.filter_by(
            register_number=form.register_number.data
        ).first()
        if student_exist:
            flash("Student already exists")
            return render_template("add_student.html", form=form, student=student)

        student = Student(
            fullname=form.fullname.data,
            sexe=form.sexe.data,
            email=form.email.data.strip(),
            date_of_birth=form.date_of_birth.data,
            register_number=form.register_number.data.strip(),
            residence=form.residence.data,
            phone_number=form.phone_number.data,
            degree_obtained=form.degree_obtained.data,
            field=form.field.data,
            year_of_study=form.year_of_study.data,
            university_gpa=form.university_gpa.data,
        )
        student.set_password(form.password.data)
        db.session.add(student)
        db.session.commit()
        session["register_number"] = student.register_number

        flash("Student Added Successfully")
        return redirect(url_for("managestudents"))
    return render_template("add_student.html", form=form, student=student)


# -------------UPDATE INFORMATION --------------
@app.route("/update_profile/<string:register_number>", methods=["GET", "POST"])
@login_required
def update_profile(register_number):
    if current_user.role != "admin":
        flash("Access denied")
        return redirect(url_for("home"))

    student = Student.query.filter_by(register_number=register_number).first()
    if not student:
        flash("Student not found")
        return redirect(url_for("home"))

    internship_form = InternshipForm()
    skill_form = SkillForm()
    project_form = ProjectForm()
    certafication_form = CertaficationForm()
    form = UpdateProfile(obj=student)
    if form.update.data and form.validate_on_submit():
        student.fullname = form.fullname.data
        student.sexe = form.sexe.data
        student.email = form.email.data.strip()
        student.residence = form.residence.data
        student.phone_number = form.phone_number.data
        student.date_of_birth = form.date_of_birth.data
        student.degree_obtained = form.degree_obtained.data
        student.field = form.field.data
        student.year_of_study = form.year_of_study.data
        student.post_graduation_employment = form.post_graduation_employment.data
        student.company_name = form.company_name.data
        student.university_gpa = form.university_gpa.data

        if form.password.data:
            student.set_password(form.password.data)

        if form.profile_picture.data:
            file = form.profile_picture.data
            if file.filename:
                filename = secure_filename(file.filename)
                upload_folder = os.path.join(app.root_path, "static/images")
                os.makedirs(upload_folder, exist_ok=True)
                file.save(os.path.join(upload_folder, filename))
                student.profile_pic = filename

        db.session.commit()
        flash("Updated successfully")
        return redirect(url_for("managestudents"))
    skills = Skills.query.filter_by(student_id=student.id).all()
    internships = Internships.query.filter_by(student_id=student.id).all()
    projects = Project.query.filter_by(student_id=student.id).all()
    certafications = Certafication.query.filter_by(student_id=student.id).all()

    return render_template(
        "update_profile.html",
        form=form,
        student=student,
        skill_form=skill_form,
        internship_form=internship_form,
        project_form=project_form,
        skills=skills,
        projects=projects,
        internships=internships,
        certafication_form=certafication_form,
        certafications=certafications,
    )


# -------------DELETE STUDENT-------------- #
@app.route("/delete_student/<string:register_number>", methods=["POST"])
@login_required
def delete_student(register_number):
    if current_user.role != "admin":
        flash("Access refuse")
        return redirect(url_for("managestudents"))
    student = Student.query.filter_by(register_number=register_number).first()
    if not student:
        flash("Student does not exist")
        return redirect(url_for("managestudents"))
    db.session.delete(student)
    db.session.commit()
    flash("Student deleted successfully")
    return redirect(url_for("managestudents"))


# -------------VIEW STUDENTS-------------- #
@app.route("/view_students/<string:register_number>")
@login_required
def view_students(register_number):
    student = Student.query.filter_by(register_number=register_number).first()
    if not student:
        flash("Student not found")
        return redirect(url_for("managestudents"))

    return render_template("view_student.html", student=student)


# -------------SEARCH STUDENTS-------------- #


@app.route("/search", methods=["POST"])
@login_required
def search():
    if current_user.role != "admin":
        flash("Access refuse", "danger")
        return redirect(url_for("managestudents"))

    students = []
    form = StudentProfileAdminSide()
    search_form = SearchForm()

    register_number = request.form.get("searched")
    if register_number:
        student = Student.query.filter_by(register_number=register_number).first()
        if student:
            students = [student]
        else:
            flash("Student not found")
    return render_template(
        "studentmanagement.html", form=form, students=students, search_form=search_form
    )


# -----------ADMNI DASHBOARD------------
@app.route("/admindashboard")
@login_required
def admindashboard():
    if current_user.role != "admin":
        flash("Access refuse", "danger")
        return redirect(url_for("adminlogin"))
    return render_template("adminprofile.html")


# -------------ADD SKILL-------------- #


@app.route("/add_skill/<string:register_number>", methods=["GET", "POST"])
@login_required
def add_skill(register_number):
    if current_user.role not in ["admin", "student"]:
        flash("Access refuse", "danger")
        return redirect(url_for("managestudents"))

    student = Student.query.filter_by(register_number=register_number).first()

    if not student:
        flash("Student not exist")
        return redirect(url_for("managestudents"))

    project_form = ProjectForm()
    skill_form = SkillForm()
    internship_form = InternshipForm()
    certafication_form = CertaficationForm()
    if current_user.role == "admin":
        form = UpdateProfile(obj=student)
    else:
        form = Update_Profile_Student_Side(obj=student)

    if skill_form.validate_on_submit():
        skill_exist = Skills.query.filter_by(
            skill_name=skill_form.skill_name.data, student_id=student.id
        ).first()
        if skill_exist:
            flash("Skill already exist")
        else:
            new_skill = Skills(
                skill_name=skill_form.skill_name.data,
                skill_type=skill_form.skill_type.data,
                student_id=student.id,
            )
            db.session.add(new_skill)
            db.session.commit()
            return redirect(
                url_for(
                    (
                        "update_profile"
                        if current_user.role == "admin"
                        else "studentprofile"
                    ),
                    register_number=student.register_number,
                )
            )
    skills = Skills.query.filter_by(student_id=student.id).all()
    internships = Internships.query.filter_by(student_id=student.id).all()
    projects = Project.query.filter_by(student_id=student.id).all()
    certafications = Certafication.query.filter_by(student_id=student.id).all()

    if current_user.role == "admin":
        return render_template(
            "update_profile.html",
            student=student,
            internship_form=internship_form,
            skills=skills,
            internships=internships,
            projects=projects,
            project_form=project_form,
            form=form,
            skill_form=skill_form,
            certafication_form=certafication_form,
            certafications=certafications,
        )
    else:
        return render_template(
            "studentprofile.html",
            skill_form=skill_form,
            internship_form=internship_form,
            skills=skills,
            internships=internships,
            projects=projects,
            project_form=project_form,
            student=student,
            form=form,
            certafications=certafications,
            certafication_form=certafication_form,
        )


# -------------ADD INTERNSHIP-------------- #


@app.route("/add_internship/<string:register_number>", methods=["GET", "POST"])
@login_required
def add_internship(register_number):
    if current_user.role not in ["admin", "student"]:
        flash("Access denied")
        return redirect(url_for("home"))

    student = Student.query.filter_by(register_number=register_number).first()
    if not student:
        flash("Student not found")
        return redirect(url_for("managestudents"))

    internship_form = InternshipForm()
    project_form = ProjectForm()
    skill_form = SkillForm()
    certafication_form = CertaficationForm()

    if current_user.role == "admin":
        form = UpdateProfile(obj=student)
    else:
        form = Update_Profile_Student_Side(obj=student)

    if internship_form.validate_on_submit():

        internship_exist = Internships.query.filter_by(
            internship=internship_form.internship.data, student_id=student.id
        ).first()
        if internship_exist:
            flash("Internship already exist")
        else:
            new_internship = Internships(
                internship=internship_form.internship.data,
                internship_duration=internship_form.internship_duration.data,
                internship_field=internship_form.internship_field.data,
                student_id=student.id,
            )
            db.session.add(new_internship)
            db.session.commit()
            return redirect(
                url_for(
                    (
                        "update_profile"
                        if current_user.role == "admin"
                        else "studentprofile"
                    ),
                    register_number=student.register_number,
                )
            )

    skills = Skills.query.filter_by(student_id=student.id).all()
    internships = Internships.query.filter_by(student_id=student.id).all()
    projects = Project.query.filter_by(student_id=student.id).all()
    certafications = Certafication.query.filter_by(student_id=student.id).all()

    if current_user.role == "admin":
        return render_template(
            "update_profile.html",
            skill_form=skill_form,
            student=student,
            internship_form=internship_form,
            skills=skills,
            internships=internships,
            projects=projects,
            project_form=project_form,
            form=form,
            certafication_form=certafication_form,
            certafications=certafications,
        )
    else:
        return render_template(
            "studentprofile.html",
            skill_form=skill_form,
            internship_form=internship_form,
            skills=skills,
            internships=internships,
            projects=projects,
            project_form=project_form,
            student=student,
            form=form,
            certafication_form=certafication_form,
            certafications=certafications,
        )


# -------------ADD PROJECTS -------------


@app.route("/add_project/<string:register_number>", methods=["GET", "POST"])
@login_required
def add_project(register_number):
    if current_user.role not in ["admin", "student"]:
        flash("Access denied")
        return redirect(url_for("home"))

    student = Student.query.filter_by(register_number=register_number).first()
    if not student:
        flash("Student not found")
        return redirect(url_for("managestudents"))

    skill_form = SkillForm()
    internship_form = InternshipForm()
    project_form = ProjectForm()
    certafication_form = CertaficationForm()
    if current_user.role == "admin":
        form = UpdateProfile(obj=student)
    else:
        form = Update_Profile_Student_Side(obj=student)

    if project_form.validate_on_submit():

        project_exist = Project.query.filter_by(
            title=project_form.title.data, student_id=student.id
        ).first()
        if project_exist:
            flash("Project already exist")
        else:
            new_project = Project(
                title=project_form.title.data,
                description=project_form.description.data,
                technologies=project_form.technologies.data,
                student_id=student.id,
            )
            db.session.add(new_project)
            db.session.commit()
            return redirect(
                url_for(
                    (
                        "update_profile"
                        if current_user.role == "admin"
                        else "studentprofile"
                    ),
                    register_number=student.register_number,
                )
            )

    skills = Skills.query.filter_by(student_id=student.id).all()
    internships = Internships.query.filter_by(student_id=student.id).all()
    projects = Project.query.filter_by(student_id=student.id).all()
    certafications = Certafication.query.filter_by(student_id=student.id).all()

    if current_user.role == "admin":
        return render_template(
            "update_profile.html",
            student=student,
            internship_form=internship_form,
            skills=skills,
            internships=internships,
            projects=projects,
            project_form=project_form,
            form=form,
            skill_form=skill_form,
        )
    else:
        return render_template(
            "studentprofile.html",
            skill_form=skill_form,
            internship_form=internship_form,
            skills=skills,
            internships=internships,
            projects=projects,
            project_form=project_form,
            student=student,
            form=form,
            certafications=certafications,
            certafication_form=certafication_form,
        )

    # -------------ADD CERTAFICATION -------------


@app.route("/add_certafication/<string:register_number>", methods=["GET", "POST"])
@login_required
def add_certafication(register_number):
    if current_user.role not in ["admin", "student"]:
        flash("Access denied")
        return redirect(url_for("home"))
    student = Student.query.filter_by(register_number=register_number).first()
    if not student:
        flash("Student not found")
        return redirect(url_for("managestudents"))

    skill_form = SkillForm()
    internship_form = InternshipForm()
    project_form = ProjectForm()
    certafication_form = CertaficationForm()
    if current_user.role == "admin":
        form = UpdateProfile(obj=student)
    else:
        form = Update_Profile_Student_Side(obj=student)

    if certafication_form.validate_on_submit():

        certafication_exist = Certafication.query.filter_by(
            name=certafication_form.name.data, student_id=student.id
        ).first()
        if certafication_exist:
            flash("Certafication already exist")
        else:
            new_certafication = Certafication(
                name=certafication_form.name.data,
                organization=certafication_form.organization.data,
                student_id=student.id,
            )
            db.session.add(new_certafication)
            db.session.commit()
            return redirect(
                url_for(
                    (
                        "update_profile"
                        if current_user.role == "admin"
                        else "studentprofile"
                    ),
                    register_number=student.register_number,
                )
            )

    skills = Skills.query.filter_by(student_id=student.id).all()
    internships = Internships.query.filter_by(student_id=student.id).all()
    projects = Project.query.filter_by(student_id=student.id).all()
    certafications = Certafication.query.filter_by(student_id=student.id).all()

    if current_user.role == "admin":
        return render_template(
            "update_profile.html",
            student=student,
            internship_form=internship_form,
            skills=skills,
            internships=internships,
            projects=projects,
            project_form=project_form,
            form=form,
            skill_form=skill_form,
            certafication_form=certafication_form,
            certafications=certafications,
        )
    else:
        return render_template(
            "studentprofile.html",
            skill_form=skill_form,
            internship_form=internship_form,
            skills=skills,
            internships=internships,
            projects=projects,
            project_form=project_form,
            student=student,
            form=form,
            certafication_form=certafication_form,
            certafications=certafications,
        )


@socketio.on("join")
def on_join(data):
    room = data["room"]
    username = data["username"]
    join_room(room)
    emit("chat_message", f"{username} joined the room", room=room)


@socketio.on("chat_message")
def handle_message(data):
    room = data["room"]
    msg = data["msg"]
    emit("chat_message", msg, room=room)


@app.route("/chats/<int:student_id>")
def chats(student_id):
    return render_template("test.html", student_id=student_id)


@app.route("/liste")
def list():
    students = Student.query.all()
    return render_template("student_list.html", students=students)


@app.route("/CompanyDashbored", methods=["GET", "POST"])
@login_required
def CompanyDashbored():
    if current_user.role != "company":
        flash("Access denid")
        return redirect(url_for("secondpage"))

    nb_job = (
        db.session.query(func.count(Job.id))
        .filter(Job.company_id == current_user.id)
        .scalar()
    )

    jobs = Job.query.filter_by(company_id=current_user.id).all()

    return render_template("CompanyDashbored.html", nb_job=nb_job)


@app.route("/mangeJob", methods=["GET", "POST"])
@login_required
def mangeJob():
    if current_user.role != "company":
        flash("Access denid")
        return redirect(url_for("secondpage"))
    form = JobForm()
    jobs = Job.query.filter_by(company_id=current_user.id).all()
    if form.validate_on_submit():
        return redirect(url_for("mangeJob"))
    return render_template("ManageJob.html", form=form, jobs=jobs)


@app.route("/addJob", methods=["GET", "POST"])
@login_required
def addJob():
    if current_user.role != "company":
        flash("Access denid")
        return redirect(url_for("secondpage"))

    form = JobForm()
    if form.validate_on_submit():

        job_exist = Job.query.filter_by(title=form.title.data).first()
        if job_exist:
            flash("job already existe")
            return redirect(url_for("mangeJob"))

        new_job = Job(
            title=form.title.data,
            description=form.description.data,
            required_skills=form.required_skills.data,
            company_name=current_user.company_name,
            company_id=current_user.id,
        )

        db.session.add(new_job)
        db.session.commit()
        flash("Job added successfully")
        return redirect(url_for("addJob"))

    return render_template("addJob.html", form=form)


@app.route("/delete_job/<int:job_id>", methods=["GET", "POST"])
@login_required
def delete_job(job_id):
    if current_user.role != "company":
        flash("Access denid")
        return redirect(url_for("secondpage"))
    job = Job.query.get(job_id)
    if not job:
        flash("Job does not exist")
        return redirect(url_for("mangeJob"))
    db.session.delete(job)
    db.session.commit()
    flash("Job deleted successfully")
    return redirect(url_for("mangeJob", job=job))


@app.route("/student_cv")
@login_required
def student_cv():
    if current_user.role != "student":
        flash("Access denied")
        return redirect(url_for("secondpage"))
    student = current_user
    skills = Skills.query.filter_by(student_id=student.id).all()
    projects = Project.query.filter_by(student_id=student.id).all()
    internships = Internships.query.filter_by(student_id=student.id).all()

    return render_template(
        "student_cv.html",
        student=student,
        skills=skills,
        internships=internships,
        projects=projects,
    )


@app.route("/download_cv")
@login_required
def download_cv():

    if current_user.role != "student":
        flash("Access denied")
        return redirect(url_for("secondpage"))
    student = current_user
    skills = Skills.query.filter_by(student_id=student.id).all()
    internships = Internships.query.filter_by(student_id=student.id).all()
    projects = Project.query.filter_by(student_id=student.id).all()

    renderd = render_template(
        "student_cv_pdf.html",
        student=student,
        skills=skills,
        internships=internships,
        projects=projects,
    )
    path = os.environ.get("WKHTMLTOPDF_PATH")
    config = pdfkit.configuration(wkhtmltopdf=path)
    options = {"enable-local-file-access": ""}
    pdf = pdfkit.from_string(renderd, False, configuration=config, options=options)
    response = make_response(pdf)
    response.headers["Content-Type"] = "application/pdf"
    response.headers["Content-Disposition"] = "attachment;filename=cv.pdf"
    return response


@app.route("/UpdateJob/<int:job_id>", methods=["GET", "POST"])
@login_required
def UpdateJob(job_id):

    if current_user.role != "company":
        flash("Access denied")
        return redirect(url_for("secondpage"))

    job = Job.query.get(job_id)
    if not job:
        flash("job doesnt existe")
        return redirect(url_for("mangeJob"))

    form = JobForm(obj=job)
    if form.validate_on_submit():
        job.title = form.title.data
        job.description = form.description.data
        job.required_skills = form.required_skills.data
        db.session.commit()
        return redirect(url_for("mangeJob"))
    return render_template("updateJob.html", form=form, job=job)


@app.route("/SearchStudent", methods=["GET", "POST"])
@login_required
def SearchStudent():
    if current_user.role != "company":
        flash("Access deneid")
        return redirect(url_for("secondpage"))
    search_form = SearchTalentStudent()
    students = []
    if request.method == "POST":
        skills = request.form.get("searched")
        if skills:
            students = (
                Student.query.join(Skills)
                .filter(Skills.skill_name.ilike(f"%{skills}%"))
                .all()
            )
            if not students:
                flash("No student with this skills")
        else:
            flash("Please enter skills")
    return render_template("searchStudent.html", students=students)


@app.route("/Company_profile", methods=["GET", "POST"])
@login_required
def Company_profile():
    if current_user.role != "company":
        flash("Access denied")
        return redirect(url_for("companylogin"))
    company = Company.query.filter_by(company_name=current_user.company_name).first()
    form = CompanyProfile(obj=company)
    return render_template(
        "CompanyProfile.html",
        form=form,
    )


@app.route("/Company_Applicants")
def Company_Applicants():

    company_id = current_user.id

    jobs = Job.query.filter_by(company_id=company_id).all()
    job_ids = [j.id for j in jobs]

    applicants = Applicants.query.filter(Applicants.job_id.in_(job_ids)).all()

    return render_template("CompanyAplicant.html", applicants=applicants)


    from flask import request, redirect

@app.route('/update_status/<int:id>', methods=['POST'])
@login_required
def update_status(id):
    a = Applicants.query.get(id)

    # حماية: لازم applicant يكون تابع للشركة
    job = Job.query.get(a.job_id)

    if job.company_id != current_user.id:
        return "Unauthorized", 403

    new_status = request.form['status']
    a.status = new_status

    db.session.commit()

    return redirect('/Company_Applicants')


if __name__ == "__main__":
    socketio.run(app, debug=True)
