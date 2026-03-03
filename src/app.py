"""
This module takes care of starting the API Server, Loading the DB and Adding the endpoints
"""
import os
from flask import Flask, request, jsonify, url_for
from flask_migrate import Migrate
from flask_swagger import swagger
from flask_cors import CORS
from utils import APIException, generate_sitemap
from admin import setup_admin
from models import db, User, Planets, Characters, Starships, Favorites
#from models import Person

app = Flask(__name__)
app.url_map.strict_slashes = False

db_url = os.getenv("DATABASE_URL")
if db_url is not None:
    app.config['SQLALCHEMY_DATABASE_URI'] = db_url.replace("postgres://", "postgresql://")
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:////tmp/test.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

MIGRATE = Migrate(app, db)
db.init_app(app)
CORS(app)
setup_admin(app)

# Handle/serialize errors like a JSON object
@app.errorhandler(APIException)
def handle_invalid_usage(error):
    return jsonify(error.to_dict()), error.status_code

# generate sitemap with all your endpoints
@app.route('/')
def sitemap():
    return generate_sitemap(app)

@app.route('/user', methods=['GET'])
def handle_hello():

    response_body = {
        "msg": "Hello, this is your GET /user response "
}

    return jsonify(response_body), 200

@app.route('/people', methods=['GET'])
def get_people():
    people=db.session.execute(db.select(Characters)).scalars().all()
    
    if people == []:
        return jsonify({"msg":"there are no characters"}), 404
    
    return jsonify([person.serialize() for person in people]), 200

@app.route('/people/<int:people_id>', methods=['GET'])
def get_character(people_id):
    person = db.session.get(Characters, people_id)

    if person is None:
        return jsonify({"msg":f"character {people_id} not found"}), 404

    return jsonify(person.serialize()), 200

@app.route('/planets', methods=['GET'])
def get_planets():
    planets=db.session.execute(db.select(Planets)).scalars().all()
    
    if planets == []:
        return jsonify({"msg":"there are no planets"}), 404
    
    return jsonify([planet.serialize() for planet in planets]), 200

@app.route('/planets/<int:planet_id>', methods=['GET'])
def get_planet(planet_id):
    planet = db.session.get(Planets, planet_id)

    if planet is None:
        return jsonify({"msg":f"planet {planet_id} not found"}), 404

    return jsonify(planet.serialize()), 200

@app.route('/starships', methods=['GET'])
def get_starships():
    starships=db.session.execute(db.select(Starships)).scalars().all()
    
    if starships == []:
        return jsonify({"msg":"there are no starships"}), 404
    
    return jsonify([starship.serialize() for starship in starships]), 200

@app.route('/starships/<int:starship_id>', methods=['GET'])
def get_starship(starship_id):
    starship = db.session.get(Starships, starship_id)

    if starship is None:
        return jsonify({"msg":f"starship {starship_id} not found"}), 404

    return jsonify(starship.serialize()), 200

@app.route('/users', methods=['GET'])
def get_user():
  
  users=db.session.execute(db.select(User)).scalars().all()

  if users == []:
    return jsonify({"msg":"there are no users"}), 404
  
  return jsonify([user.serialize() for user in users]), 200


@app.route('/users/favorites', methods=['GET'])
def get_current_user_favorites():

    favorite=db.session.execute(db.select(Favorites)).scalars().all()

    if favorite == []:
        return jsonify({"msg":"there are no favorites"}), 404
  
    return jsonify([favorite.serialize() for favorite in favorite]), 200

    
@app.route('/<int:user_id>/favorites/planets/<int:planet_id>', methods=['POST'])
def post_favorite_planets(user_id,planet_id):
    try:
        user = db.session.query(db.select(User).filter_by(id=user_id).exists()).scalar()
        planet = db.session.query(db.select(Planets).filter_by(id=planet_id).exists()).scalar()
        favorite = db.session.query(db.select(Favorites).filter_by(user_id=user_id, planets_id=planet_id).exists()).scalar()

        if not favorite:
            if planet and user:
                new_favorite = Favorites(user_id=user_id, characters_id=None, planets_id=planet_id, starships_id=None)
                db.session.add(new_favorite)
                db.session.commit()
                return jsonify({"msg":"added favorite"}), 201
            else:
                return jsonify({"msg": "User or Planet not found"}), 404
        else:
            return jsonify({"msg": "Favorite already exists"}), 404
    except Exception as e:
        return jsonify({"msg":"Error", "error": str(e)}), 500
    
