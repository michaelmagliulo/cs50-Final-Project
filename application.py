import os
import sqlite3
import re

from cs50 import SQL
from flask import Flask, flash, jsonify, redirect, render_template, request, session
from flask_session import Session
from tempfile import mkdtemp
from werkzeug.exceptions import default_exceptions, HTTPException, InternalServerError
from werkzeug.security import check_password_hash, generate_password_hash
from datetime import date
from random import sample

from helpers import apology, login_required, sql_query_to_csv

# Configure application
app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev")

# Ensure templates are auto-reloaded
app.config["TEMPLATES_AUTO_RELOAD"] = True

# Ensure responses aren't cached
@app.after_request
def after_request(response):
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_FILE_DIR"] = mkdtemp()
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Configure CS50 Library to use SQLite database by default.
# Set DATABASE_URL in the environment to use another database.
database_url = os.environ.get("DATABASE_URL", "sqlite:///dms.db")
if database_url.startswith("postgres://"):
    database_url = database_url.replace("postgres://", "postgresql://", 1)

db = SQL(database_url)


@app.route("/", methods=["GET"])
@login_required
def index():
    userID = session.get("user_id")
    getUserBorough = db.execute("SELECT borough FROM users WHERE id = :id", id=session.get("user_id"))
    outreachData = db.execute("Select * FROM outreach WHERE borough = :userBorough ORDER BY date DESC, role", userBorough=getUserBorough[0]["borough"])
    ccData = db.execute("Select * FROM cc WHERE borough = :userBorough ORDER BY date DESC, role", userBorough=getUserBorough[0]["borough"])
    oesData = db.execute("Select * FROM outreach WHERE borough = :userBorough AND role = :role ORDER BY date", userBorough=getUserBorough[0]["borough"], role="oes")
    dates = []
    enrs = []

    for row in oesData:
        dateVar = row["date"]
        enrVar = row["enr"]
        dates.append(dateVar)
        enrs.append(enrVar)

    return render_template("index.html", outreachData=outreachData, ccData=ccData, dates=dates, enrs=enrs)

@app.route("/adultHome", methods=["GET", "POST"])
@login_required
def adulthome():
    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":
        ccSQL("adultHome")
        return redirect("/")
    else:
        return render_template("adulthome.html")

@app.route("/complexCare", methods=["GET", "POST"])
@login_required
def complexCare():
    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":
        ccSQL("complexCare")
        return redirect("/")
    else:
        return render_template("complex_care.html")


@app.route("/city", methods=["GET"])
@login_required
def city():
    userID = session.get("user_id")
    outreachData = db.execute("Select * FROM outreach ORDER BY date DESC, role")
    ccData = db.execute("Select * FROM cc ORDER BY date DESC, role")
    #oesData = db.execute("Select * FROM outreach WHERE role = :role ORDER BY date", role="oes")
    oesData = db.execute("SELECT date, sum(enr) AS enr FROM outreach WHERE role = :role GROUP BY date", role="oes")


    dates = []
    enrs = []

    for row in oesData:
        dateVar = row["date"]
        enrVar = row["enr"]
        dates.append(dateVar)
        enrs.append(enrVar)

    return render_template("city.html", outreachData=outreachData, ccData=ccData, dates=dates, enrs=enrs)


@app.route("/dhs_snc", methods=["GET", "POST"])
@login_required
def dhs_snc():
    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":
        ccSQL("dhs_snc")
        return redirect("/")
    else:
        return render_template("dhs_snc.html")

@app.route("/genpop", methods=["GET", "POST"])
@login_required
def genpop():
    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":
        ccSQL("genpop")
        return redirect("/")
    else:
        return render_template("genpop.html")

