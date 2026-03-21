from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime
from datetime import datetime
from database import Base



class Trade(Base):
    __tablename__ = "trades"
    id = Column(Integer, primary_key=True)
    symbol = Column(String, nullable=False)
    quantity = Column(Integer)
    type = Column(String)
    price = Column(Float)
    t_price = Column(Float)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
class Balance(Base):
    __tablename__ = "balance"
    id = Column(Integer, primary_key=True)
    total_money = Column(Float)
    
class Transaction(Base):
    # transaction history
    __tablename__ = "transaction"
    id = Column(Integer, primary_key=True)
    total_money = Column(Float)
    type = Column(String)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    
class Portfolio(Base):
    __tablename__ = "portfolio"
    id = Column(Integer, primary_key=True)
    symbol = Column(String, unique=True)
    quantity = Column(Integer)
    avg_price = Column(Float)
