import os
import pandas as pd
import requests


class AIService:
    def __init__(self, rules_path="rules_employability.csv"):
        self.rules_path = rules_path
        self.rules = pd.DataFrame()
        self._load_rules()

    # ===============================
    # LOAD RULES
    # ===============================
    def _load_rules(self):
        if os.path.exists(self.rules_path):
            self.rules = pd.read_csv(self.rules_path)

            # Filter strong rules
            self.rules = self.rules[
                (self.rules["lift"] >= 1.0) &
                (self.rules["confidence"] >= 0.3)
            ].sort_values("confidence", ascending=False)

    # ===============================
    # EVALUATE STUDENT
    # ===============================
    def evaluate(self, student_data):
        if not self.is_ready():
            return 0, []

        score = 0
        matched = []

        for _, r in self.rules.iterrows():
            conds = self._parse(r["antecedents"])

            if all(
                str(student_data.get(c.split("=")[0], "")).lower()
                == c.split("=")[1].lower()
                for c in conds
            ):
                cons = " ".join(self._parse(r["consequents"]))

                if "Employability=Yes" in cons:
                    rule_power = r["confidence"] * (r["lift"] - 1.0)

                    if rule_power > 0.001:
                        matched.append(r.to_dict())

                    score += rule_power
                else:
                    score -= r["confidence"] * 0.1

        percentage = round(max(0, min(100, score * 100)), 1)
        return percentage, matched

    def is_ready(self):
        return not self.rules.empty

    # ===============================
    # PARSE RULES
    # ===============================
    @staticmethod
    def _parse(s):
        s = str(s).strip().strip("{}")
        return [x.strip().strip("'\"") for x in s.split(",") if x.strip()]

    # ===============================
    # BINNING FUNCTION
    # ===============================
    @staticmethod
    def _bin(val, bins, labels):
        if val is None:
            return labels[0]

        for i, (lo, hi) in enumerate(zip(bins[:-1], bins[1:])):
            if lo <= val <= hi:
                return labels[i]

        return labels[-1]

    # ===============================
    # TRANSFORM USER DATA
    # ===============================
    def transform(self, user, counts):
        g = [0, 2.5, 3.0, 3.5, 4.01]
        gl = ["low", "medium", "good", "excellent"]

        c = [-1, 1, 3, 1000]
        cl = ["low", "medium", "high"]

        return {
            "Field_of_Study": getattr(user, "field_of_study", "Unknown"),

            "High_School_GPA_bin": self._bin(
                getattr(user, "high_school_gpa", None), g, gl
            ),

            "University_GPA_bin": self._bin(
                getattr(user, "university_gpa", None) or getattr(user, "gpa", None),
                g,
                gl,
            ),

            "SAT_Score_bin": self._bin(
                getattr(user, "sat_score", None),
                [0, 1000, 1200, 1400, 1601],
                gl,
            ),

            "Internships_bin": self._bin(
                counts.get("nb_internships", 0),
                [-1, 1, 3, 100],
                cl,
            ),

            "Projects_bin": self._bin(
                counts.get("nb_projects", 0),
                [-1, 2, 5, 1000],
                cl,
            ),

            "Certifications_bin": self._bin(
                counts.get("nb_certifications", 0),
                c,
                cl,
            ),

            "SoftSkills_bin": self._bin(
                getattr(user, "soft_skills_score", 50),
                [0, 40, 70, 100],
                cl,
            ),

            "Networking_bin": self._bin(
                getattr(user, "networking_score", 50),
                [0, 40, 70, 100],
                cl,
            ),
        }

    # ===============================
    # ANALYZE STUDENT (NEW 🔥)
    # ===============================
    def analyze_student(self, student_data):
        strengths = []
        weaknesses = []

        for k, v in student_data.items():
            if "bin" in k:
                if v in ["high", "excellent"]:
                    strengths.append(k.replace("_bin", ""))
                elif v == "low":
                    weaknesses.append(k.replace("_bin", ""))

        return strengths, weaknesses

    # ===============================
    # FORMAT ITEM
    # ===============================
    def format_item(self, item):
        if "=" not in item:
            return item.replace("_", " ").title()

        k, v = item.split("=", 1)
        k = k.replace("_bin", "").replace("_", " ").title()

        return f"{k}: {v.capitalize()}"

    # ===============================
    # GET INSIGHTS (FINAL 🔥)
    # ===============================
    def get_insights(self, matched, student_data, top=5, use_ai=True):

     if not matched or all(v in [0, "low", None] for v in student_data.values()):
      return [
        "Your profile is empty.",
        "Start with internships, projects and certifications to improve employability."
       ]

     insights = []

     strengths, weaknesses = self.analyze_student(student_data)

     important = ["Internships", "Projects", "SoftSkills", "Networking"]

     # ✅ Strengths
     for s in strengths[:2]:
        insights.append(f"✅ Strong in {s.replace('_', ' ')}")

     # ⚠️ Weaknesses (filtered)
     for w in weaknesses:
        if any(x in w for x in important):
            insights.append(f"⚠️ Improve your {w.replace('_', ' ')}")

     return insights

# ===============================
# GLOBAL INSTANCE
# ===============================
ai = AIService()