@app.route("/harp", methods=["GET", "POST"])
@login_required
def harp():
    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":
        outreachSQL("harp")
        return redirect("/")
    else:
        return render_template("harp.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    """Log user in"""

    # Forget any user_id
    session.clear()

    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":

        # Ensure username was submitted
        if not request.form.get("username"):
            return apology("must provide username", 403)

        # Ensure password was submitted
        elif not request.form.get("password"):
            return apology("must provide password", 403)

        # Query database for username
        rows = db.execute("SELECT * FROM users WHERE username = :username",
                          username=request.form.get("username"))

        # Ensure username exists and password is correct
        if len(rows) != 1 or not check_password_hash(rows[0]["hash"], request.form.get("password")):
            return apology("invalid username and/or password", 403)

        # Remember which user has logged in
        session["user_id"] = rows[0]["id"]

        # Redirect user to home page
        return redirect("/")

    # User reached route via GET (as by clicking a link or via redirect)
    else:
        return render_template("login.html")

@app.route("/logout")
def logout():
    """Log user out"""

    # Forget any user_id
    session.clear()

    # Redirect user to login form
    return redirect("/")

@app.route("/register", methods=["GET", "POST"])
def register():
    """Register user"""
    if request.method == "GET":
        return render_template("register.html")
    else:
        username = request.form.get("username")
        if not username:
            return apology("must provide a username", 403)
        password = request.form.get("password")
        if not password:
            return apology("must provide a password", 403)
        confirmation = request.form.get("confirmation")
        if not confirmation:
            return apology("must confirm your password", 403)
        borough = request.form.get("borough")
        if not confirmation:
            return apology("must confirm your password", 403)


        if password != confirmation:
            return apology("The confirmation password does not match your password", 403)


        testname = db.execute("SELECT username FROM users WHERE username = :username", username=username)

        if testname:
            return apology("username already taken", 403)
        else:

            #TODO: Hash the password
            hashedPassword = generate_password_hash(password)
            db.execute("INSERT INTO users (username, hash, borough) VALUES (:username, :hashedPassword, :borough)", username=username, hashedPassword=hashedPassword, borough=borough)
            return redirect("/")

@app.route("/oes", methods=["GET", "POST"])
@login_required
def oes():
    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":
        outreachSQL("oes")
        return redirect("/")
    else:
        return render_template("oes.html")


@app.route("/tcc", methods=["GET", "POST"])
@login_required
def tcc():
    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":
        outreachSQL("tcc")
        return redirect("/")
    else:
        return render_template("tcc.html")


def ccSQL(role):
    date = request.form.get("date")
    if not date:
        return apology("must enter the date", 403)
    referred = request.form.get("referred")
    if not referred:
        return apology("must enter how many patients were referred", 403)
    withoutenc = request.form.get("withoutenc")
    if not withoutenc:
        return apology("must enter encounters without notes", 403)
    twoplus = request.form.get("twoplus")
    if not twoplus:
        return apology("must enter # of Cases Open > 2 Months", 403)
    withoutnotes = request.form.get("withoutnotes")
    if not withoutnotes:
        return apology("must enter # of Encounters Without Notes", 403)
    assessmentSubmitted = request.form.get("assessmentSubmitted")
    if not assessmentSubmitted:
        return apology("must enter # HCBS Assessments Submitted", 403)
    hcbsReferralMade = request.form.get("hcbsReferralMade")
    if not hcbsReferralMade:
        return apology("must enter # HCBS Referrals made", 403)
    h9conversion = request.form.get("h9conversion")
    if not h9conversion:
        return apology("must enter the # of H9s Converted to HARP", 403)
    SDE_RCA_Enrollments = request.form.get("SDE_RCA_Enrollments")
    if not h9conversion:
        return apology("must enter the # of SDE_RCA_Enrollments", 403)

    role = role
    getUserName = db.execute("SELECT username FROM users WHERE id = :id", id=session.get("user_id"))
    getUserBorough = db.execute("SELECT borough FROM users WHERE id = :id", id=session.get("user_id"))

    lookForPreExistingEntry = db.execute("SELECT entry FROM cc WHERE date = :date AND role = :role", date=date, role=role)
    if lookForPreExistingEntry:
        entry = lookForPreExistingEntry[0]["entry"]
        db.execute("REPLACE INTO cc (entry, date, referred, withoutenc, twoplus, withoutnotes, assessmentSubmitted, hcbsReferralMade, h9conversion, SDE_RCA_Enrollments, borough, role, username) VALUES (:entry, :date, :referred, :withoutenc, :twoplus, :withoutnotes, :assessmentSubmitted, :hcbsReferralMade, :h9conversion, :SDE_RCA_Enrollments, :borough, :role, :username)",
        entry=entry, date=date, referred=referred, withoutenc=withoutenc, twoplus=twoplus, withoutnotes=withoutnotes,
        assessmentSubmitted=assessmentSubmitted, hcbsReferralMade=hcbsReferralMade, h9conversion=h9conversion,
        SDE_RCA_Enrollments=SDE_RCA_Enrollments, borough=getUserBorough[0]["borough"], role=role, username=getUserName[0]["username"])

    else:
        db.execute("INSERT INTO cc (date, referred, withoutenc, twoplus, withoutnotes, assessmentSubmitted, hcbsReferralMade, h9conversion, SDE_RCA_Enrollments, borough, role, username) VALUES (:date, :referred, :withoutenc, :twoplus, :withoutnotes, :assessmentSubmitted, :hcbsReferralMade, :h9conversion, :SDE_RCA_Enrollments, :borough, :role, :username)",
        date=date, referred=referred, withoutenc=withoutenc,  twoplus=twoplus, withoutnotes=withoutnotes,
        assessmentSubmitted=assessmentSubmitted, hcbsReferralMade=hcbsReferralMade, h9conversion=h9conversion, borough=getUserBorough[0]["borough"],
        SDE_RCA_Enrollments=SDE_RCA_Enrollments,
        role=role, username=getUserName[0]["username"])




def outreachSQL(role):
    userID = session.get("user_id")
    date = request.form.get("date")
    if not date:
        return apology("must enter the date", 403)
    staff = request.form.get("staff")
    if not staff:
        return apology("must enter how many staff you have", 403)
    duty = request.form.get("duty")
    if not duty:
        return apology("must enter how many reported for duty", 403)
    enc = request.form.get("enc")
    if not enc:
        return apology("must enter the encounters", 403)
    enr = request.form.get("enr")
    if not enr:
        return apology("must enter the amount of enrollments", 403)


    # % of Staff Reporting for Duty Today
    # Daily Enc. Target
    # Total Team Enc. Capacity (# of FTE on duty x target)
    # % to Encounter Capacity Today
    # Conversion Rate (target: 15%)

    role = role
    getUserName = db.execute("SELECT username FROM users WHERE id = :id", id=session.get("user_id"))
    getUserBorough = db.execute("SELECT borough FROM users WHERE id = :id", id=session.get("user_id"))

    lookForPreExistingEntry = db.execute("SELECT entry FROM outreach WHERE date = :date AND role = :role AND borough = :borough", date=date, role=role, borough=getUserBorough[0]["borough"])
    if lookForPreExistingEntry:
        entry = lookForPreExistingEntry[0]["entry"]
        db.execute("REPLACE INTO outreach (entry, date, staff, duty, enc, enr, borough, role, username) VALUES (:entry, :date, :staff, :duty, :enc, :enr, :borough, :role, :username)"
            , entry = entry, date=date, staff=staff, duty=duty, enc=enc, enr=enr, borough=getUserBorough[0]["borough"], role=role, username=getUserName[0]["username"])

    else:
        db.execute("INSERT INTO outreach (date, staff, duty, enc, enr, borough, role, username) VALUES (:date, :staff, :duty, :enc, :enr, :borough, :role, :username)"
            , date=date, staff=staff, duty=duty, enc=enc, enr=enr, borough=getUserBorough[0]["borough"], role=role, username=getUserName[0]["username"])









def errorhandler(e):
    """Handle error"""
    if not isinstance(e, HTTPException):
        e = InternalServerError()
    return apology(e.name, e.code)


# Listen for errors
for code in default_exceptions:
    app.errorhandler(code)(errorhandler)