@app.route('/<int:user_id>/favorites/characters/<int:character_id>', methods=['POST'])
def post_favorite_character(user_id,character_id):
    try:
        user = db.session.query(db.select(User).filter_by(id=user_id).exists()).scalar()
        character = db.session.query(db.select(Characters).filter_by(id=character_id).exists()).scalar()
        favorite = db.session.query(db.select(Favorites).filter_by(user_id=user_id, characters_id=character_id).exists()).scalar()

        if not favorite:
            if character and user:
                new_favorite = Favorites(user_id=user_id, characters_id=character_id, planets_id=None, starships_id=None)
                db.session.add(new_favorite)
                db.session.commit()
                return jsonify({"msg":"added favorite"}), 201
            else:
                return jsonify({"msg": "User or Character not found"}), 404
        else:
            return jsonify({"msg": "Favorite already exists"}), 404
    except Exception as e:
        return jsonify({"msg":"Error", "error": str(e)}), 500
    
@app.route('/<int:user_id>/favorites/starships/<int:starship_id>', methods=['POST'])
def post_favorite_starship(user_id,starship_id):
    try:
        user = db.session.query(db.select(User).filter_by(id=user_id).exists()).scalar()
        starship = db.session.query(db.select(Starships).filter_by(id=starship_id).exists()).scalar()
        favorite = db.session.query(db.select(Favorites).filter_by(user_id=user_id, starships_id=starship_id).exists()).scalar()

        if not favorite:
            if starship and user:
                new_favorite = Favorites(user_id=user_id, characters_id=None, planets_id=None, starships_id=starship_id)
                db.session.add(new_favorite)
                db.session.commit()
                return jsonify({"msg":"added favorite"}), 201
            else:
                return jsonify({"msg": "User or Starship not found"}), 404
        else:
            return jsonify({"msg": "Favorite already exists"}), 404
    except Exception as e:
        return jsonify({"msg":"Error", "error": str(e)}), 500
    
@app.route('/<int:user_id>/favorites/starships/<int:starship_id>', methods=['DELETE'])
def delete_favorite_starship(user_id,starship_id):
    try:
        favorite = db.session.execute(db.select(Favorites).filter_by(user_id=user_id, starships_id=starship_id)).scalar_one_or_none()

        if favorite:
            db.session.delete(favorite)
            db.session.commit()
            return jsonify({"msg":"deleted favorite"}), 201
        else:
            return jsonify({"msg": "Starship doesn't exist"}), 404
    except Exception as e:
        return jsonify({"msg":"Error", "error": str(e)}), 500
    
@app.route('/<int:user_id>/favorites/characters/<int:character_id>', methods=['DELETE'])
def delete_favorite_character(user_id,character_id):
    try:
        favorite = db.session.execute(db.select(Favorites).filter_by(user_id=user_id, characters_id=character_id)).scalar_one_or_none()

        if favorite:
            db.session.delete(favorite)
            db.session.commit()
            return jsonify({"msg":"deleted favorite"}), 201
        else:
            return jsonify({"msg": "Character doesn't exist"}), 404
    except Exception as e:
        return jsonify({"msg":"Error", "error": str(e)}), 500
    
@app.route('/<int:user_id>/favorites/planets/<int:planet_id>', methods=['DELETE'])
def delete_favorite_planet(user_id,planet_id):
    try:
        favorite = db.session.execute(db.select(Favorites).filter_by(user_id=user_id, planets_id=planet_id)).scalar_one_or_none()

        if favorite:
            db.session.delete(favorite)
            db.session.commit()
            return jsonify({"msg":"deleted favorite"}), 201
        else:
            return jsonify({"msg": "Planet doesn't exist"}), 404
    except Exception as e:
        return jsonify({"msg":"Error", "error": str(e)}), 500

# this only runs if `$ python src/app.py` is executed
if __name__ == '__main__':
    PORT = int(os.environ.get('PORT', 3000))
    app.run(host='0.0.0.0', port=PORT, debug=False)