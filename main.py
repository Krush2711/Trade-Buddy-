from fastapi import FastAPI
import yfinance as yf 
from database import engine
from database import Base
from sqlalchemy.orm import sessionmaker
from models import Trade, Balance, Portfolio

app = FastAPI()
Base.metadata.create_all(bind=engine)
Sessionlocal = sessionmaker(bind=engine)




@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.get("/stock/{symbol}")
def get_stock_price(symbol : str):
    company = symbol.upper() + ".NS"
    stock = yf.Ticker(company)
    data = stock.history(period= '1d')
    if data.empty :
        return {"Enter valid stock name."}
    
    return data['Close'].iloc[-1]


@app.post("/buy")
def buy_shares(symbol : str, qty:int, type : str):
    price = (get_stock_price(symbol)) # getting pice of stock
    if price is None:
        return{"error":"Invalid stock deatils"}
    price = int(price)
    
    quantity = qty
    type_ = type.lower()
    symbol_ = symbol.upper()
    db = Sessionlocal() 
    t_p = quantity*price
    amount = db.query(Balance).order_by(Balance.id.desc()).first()
    portfolio = db.query(Portfolio).filter(Portfolio.symbol == symbol_).first()
    if amount is None:
        curr_bal = 0
    else:
        curr_bal = amount.total_money
    
    if "buy" in type:
        if curr_bal >= (t_p):
            trade = Trade(symbol=symbol_, quantity = quantity, price = price, type=type_, t_price = t_p)
            db.add(trade)
            remaing_amout = curr_bal - t_p
            new_bal = Balance(total_money= remaing_amout) 
            db.add(new_bal)
            if portfolio is None:
                new_stock = Portfolio(symbol=symbol_, quantity=qty, avg_price = price)
                db.add(new_stock)
            else:
                old_qty = portfolio.quantity 
                old_avg = portfolio.avg_price
                new_qty = qty + old_qty 
                
                new_avg = ((old_qty * old_avg) + (qty * price)) / new_qty

                portfolio.quantity = new_qty
                portfolio.avg_price = new_avg
                
            db.commit()
            db.close()
            return "Working"
        else :
            db.close()
            return {"error":"amount insufficent"}
        
    elif "sell" in type:
        pass 
    


@app.post('/insert_balance')
def add_balance(curr_bal : int):
    db = Sessionlocal()
    ex_amount = db.query(Balance).order_by(Balance.id.desc()).first()
    
    if ex_amount is None:
        ex_amount = 0
    else :
        ex_amount = ex_amount.total_money
    
    total_amount = curr_bal + ex_amount
    add_bal = Balance(total_money= total_amount) 
    db.add(add_bal)
    db.commit()
    db.close()
    return "Working"


@app.get('/check_balance')
def add_balance():
    db = Sessionlocal()
    amount = db.query(Balance).order_by(Balance.id.desc()).first()
    if amount is None:
        return 0
    else:
        money = amount.total_money
        return money

