import db

def get_all_classes():
    sql = "SELECT id, title, value FROM classes ORDER BY id"
    result = db.query(sql)

    classes = {}
    for class_id, title, value in result:
        if title not in classes:
            classes[title] = []
        classes[title].append((class_id, value))

    return classes

def get_classes(recipe_id):
    sql = """SELECT classes.id, classes.title, classes.value
             FROM recipe_classes, classes
             WHERE recipe_classes.class_id = classes.id AND
                   recipe_classes.recipe_id = ?
             ORDER BY classes.id"""
    return db.query(sql, [recipe_id])

def add_recipe(title, ingredients, instructions, user_id, class_ids):
    sql = """INSERT INTO recipes (title, ingredients, instructions, user_id)
             VALUES (?, ?, ?, ?)"""
    db.execute(sql, [title, ingredients, instructions, user_id])

    recipe_id = db.last_insert_id()

    sql = "INSERT INTO recipe_classes (recipe_id, class_id) VALUES (?, ?)"
    for class_id in class_ids:
        db.execute(sql, [recipe_id, class_id])

    return recipe_id

def get_recipes():
    sql = "SELECT id, title FROM recipes ORDER BY id DESC"
    return db.query(sql)

def get_recipe(recipe_id):
    sql = """SELECT recipes.id,
                    recipes.title,
                    recipes.ingredients,
                    recipes.instructions,
                    users.id user_id,
                    users.username
             FROM recipes, users
             WHERE recipes.user_id = users.id AND
                   recipes.id = ?"""
    result = db.query(sql, [recipe_id])
    return result[0] if result else None

def update_recipe(recipe_id, title, ingredients, instructions, class_ids):
    sql = """UPDATE recipes SET title = ?,
                                ingredients = ?,
                                instructions = ?
                            WHERE id = ?"""
    db.execute(sql, [title, ingredients, instructions, recipe_id])

    sql = "DELETE FROM recipe_classes WHERE recipe_id = ?"
    db.execute(sql, [recipe_id])

    sql = "INSERT INTO recipe_classes (recipe_id, class_id) VALUES (?, ?)"
    for class_id in class_ids:
        db.execute(sql, [recipe_id, class_id])

def remove_recipe(recipe_id):
    sql = "DELETE FROM reviews WHERE recipe_id = ?"
    db.execute(sql, [recipe_id])
    sql = "DELETE FROM recipe_classes WHERE recipe_id = ?"
    db.execute(sql, [recipe_id])
    sql = "DELETE FROM recipes WHERE id = ?"
    db.execute(sql, [recipe_id])

def find_recipes(query):
    sql = """SELECT id, title
             FROM recipes
             WHERE title LIKE ? OR ingredients LIKE ?
             ORDER BY id DESC"""
    like = "%" + query + "%"
    return db.query(sql, [like, like])

def add_review(recipe_id, user_id, grade, comment):
    sql = """INSERT INTO reviews (recipe_id, user_id, grade, comment)
             VALUES (?, ?, ?, ?)"""
    db.execute(sql, [recipe_id, user_id, grade, comment])

def get_reviews(recipe_id):
    sql = """SELECT reviews.id,
                    reviews.grade,
                    reviews.comment,
                    users.id user_id,
                    users.username
             FROM reviews, users
             WHERE reviews.user_id = users.id AND
                   reviews.recipe_id = ?
             ORDER BY reviews.id DESC"""
    return db.query(sql, [recipe_id])

def get_average_grade(recipe_id):
    sql = "SELECT AVG(grade) FROM reviews WHERE recipe_id = ?"
    return db.query(sql, [recipe_id])[0][0]

def has_reviewed(recipe_id, user_id):
    sql = "SELECT id FROM reviews WHERE recipe_id = ? AND user_id = ?"
    return bool(db.query(sql, [recipe_id, user_id]))

def get_review(review_id):
    sql = "SELECT id, recipe_id, user_id FROM reviews WHERE id = ?"
    result = db.query(sql, [review_id])
    return result[0] if result else None

def remove_review(review_id):
    sql = "DELETE FROM reviews WHERE id = ?"
    db.execute(sql, [review_id])

def get_class(class_id):
    sql = "SELECT id, title, value FROM classes WHERE id = ?"
    result = db.query(sql, [class_id])
    return result[0] if result else None

def get_recipes_by_class(class_id):
    sql = """SELECT recipes.id, recipes.title
             FROM recipes, recipe_classes
             WHERE recipes.id = recipe_classes.recipe_id AND
                   recipe_classes.class_id = ?
             ORDER BY recipes.id DESC"""
    return db.query(sql, [class_id])
