from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
import pymysql

url = "mysql+pymysql://root:@localhost:3306/Ecommercedb"

engine = create_engine(url, pool_pre_ping=True, pool_recycle=3600)
localsession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
base = declarative_base()
