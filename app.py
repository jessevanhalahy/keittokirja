import secrets
import sqlite3

from flask import Flask
from flask import abort, flash, redirect, render_template, request, session
import markupsafe

import config
import recipes
import reviews
import users

app = Flask(__name__)
app.secret_key = config.SECRET_KEY
def require_login():
    if "user_id" not in session:
        abort(403)

def check_csrf():
    if "csrf_token" not in request.form:
        abort(403)
    if request.form["csrf_token"] != session["csrf_token"]:
        abort(403)

@app.errorhandler(403)
def forbidden(_error):
    message = ("Sinulla ei ole oikeutta tähän toimintoon. "
               "Jos et ole kirjautunut sisään, kirjaudu ensin.")
    return render_template("error.html", title="Ei oikeutta",
                           message=message), 403

@app.errorhandler(404)
def not_found(_error):
    message = "Etsimääsi sivua ei löytynyt."
    return render_template("error.html", title="Sivua ei löytynyt",
                           message=message), 404

@app.template_filter()
def show_lines(content):
    content = str(markupsafe.escape(content))
    content = content.replace("\n", "<br />")
    return markupsafe.Markup(content)

def validate_recipe(title, ingredients, instructions):
    errors = []
    if not title or len(title) > 100:
        errors.append("VIRHE: Reseptin nimen täytyy olla 1–100 merkkiä pitkä")
    if not ingredients or len(ingredients) > 2000:
        errors.append("VIRHE: Lista aineksista täytyy olla 1–2000 merkkiä pitkä")
    if not instructions or len(instructions) > 5000:
        errors.append("VIRHE: Valmistusohjeen täytyy olla 1–5000 merkkiä pitkä")
    return errors

def get_selected_classes(all_classes):
    class_titles = {}
    for title in all_classes:
        for class_id, _ in all_classes[title]:
            class_titles[class_id] = title

    class_ids = []
    used_titles = []
    for entry in request.form.getlist("classes"):
        if not entry:
            continue
        if not entry.isdigit() or int(entry) not in class_titles:
            abort(403)
        class_id = int(entry)
        if class_titles[class_id] in used_titles:
            abort(403)
        used_titles.append(class_titles[class_id])
        class_ids.append(class_id)

    return class_ids

@app.route("/")
def index():
    all_recipes = recipes.get_recipes()
    return render_template("index.html", recipes=all_recipes)

@app.route("/find_recipe")
def find_recipe():
    query = request.args.get("query")
    if query:
        results = recipes.find_recipes(query)
    else:
        query = ""
        results = []
    all_classes = recipes.get_all_classes()
    return render_template("find_recipe.html", query=query, results=results,
                           classes=all_classes)

@app.route("/user/<int:user_id>")
def show_user(user_id):
    user = users.get_user(user_id)
    if not user:
        abort(404)
    user_recipes = users.get_recipes(user_id)
    recipe_count = users.get_recipe_count(user_id)
    given_count = users.get_given_review_count(user_id)
    received = users.get_received_reviews(user_id)
    return render_template("show_user.html", user=user,
                           recipes=user_recipes, recipe_count=recipe_count,
                           given_count=given_count, received=received)

@app.route("/class/<int:class_id>")
def show_class(class_id):
    recipe_class = recipes.get_class(class_id)
    if not recipe_class:
        abort(404)
    class_recipes = recipes.get_recipes_by_class(class_id)
    return render_template("show_class.html", recipe_class=recipe_class,
                           recipes=class_recipes)

@app.route("/recipe/<int:recipe_id>")
def show_recipe(recipe_id):
    recipe = recipes.get_recipe(recipe_id)
    if not recipe:
        abort(404)
    classes = recipes.get_classes(recipe_id)
    recipe_reviews = reviews.get_reviews(recipe_id)
    average_grade = reviews.get_average_grade(recipe_id)

    reviewed = False
    if "user_id" in session:
        reviewed = reviews.has_reviewed(recipe_id, session["user_id"])

    return render_template("show_recipe.html", recipe=recipe,
                           classes=classes, reviews=recipe_reviews,
                           average_grade=average_grade, reviewed=reviewed)

@app.route("/new_recipe")
def new_recipe():
    require_login()
    classes = recipes.get_all_classes()
    return render_template("new_recipe.html", classes=classes,
                           filled={"classes": []})

@app.route("/create_recipe", methods=["POST"])
def create_recipe():
    require_login()
    check_csrf()

    title = request.form["title"].strip()
    ingredients = request.form["ingredients"].strip()
    instructions = request.form["instructions"].strip()

    all_classes = recipes.get_all_classes()
    classes = get_selected_classes(all_classes)

    errors = validate_recipe(title, ingredients, instructions)
    if errors:
        for error in errors:
            flash(error, "error")
        filled = {"title": title,
                  "ingredients": ingredients,
                  "instructions": instructions,
                  "classes": classes}
        return render_template("new_recipe.html", classes=all_classes,
                               filled=filled)

    user_id = session["user_id"]
    recipe_id = recipes.add_recipe(title, ingredients, instructions,
                                   user_id, classes)

    flash("Resepti lisätty")
    return redirect("/recipe/" + str(recipe_id))

