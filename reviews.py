import db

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
    sql = """SELECT id, recipe_id, user_id, grade, comment
             FROM reviews
             WHERE id = ?"""
    result = db.query(sql, [review_id])
    return result[0] if result else None

def remove_review(review_id):
    sql = "DELETE FROM reviews WHERE id = ?"
    db.execute(sql, [review_id])
