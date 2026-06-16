#This file prepares the database connection system
#These imports bring the core database tool from SQLAlchemy
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from config import settings

#This is the database connection string.
#URL = 'sqlserver://username:password@hostname:port/databasename'
SQLALCHEMY_DATABASE_URL = f'postgresql://{settings.database_username}:{settings.database_password}@{settings.database_hostname}:{settings.database_port}/{settings.database_name}'

#Creates Database Engine (Connection Manager)
#Builds a database communication system using the provided URL.
#FastAPI App  ←→  Engine  ←→  PostgreSQL

#This engine:
#   Manages connections
#   Sends SQL queries
#   manages connection pool
#   receives results

# Without Engine;
# Python has no idea:
#   where PostgreSQL is
#   how to connect
#   which database to use

# The engine solves that.

#create_engine is a function that takes URL as the parameter and returns an engine object.
#Engine object contains all the low-level functionality required to communicate with the database.
engine = create_engine(SQLALCHEMY_DATABASE_URL)

# Creates Session Factory

#A session is a temporary conversation with the database.
#Example:
    # db.query()
    # db.add()
    # db.commit()

#All these happen thorugh a session

#sessionmaker is a function that creates and returns a session factory object.
#This factory object creates actual session object when called.
#Stores returned sessionfactory object in SessionLocal variable.
SessionLocal = sessionmaker(#Changes are not automatically saved.
                            #You must explicitly do:
                            #db.commit()
                            #This is safer.
                            autocommit = False, 

                            #Sending pending changes temporarily to DB before querying
                            #At this point:
                                #Object exists in Python memory and not yet pushed to DB
                            #With autoflush ON: 
                                #SQLAlchemy may automatically send INSERT before queries.
                            #With autoflush OFF:
                                #Waits until:
                                    #commit()
                                    #manual flush()
                                    #This is more predictable
                            autoflush = False, 

                            #Uses this engine for database communication
                            #Without binding, Session wouldn't know which DB to connect to.
                            bind = engine
                )

#This creates the parent class for all models.
#This tell SQLAlchemy that these classes are database tables.
#Without base, SQLAlchemy cannot track models(tables).
#declarative_base() is a function that returns a class with all ORM/database functionality already added.
#And that is now stored inside variable Base.
#Now Base becomes inheritable to create new tables.
Base = declarative_base()

#Dependency Function
#This function safely creates and closes sessions.
def get_db():
    #Creates a fresh database session.
    #The session will acquire a DB connection from the engine when needed.
    #SessionLocal() is not a function call but a variable storing a callable object.
    db = SessionLocal()

    #Ensures connection happens safely.
    try: 
        #This pauses the function and handsover db to FastAPI route
    
        #Why do you need yield?
        #Because with databases you need 2 things:
            #Open the connection BEFORE the route runs.
            #Close the connection AFTER the route finishes.
        #And yield lets you do both.

        #Witout yield suppose you write:
            #def get_db():
                # db = SessionLocal()
                # return db
                #db.close()
                
            #Now FastAPI gets the DB session but cannot close it since after return statement the function is dead.
            #So db.close() never runs.
        yield db
    finally:
        #Closes database connection.
        #Releases session resources.
        db.close()
