import pdfkit
class Config:
 SECRET_KEY = 'a21055f17e78ad3a9ee9fdbf4f2497de2acb8c38ccc7864d2702070a7bd6cfe5' #securite pour votre webApp
 SQLALCHEMY_DATABASE_URI = 'postgresql://postgres:informatique@localhost:5432/pfe' #connexion a la base de donne
 SQLALCHEMY_TRACK_MODIFICATIONS = False