@app.route("/edit_recipe/<int:recipe_id>")
def edit_recipe(recipe_id):
    require_login()
    recipe = recipes.get_recipe(recipe_id)
    if not recipe:
        abort(404)
    if recipe["user_id"] != session["user_id"]:
        abort(403)

    all_classes = recipes.get_all_classes()
    selected = []
    for entry in recipes.get_classes(recipe_id):
        selected.append(entry["id"])

    return render_template("edit_recipe.html", recipe=recipe,
                           classes=all_classes, selected=selected)

@app.route("/update_recipe", methods=["POST"])
def update_recipe():
    require_login()
    check_csrf()
    recipe_id = request.form["recipe_id"]
    recipe = recipes.get_recipe(recipe_id)
    if not recipe:
        abort(404)
    if recipe["user_id"] != session["user_id"]:
        abort(403)

    title = request.form["title"].strip()
    ingredients = request.form["ingredients"].strip()
    instructions = request.form["instructions"].strip()

    all_classes = recipes.get_all_classes()
    classes = get_selected_classes(all_classes)

    errors = validate_recipe(title, ingredients, instructions)
    if errors:
        for error in errors:
            flash(error, "error")
        filled = {"id": recipe_id,
                  "title": title,
                  "ingredients": ingredients,
                  "instructions": instructions}
        return render_template("edit_recipe.html", recipe=filled,
                               classes=all_classes, selected=classes)

    recipes.update_recipe(recipe_id, title, ingredients, instructions,
                          classes)

    flash("Muutokset tallennettu")
    return redirect("/recipe/" + str(recipe_id))

@app.route("/remove_recipe/<int:recipe_id>", methods=["GET", "POST"])
def remove_recipe(recipe_id):
    require_login()
    recipe = recipes.get_recipe(recipe_id)
    if not recipe:
        abort(404)
    if recipe["user_id"] != session["user_id"]:
        abort(403)

    if request.method == "GET":
        return render_template("remove_recipe.html", recipe=recipe)

    check_csrf()
    if "remove" not in request.form:
        return redirect("/recipe/" + str(recipe_id))

    recipes.remove_recipe(recipe_id)
    flash("Resepti poistettu")
    return redirect("/")

@app.route("/create_review", methods=["POST"])
def create_review():
    require_login()
    check_csrf()

    recipe_id = request.form["recipe_id"]
    recipe = recipes.get_recipe(recipe_id)
    if not recipe:
        abort(404)
    if recipe["user_id"] == session["user_id"]:
        abort(403)
    if reviews.has_reviewed(recipe_id, session["user_id"]):
        flash("VIRHE: Olet jo arvioinut tämän reseptin", "error")
        return redirect("/recipe/" + str(recipe_id))

    grade = request.form["grade"]
    if grade not in ["1", "2", "3", "4", "5"]:
        abort(403)

    comment = request.form["comment"].strip()
    if not comment or len(comment) > 1000:
        flash("VIRHE: Kommentin täytyy olla 1–1000 merkkiä pitkä", "error")
        return redirect("/recipe/" + str(recipe_id))

    user_id = session["user_id"]
    reviews.add_review(recipe_id, user_id, int(grade), comment)

    flash("Arvio lisätty")
    return redirect("/recipe/" + str(recipe_id))

@app.route("/remove_review/<int:review_id>", methods=["GET", "POST"])
def remove_review(review_id):
    require_login()
    review = reviews.get_review(review_id)
    if not review:
        abort(404)
    if review["user_id"] != session["user_id"]:
        abort(403)

    if request.method == "GET":
        return render_template("remove_review.html", review=review)

    check_csrf()
    if "remove" not in request.form:
        return redirect("/recipe/" + str(review["recipe_id"]))

    reviews.remove_review(review_id)
    flash("Arvio poistettu")
    return redirect("/recipe/" + str(review["recipe_id"]))

@app.route("/register")
def register():
    return render_template("register.html", filled={})

@app.route("/create", methods=["POST"])
def create():
    username = request.form["username"].strip()
    password1 = request.form["password1"]
    password2 = request.form["password2"]

    errors = []
    if not username or len(username) > 20:
        errors.append("VIRHE: Tunnuksen täytyy olla 1–20 merkkiä pitkä")
    if not password1 or len(password1) > 100:
        errors.append("VIRHE: Salasanan täytyy olla 1–100 merkkiä pitkä")
    if password1 != password2:
        errors.append("VIRHE: Salasanat eivät ole samat")

    if errors:
        for error in errors:
            flash(error)
        filled = {"username": username}
        return render_template("register.html", filled=filled)

    try:
        users.create_user(username, password1)
    except sqlite3.IntegrityError:
        flash("VIRHE: Tunnus on jo varattu", "error")
        filled = {"username": username}
        return render_template("register.html", filled=filled)

    flash("Tunnus luotu, voit nyt kirjautua sisään")
    return redirect("/login")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")

    username = request.form["username"]
    password = request.form["password"]

    user_id = users.check_login(username, password)
    if not user_id:
        flash("VIRHE: Väärä tunnus tai salasana", "error")
        return redirect("/login")

    session["user_id"] = user_id
    session["username"] = username
    session["csrf_token"] = secrets.token_hex(16)
    return redirect("/")

@app.route("/logout")
def logout():
    if "user_id" in session:
        del session["user_id"]
        del session["username"]
    return redirect("/")
